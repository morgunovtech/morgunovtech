# safe-browsing-v5-alt-json (checked 2026-12-07)

Vendor docs read:
- https://developers.google.com/safe-browsing/reference/rest/v5/hashes/search: the response body is described only under «JSON representation» headings (`{ "fullHashes": [...], "cacheDuration": string }`). No mention of `$alt`, protobuf, output format or content type. No «Send feedback» link visible in the fetched text (the button is rendered by the page; owner to confirm).
- https://developers.google.com/safe-browsing/reference/rest (overview): lists v5alpha1/v5/v4 methods; no mention of JSON, protobuf, `$alt`.
So the docs neither promise JSON nor document `$alt`; the draft says exactly that.

Our recorded responses:
- `~/SocialBot/CHANGELOG.md:77` (1.25.2): `$alt=json` refused with «Unsupported Output Format» once the key is valid; wrong key's error still JSON.
- `~/SocialBot/bot/linkcheck/sources.py:115-120`: same comment, dated 2026-12-01.
- `~/SocialBot/tests/test_linkcheck.py:240-256`: GOOGLE_BAD_KEY is Google's real protobuf answer to a wrong key (google.rpc.ErrorInfo API_KEY_INVALID); `:256` asserts no `$alt` param is sent.
- `~/SocialBot/tests/test_linkcheck.py:293`: `Resp(400, raw=b"\x12\x1bUnsupported Output Format", content_type="application/x-protobuf")` -> "http:400".

Premise that did not hold exactly:
- `~/SocialBot/CHANGELOG.md:89` (1.25.1) claims `$alt=json` answers JSON; 1.25.2 (:77) supersedes it. The draft therefore does not say "invalid key + $alt" vs "without $alt" beyond what 1.25.2 and the test fixture record.
- The recorded "invalid key" JSON error: the 1.25.2 text says it comes as JSON; the fixture at :240-256 is protobuf (a wrong key WITHOUT `$alt`). The JSON error with an invalid key is only in the changelog, not a saved byte fixture. The owner may re-run one curl with a deliberately wrong key to confirm before sending (no real key needed).
