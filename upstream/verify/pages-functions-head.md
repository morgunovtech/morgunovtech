# verify: pages-functions-head (handoff 1.4)

Date: 2026-12-07 (Moscow; curl `date -u` 2026-12-06 21:45 UTC).
Environment: macOS 27.2.1, Node 26.14.0, wrangler 4.171.0 (= `npm view wrangler version` today), curl 8.7.1.
Scratch: `<session scratchpad>/cf-pages` (below `$B`).

## 1. Minimal projects (no middleware, no config file; wrangler default compatibility date 2026-12-01)

Every project has `index.html` (`<p>static index</p>`). Variants:

| dir / port | `functions/hello.js` exports | other files |
|---|---|---|
| `get` / 8811 | `onRequestGet` | — |
| `get404` / 8814 | `onRequestGet` | `404.html` |
| `any` / 8812 | `onRequest` | — |
| `gethead` / 8813 | `onRequestGet`, `onRequestHead` (sets `x-handler: onRequestHead`) | — |
| `mixed` / 8816 | `onRequestGet` (`x-handler: onRequestGet`), `onRequest` (`x-handler: onRequest`) | `404.html` |
| `static` / 8815 | `onRequestGet` | `404.html`, `hello.html` |
| `staticonly` / 8817 | no `functions/` | `404.html`, `hello.html` |

`functions/hello.js` in `get`:

```js
export function onRequestGet() {
  return new Response("hello from onRequestGet\n", { headers: { "content-type": "text/plain" } });
}
```

Started with `cd $B/<dir> && npx wrangler@4.171.0 pages dev . --port <port> --ip 127.0.0.1 --inspector-port 9<port-suffix>`.

Matrix (`curl -sS -X GET|POST -D - -o $B/b http://127.0.0.1:<port>/hello`, `curl -sS -I http://127.0.0.1:<port>/hello`; status, content-type, etag, x-handler):

```
## 8811 get (onRequestGet; no 404.html)
  GET  /hello -> HTTP/1.1 200 OK Content-Type: text/plain
  HEAD /hello -> HTTP/1.1 200 OK Content-Type: text/html; charset=utf-8 ETag: "33d396471fbecd18f5448aa122d3a5d5"
  POST /hello -> HTTP/1.1 405 Method Not Allowed
  GET  /      -> HTTP/1.1 200 OK Content-Type: text/html; charset=utf-8 ETag: "33d396471fbecd18f5448aa122d3a5d5"
## 8814 get404 (onRequestGet; 404.html)
  GET  /hello -> HTTP/1.1 200 OK Content-Type: text/plain
  HEAD /hello -> HTTP/1.1 404 Not Found Content-Type: text/html; charset=utf-8
  POST /hello -> HTTP/1.1 405 Method Not Allowed
  GET  /      -> HTTP/1.1 200 OK Content-Type: text/html; charset=utf-8 ETag: "33d396471fbecd18f5448aa122d3a5d5"
## 8812 any (onRequest; no 404.html)
  GET  /hello -> HTTP/1.1 200 OK Content-Type: text/plain
  HEAD /hello -> HTTP/1.1 200 OK Content-Type: text/plain
  POST /hello -> HTTP/1.1 200 OK Content-Type: text/plain
## 8813 gethead (onRequestGet+onRequestHead)
  GET  /hello -> HTTP/1.1 200 OK Content-Type: text/plain
  HEAD /hello -> HTTP/1.1 200 OK Content-Type: text/plain x-handler: onRequestHead
  POST /hello -> HTTP/1.1 405 Method Not Allowed
## 8816 mixed (onRequestGet+onRequest; 404.html)
  GET  /hello -> HTTP/1.1 200 OK Content-Type: text/plain x-handler: onRequestGet
  HEAD /hello -> HTTP/1.1 200 OK Content-Type: text/plain x-handler: onRequest
  POST /hello -> HTTP/1.1 200 OK Content-Type: text/plain x-handler: onRequest
## 8815 static (onRequestGet; 404.html; hello.html)
  GET  /hello -> HTTP/1.1 200 OK Content-Type: text/plain
  HEAD /hello -> HTTP/1.1 200 OK Content-Type: text/html; charset=utf-8 ETag: "e03dab091b714ba944e815f9c744e6df"
  POST /hello -> HTTP/1.1 405 Method Not Allowed
## 8817 staticonly (no functions; hello.html)
  GET  /hello -> HTTP/1.1 200 OK Content-Type: text/html; charset=utf-8 ETag: "e03dab091b714ba944e815f9c744e6df"
```

