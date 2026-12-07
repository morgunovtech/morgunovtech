target: https://developers.google.com/safe-browsing/reference/rest/v5/hashes/search — «Send feedback» at the bottom of the page (needs a Google login)
kind: web-form (owner)
verdict: owner
chars: 800
---
Safe Browsing v5 hashes.search: with a valid key, $alt=json returns 400 "Unsupported Output Format"; with an invalid key the error comes back as JSON.

GET https://safebrowsing.googleapis.com/v5/hashes:search?key=KEY&hashPrefixes=...&$alt=json
- Valid key: HTTP 400, "Unsupported Output Format".
- Invalid key: HTTP 400, error as JSON (API_KEY_INVALID).
- Without $alt: the response is protobuf, errors included.

The same parameter is accepted or refused depending on the key. The v5 reference shows a "JSON representation" of the response but does not mention $alt or say that protobuf is the only wire format for this method. A client tested only against the invalid-key case broke on real keys.

Please document the supported output formats for v5 hashes.search, or accept $alt=json consistently.
