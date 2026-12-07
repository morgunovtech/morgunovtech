# verify: content-signals-robots-groups (handoff 4.2)

Date: 2026-12-07. Tools: curl 8.7.1, Python 3.15.2, gh (account morgunovtech, read-only calls only).
Scratch: `<session scratchpad>/cf-pages` (below `$B`).

## 1. RFC 9309 §2.2.1, verbatim

```
$ curl -sS -o $B/rfc9309.txt https://www.rfc-editor.org/rfc/rfc9309.txt   # 607 lines
$ sed -n 172,244p $B/rfc9309.txt
```

Decisive paragraphs (RFC 9309, September 2022, Standards Track; https://www.rfc-editor.org/rfc/rfc9309.html#section-2.2.1):

> Crawlers MUST use case-insensitive matching to find the group that matches the product token and then obey the rules of the group. If there is more than one group matching the user-agent, the matching groups' rules MUST be combined into one group and parsed according to Section 2.2.2.

> If no matching group exists, crawlers MUST obey the group with a user-agent line with the "*" value, if present.

Figure 3 of the same section: for `user-agent: *` + `user-agent: BazBot`, the applicable group for ExampleBot is the `*` group (BazBot's group is not used by ExampleBot; by symmetry BazBot uses only its own).

Related: §2.2.4 "Other Records" — "Crawlers MAY interpret other records that are not part of the robots.txt protocol … Parsing of other records MUST NOT interfere with the parsing of explicitly defined records in Section 2. For example, a "Sitemaps" record MUST NOT terminate a group." `Content-Signal` is such an "other record"; the RFC does not define its scope. Its group scope comes from the Content Signals examples (§3).

Grammar §2.2: `group = startgroupline *(startgroupline / emptyline) *(rule / emptyline)`, `product-token = identifier / "*"` — several `user-agent` lines, `*` among them, may open one group.

## 2. Group selection, reproduced with a common parser (Allow/Disallow; no parser reads Content-Signal)

```
$ python3 -I - <<'EOF'   (urllib.robotparser)
separate groups:   "User-agent: *\nDisallow: /private/\n\nUser-agent: GPTBot\nAllow: /"
one group:         "User-agent: *\nUser-agent: GPTBot\nDisallow: /private/"
EOF
## separate groups
  can_fetch('GPTBot', '/private/x') = True
  can_fetch('OtherBot', '/private/x') = False
## one group, GPTBot listed with *
  can_fetch('GPTBot', '/private/x') = False
  can_fetch('OtherBot', '/private/x') = False
```

GPTBot with a group of its own ignores the `*` group; listed in the `*` group it gets the same lines.

## 3. Where Content-Signal is documented, and whether the caveat exists

cloudflare-docs `production` @ `8328f9a4274b57cd1c45f3f7cf65af494db6ec32`, `gh search code --repo cloudflare/cloudflare-docs Content-Signal`:

```
public/robots.txt
src/content/changelog/browser-run/2026-08-31-crawl-content-use.mdx
src/content/changelog/fundamentals/2026-02-12-markdown-for-agents.mdx
src/content/changelog/fundamentals/2026-07-13-markdown-for-agents-header-preservation.mdx
src/content/docs/ai-crawl-control/features/track-robots-txt.mdx
src/content/docs/ai-search/configuration/data-source/website/parse-types.mdx
src/content/docs/bots/additional-configurations/managed-robots-txt.mdx
src/content/docs/browser-run/quick-actions/crawl-endpoint.mdx
src/content/docs/fundamentals/reference/markdown-for-agents.mdx
worker/index.preview.ts
```

- `bots/additional-configurations/managed-robots-txt.mdx` — the main page ("robots.txt setting"): sections Compatibility, Implementation, Content Signals Policy (+ caution about Google Search Console "Syntax not understood"), Content use signal. Every example puts `Content-signal` in the `User-Agent: *` group only. No word about group precedence.
- `browser-run/quick-actions/crawl-endpoint.mdx` §Content Signals: examples `User-Agent: *` + `Content-Signal: …`; no group caveat. `browser-run/reference/robots-txt.mdx`: per-UA examples for `CloudflareBrowserRenderingCrawler`, no Content-Signal, no caveat.
- `ai-crawl-control/features/track-robots-txt.mdx:28`: links to the managed page only.
- `gh search code … "9309"` → only WAF/WARP hits; RFC 9309 is not cited anywhere in the docs.
- grep `user-agent group|own group|its own group|specific group|\* group|wildcard group|9309` over `bots/`, `ai-crawl-control/`, `partials/bots`, `partials/ai-crawl-control` → no hits.

contentsignals.org (Cloudflare-run SPA; `curl https://contentsignals.org/` → 200, app shell; text taken from `/assets/index-DmI7GCMY.js`):
- "Advanced Usage → Targeting Specific User-Agents: You can apply rules to specific bots instead of all of them." Example: three groups (`googlebot`, `bingbot`, `OAI-Searchbot`), each with its own `Content-Signal` line → the policy treats the line as part of a group.
- No statement that a named group hides the `*` group's signal.
- Repository: none linked from the site (only a dash.cloudflare.com playground link). The vocabulary has an IETF draft repo, `l-romm/draft-romm-aipref-vocab-contentsignals` (`draft-romm-aipref-contentsignals.md`, 130 lines): no mention of robots.txt groups, user-agent or RFC 9309. Not a fit for this note.

→ The caveat is not stated anywhere checked. Draft written.

## 4. Cloudflare's own managed robots.txt (docs example site), read-only

```
$ curl -sS https://www.crawlstop.com/robots.txt   # 200 text/plain, 137 lines; non-comment lines:
User-agent: *
Content-Signal: search=yes,ai-train=no,use=reference
Allow: /
User-agent: Amazonbot
Disallow: /
… (29 more named groups, each only `Disallow: /`: Applebot-Extended, Bytespider, CCBot, ClaudeBot, Diffbot, Google-Extended, GPTBot, …)
User-agent: *
Disallow: /lp
Disallow: /feedback
Disallow: /langtest
Sitemap: https://www.crawlstop.com/sitemap.xml
```

The managed file puts the signal only in the `*` group; the named crawlers get their own groups with `Disallow: /` and no signal. For them it is moot (they are disallowed). It matters when a site has named groups that allow crawling — written by hand, or in the origin file that the managed content is prepended to. cloudflare-docs' own `public/robots.txt` has a single `User-agent: *` group with the signal (no named groups) — correct.

## 5. Our workaround (unchanged, for reference)

```
$ curl -sS https://s.morgunov.tech/robots.txt | grep -v '^#'
User-agent: *
User-agent: GPTBot
… (OAI-SearchBot, ChatGPT-User, ClaudeBot, Claude-SearchBot, Claude-User, PerplexityBot, Perplexity-User, Google-Extended, Applebot-Extended)
Content-Signal: search=yes, ai-input=yes, ai-train=yes
Allow: /
Sitemap: https://s.morgunov.tech/sitemap.xml
```

`~/about-me-page/docs/seo.md:25`, CHANGELOG v4.3.0 (one group; Yandex reports each Content-Signal line as an unknown directive), `~/fingerprint/CHANGELOG.md` 3.3.3 (same).

## 6. Duplicates (2026-12-07)

`gh search issues --repo cloudflare/cloudflare-docs --include-prs`, open + closed:
- `"content signals"`, `"content signal"`: #33756 (managed robots.txt instructions), #25534 (GSC warning note — the existing caution), #25377 (adds Content-Signal), #26967 (closed: remove Content-signal from docs robots.txt), #29095 (/crawl and Content Signals), #31794 (content-use signal), #29038/#29039 (readability), #32045/#32046 (Markdown for Agents) — none about group precedence.
- `robots.txt in:title`: 25 hits incl. #34454, #31472, #27840 (Browser Rendering robots.txt reference), #29198 (existing robots.txt not included), #29245 — none about groups.
- `Content-Signal`, `content signals robots.txt`, `managed robots.txt user-agent group`, `robots.txt Content-Signal group`, `RFC 9309`, `contentsignals` → nothing relevant.
- `gh pr list --state open --search robots.txt` → none; open `product:bots` PRs (#35455, #35394, #35317, #34935, #34711, #34688) do not touch `managed-robots-txt.mdx`.
- cloudflare/workers-sdk `"content signal"` → no results.

## 7. Branch

Clone `$B/cloudflare-docs`, branch `bots-content-signal-groups`, commit `62eeb816f` ("[Bots] Note that Content-Signal applies per user-agent group") on `production` `8328f9a42`, unpushed. One file: `src/content/docs/bots/additional-configurations/managed-robots-txt.mdx` (+16 lines: subsection "Content signals and user-agent groups" at the end of "Content Signals Policy", after the existing caution). Not built locally (sparse checkout); `.mdx` is outside the prettier scripts; the only link is external (rfc-editor.org).