Reading:
- `HEAD /hello` never reaches `onRequestGet` (content-type `text/html`, not the Function's `text/plain`).
- Without `404.html` the HEAD answer is the root `index.html` (same ETag `33d3…` as `GET /`) — Pages' SPA fallback. With `404.html` it is `404`. With a static `hello.html` it is that file (ETag `e03d…` equals `GET /hello` on the static-only copy).
- `onRequestHead` or `onRequest` answers HEAD. With `onRequestGet` + `onRequest`, HEAD and POST go to `onRequest`.
- Other methods without a handler also fall through: `POST` gets the asset layer's `405`.

wrangler's own request log for `get404`:

```
[wrangler:info] GET /hello 200 OK (9ms)
[wrangler:info] HEAD /hello 404 Not Found (6ms)
[wrangler:info] HEAD /hello 404 Not Found (4ms)      # curl -X HEAD, same result
[wrangler:info] POST /hello 405 Method Not Allowed (7ms)
[wrangler:info] HEAD /nonexistent 404 Not Found (3ms)
```

All dev servers were stopped afterwards (`lsof -iTCP:8811-8819 -sTCP:LISTEN` → none).

## 2. Why: the router compares methods exactly

`cloudflare/workers-sdk` `packages/wrangler/templates/pages-template-worker.ts` at `2667a9f1e5dabd0ca5c9a238f3c6a1ca0719d935` (the latest commit touching the file, 2026-10-30; `gh api …?ref=<sha>` equals the default-branch file):

```
86:		if (route.method && route.method !== request.method) {
118:		if (route.method && route.method !== request.method) {
196:				// There are no more handlers so finish with the fallback service (`env.ASSETS.fetch` in Pages' case)
197:				const response = await env[__FALLBACK_SERVICE__].fetch(request);
```

https://github.com/cloudflare/workers-sdk/blob/2667a9f1e5dabd0ca5c9a238f3c6a1ca0719d935/packages/wrangler/templates/pages-template-worker.ts#L117-L120 and #L195-L197. The same template is bundled by `wrangler pages deploy` / Pages builds, so routing is the same code in production; only the asset layer differs between dev and prod.

## 3. Production, read-only (s.morgunov.tech)

`~/about-me-page/functions/admin/login.js` exports `onRequestGet` (line 64) and `onRequestPost` (line 77) only. On the path: `functions/_middleware.js` (HEAD goes through `handle()` → not in `ROUTES` → `await next()`; it re-renders the response only if `next()` already returned an HTML 404) and `functions/admin/_middleware.js` (`/admin/login` → `return next()`). The repo has a root `404.html`.

```
$ curl -sS -o /dev/null -D - https://s.morgunov.tech/admin/login
HTTP/2 200
content-type: text/html; charset=utf-8
x-robots-tag: noindex, nofollow
cache-control: no-store
$ curl -sS -I https://s.morgunov.tech/admin/login
HTTP/2 404
content-type: text/html; charset=utf-8
cache-control: public, max-age=300, stale-while-revalidate=600
x-robots-tag: noindex
```

The 404 headers are those of our `notFound()`, which the middleware only produces when the downstream answer was already a 404 — i.e. HEAD did not run `onRequestGet` in production either. Our existing workaround: `getOrHead()` in `~/about-me-page/functions/_lib/http.js:83-96` (CHANGELOG v0.29: HEAD on sitemap, notes, feeds, `/assets/*` answered 404).

Conflict with an older internal note: it says production used to answer HEAD like GET while dev gave 404. Today production gives 404 too, so dev and prod agree now.

Production repro on a clean project: not done (no deploys allowed here). Local evidence + the template code + the production sample above (with our middleware in the path) all agree. A temporary `tmp-head-repro` project would remove the middleware caveat and settle the old memory note; the main session decides.

## 4. Is it documented?

cloudflare-docs `production` at `8328f9a4274b57cd1c45f3f7cf65af494db6ec32`:

```
$ grep -rn -i -E '\bHEAD\b|onRequestHead|onRequestGet' src/content/docs/pages/functions/
api-reference.mdx:20: The `onRequest` method is called unless a more specific `onRequestVerb` method is exported. ...
api-reference.mdx:24: - `onRequestGet(context)` ...  Invoked on all `GET` requests.
api-reference.mdx:34: - `onRequestHead(context)` ... Invoked on all `HEAD` requests.
(+ onRequestGet examples in bindings.mdx and plugins/index.mdx)
$ gh search code --repo cloudflare/cloudflare-docs onRequestHead
src/content/docs/pages/functions/api-reference.mdx   (the list entry only)
```

`routing.mdx:47`: "If no Function is matched, it will fall back to a static asset if there is one." Nothing connects this to HEAD vs `onRequestGet`. `pages/configuration/serving-pages.mdx:21` documents the SPA fallback to root `index.html` when there is no `404.html` (explains the 200 in variant `get`). Not documented → draft written.

## 5. Duplicates (2026-12-07)

`gh search issues --repo <repo> --include-prs`, open + closed:

| repo | queries | relevant hits |
|---|---|---|
| cloudflare/cloudflare-docs | `onRequestHead`; `onRequestGet HEAD`; `HEAD request Pages Functions`; `HEAD 404 pages functions`; `HEAD method pages function`; `HEAD in:title pages`; `"HEAD requests"`; `"HEAD request" pages`; `curl -I pages functions 404` | none (hits are about `<head>` tags, Cache HEAD→GET #4022, R2 HEAD #8440) |
| cloudflare/workers-sdk | same set | none about Pages Functions routing; #16435 (asset preservation entry on HEAD), #14766/#8917 (error reporting on HEAD) are different |

Open PRs labelled `product:pages` touching `pages/functions`: none.

## 6. Branch

Clone `$B/cloudflare-docs` (sparse, `--filter=blob:none`), branch `pages-functions-head-note`, commit `827df5ae8` on `production` `8328f9a42`, unpushed. One file: `src/content/docs/pages/functions/api-reference.mdx` (+8 lines, a `:::note` after the per-method handler list). `.mdx` is not covered by the repo's prettier scripts; full `pnpm build` / `lint:nimbus` not run (sparse checkout). Internal link `/pages/configuration/serving-pages/` exists.

## Production repro on a clean classic Pages project (main session, 2026-12-07 01:47 UTC)

Owner approved a temporary project in chat. `wrangler pages project create tmp-head-repro --production-branch main --force` (wrangler 4.171.0; without `--force` this wrangler creates a Worker with static assets instead of a Pages project — that accidental Worker `tmp-head-repro` was deleted with `wrangler delete` right away and never used). Each variant deployed from its own directory (`cd <dir> && wrangler pages deploy . --branch <b>`; deploying a directory from another cwd skips `functions/`). No middleware.

```
$ node headcheck.mjs tmp-head-repro.pages.dev nofour.tmp-head-repro.pages.dev withhead.tmp-head-repro.pages.dev
tmp-head-repro.pages.dev GET 200 text/plain 
tmp-head-repro.pages.dev HEAD 404 text/html; charset=utf-8 
nofour.tmp-head-repro.pages.dev GET 200 text/plain 
nofour.tmp-head-repro.pages.dev HEAD 200 text/html; charset=utf-8 
withhead.tmp-head-repro.pages.dev GET 200 text/plain 
withhead.tmp-head-repro.pages.dev HEAD 200 text/plain onRequestHead
```
(main = onRequestGet + 404.html; nofour = onRequestGet, no 404.html; withhead = onRequestGet + onRequestHead, no 404.html)

Project deleted afterwards: `wrangler pages project delete tmp-head-repro --yes`; `pages project list` no longer shows it.
