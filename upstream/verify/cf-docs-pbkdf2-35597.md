# verify: cf-docs-pbkdf2-35597 (handoff 2.3)

Date: 2026-12-07. SCRATCH = the scratch folder named in the brief (`.../scratchpad/cf-runtime`).

## Environment

```
wrangler 4.171.0 (npx cache ~/.npm/_npx/32026684e21afda6; latest on npm is 4.171.0)
workerd 1.20261201.1 (`workerd --version` -> workerd 2026-12-01), miniflare 5.20261201.0-beta
node v26.14.0, macOS arm64; compatibility_date = "2026-12-01"; local `wrangler dev` only
```

## PR state

```
$ gh pr view 35597 --repo cloudflare/cloudflare-docs --json state,author,isDraft,reviewDecision,...
state OPEN, author irvinebroque, created 2026-11-25T06:55:20Z, updated 2026-11-25T07:20:28Z, not draft,
reviewDecision REVIEW_REQUIRED, reviews: none, human comments: none (bots only: preview URLs, AI review "0 findings", review coverage)
commits: 9d57b82, 982793e; file: src/content/docs/workers/runtime-apis/web-crypto.mdx
```

PR text (diff, new section "PBKDF2 iteration limit"):
> On deployed Workers, Web Crypto limits PBKDF2 to 100,000 iterations per call. If `iterations` exceeds 100,000, both `crypto.subtle.deriveBits()` and `crypto.subtle.deriveKey()` reject with `NotSupportedError`.
> Local development can accept iteration counts above this limit. Test on a deployed Worker to confirm your application works at your configured iteration count.

## Local repro (SCRATCH/pbkdf2/index.js)

```js
export default {
  async fetch(req) {
    const iterations = Number(new URL(req.url).searchParams.get('i'));
    const key = await crypto.subtle.importKey('raw', new TextEncoder().encode('password'), 'PBKDF2', false, ['deriveBits']);
    try {
      const bits = await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: new Uint8Array(16), iterations }, key, 256);
      return new Response(`ok: ${iterations} iterations, ${bits.byteLength} bytes\n`);
    } catch (e) {
      return new Response(`${e.name}: ${e.message}\n`, { status: 500 });
    }
  },
};
```

`cd SCRATCH/pbkdf2 && npx --no-install wrangler dev --port 8803 --inspector-port 8804 --ip 127.0.0.1`

```
$ curl -s 'http://127.0.0.1:8803/?i=100000'   ok: 100000 iterations, 32 bytes   [HTTP 200]
$ curl -s 'http://127.0.0.1:8803/?i=100001'   ok: 100001 iterations, 32 bytes   [HTTP 200]
$ curl -s 'http://127.0.0.1:8803/?i=600000'   ok: 600000 iterations, 32 bytes   [HTTP 200]
```

Local `wrangler dev` does NOT throw. Our CHANGELOG v2.1.1 claim ("локальный `wrangler dev` этот предел не проверяет") and the comment in `scripts/hash-password.mjs` line 18 are correct; nothing to fix in about-me-page.

## Why the string is in the local binary

```
$ strings ~/.npm/_npx/32026684e21afda6/node_modules/@cloudflare/workerd-darwin-arm64/bin/workerd | grep 'iteration counts above'
kj::str(JSG_EXCEPTION(DOMNotSupportedError) ": ", kj::str("Pbkdf2 failed: iteration counts above ", max, " are not supported (requested ", iterations, ")."))
```

The check exists, but the open-source runtime never trips it. workerd at tag v1.20261201.1:
- `src/workerd/api/crypto/impl.c++` L267-L270: `KJ_IF_SOME(max, limits.checkPbkdfIterations(js, iterations))` -> `JSG_FAIL_REQUIRE(DOMNotSupportedError, "Pbkdf2 failed: iteration counts above ", max, " are not supported (requested ", iterations, ").")`
- `src/workerd/io/limit-enforcer.h` L28 `DEFAULT_MAX_PBKDF2_ITERATIONS = 100'000`; L85-L93 default `checkPbkdfIterations` returns 100,000 when exceeded.
- `src/workerd/server/factory/single-tenant-policy.h` L60-L62: `checkPbkdfIterations(...) const override { return kj::none; }`; header comment L7-L9: "The policy objects of a single-tenant runtime: no limits ... The production runtime supplies its own."

Exact production message format: `NotSupportedError: Pbkdf2 failed: iteration counts above 100000 are not supported (requested 600000).` (trailing period per source; our CHANGELOG quotes it without the period).
PR wording vs error: limit 100,000 (check is `iterations > 100'000`, so 100,000 passes, 100,001 fails); error name `NotSupportedError` - both match. "Local development can accept iteration counts above this limit" - matches the repro. No inaccuracy found.

## Production consequence (not reproduced: deploys are forbidden; from our public repo)

about-me-page CHANGELOG.md line 102 at 7d16bf3c3de30448921a8e0e327e8b3c45c1a90e (v2.1.1, 2026-11-25): login to `/admin` answered Error 1101; production log `NotSupportedError: Pbkdf2 failed: iteration counts above 100000 are not supported (requested 600000)`; `scripts/hash-password.mjs` produced 600,000 iterations with `pbkdf2Sync` since v0.24.
Permalink: https://github.com/morgunovtech/about-me-page/blob/7d16bf3c3de30448921a8e0e327e8b3c45c1a90e/CHANGELOG.md?plain=1#L102 (repo is public: `gh api repos/morgunovtech/about-me-page --jq .visibility` -> public).
OWASP: https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html#pbkdf2 gives 600,000 iterations for PBKDF2-HMAC-SHA256 (fetched 2026-12-07).

## Duplicates and context (2026-12-07, issues + PRs, open + closed)

```
repo:cloudflare/cloudflare-docs PBKDF2                 -> #35597 [open] (this PR), #35958 [open] "Clarify optional length in deriveBits()" (other topic)
repo:cloudflare/cloudflare-docs "iteration counts above" -> 0
repo:cloudflare/workerd PBKDF2                         -> #1346 [open] "crypto: 100,000 iterations of PBKDF2 is insecure" (19 comments, since 2023);
                                                          #7550 [closed, not merged 2026-12-04, "stale"] "Raise default PBKDF2 iteration cap from 100k to 1M";
                                                          #3541 [closed] "Increase PBKDF2 iterations to OWASP recommended value"
repo:cloudflare/workers-sdk PBKDF2                     -> 3 dependency-bump PRs, nothing relevant
```

No other comment on #35597 says the same. The cap is still 100,000 (the PR to raise it was closed), so the docs PR stays accurate.

## AI policy

cloudflare-docs `src/content/docs/style-guide/contributions.mdx`, "Contribute to Cloudflare documentation with AI": the repo ships AGENTS.md and config for Claude Code and other agents. No ban, no required disclosure form -> default footer from R.6.

Dev server on 8803 stopped (see the other verify file for the port check).
