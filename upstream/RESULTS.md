# Upstream contributions: results

Local session on the owner's Mac, 2026-12-07, working through `HANDOFF-2026-12-06.md`. The owner confirmed publishing in chat. Evidence for every claim is in `verify/<slug>.md`, and the posted texts are in `drafts/<slug>.md`. Item 1.3 is the exception: it goes to Cloudflare privately first, so its write-up is not in this public repository.

## All items

| Item | Action | URL | Status | Note |
|---|---|---|---|---|
| 1.1 Nager.Date: Uzbekistan provider | PR | https://github.com/nager/Nager.Date/pull/1233 | open | Labour Code art. 208; 7 fixed dates; hayits left TODO as in KZ, follow-up offered; 4560 tests pass |
| 1.2 IBM/plex: U+02BB/U+02BC width | issue | https://github.com/IBM/plex/issues/747 | open | all families/styles of the latest release; Noto Sans/Inter compared; premise corrected: the 0.6 em width predates #575 (v1.0.0, 2018) |
| 1.3 HTMLRewriter: `removeAndKeepContent()` on raw text / RCDATA elements | private report first (owner) | — | owner | All ten elements reproduce. Cloudflare has handled markup slipping past lol-html as security advisories, so the docs PR is held until Cloudflare classifies the report (HackerOne `cloudflare`, or "Report a vulnerability" on cloudflare/lol-html). The report text and the held docs patch are with the owner, outside git. |
| 1.4 cloudflare-docs: HEAD skips onRequestGet | docs PR | https://github.com/cloudflare/cloudflare-docs/pull/36138 | open | Reproduced locally and on a temporary classic Pages project, which was created with `--force` and deleted after the check. Without `--force`, wrangler 4.171 `pages project create` makes a Worker instead; that accidental Worker was deleted at once. |
| 1.5 Safe Browsing v5: `$alt=json` | web feedback | https://developers.google.com/safe-browsing/reference/rest/v5/hashes/search | owner | Tried in Chrome on 2026-12-07. The page's only feedback control ("Was this helpful?", thumbs down) takes a reason category and has no text field; nothing was submitted. The only free-text channel linked from the page is the Google Group https://groups.google.com/group/google-safe-browsing-api, where a post is public and shows the posting account. Text below. |
| 1.6 Yandex Webmaster API: read needs `webmaster:verify` | support form | https://yandex.ru/dev/webmaster/doc/ru/troubleshooting | owner | The form (forms.yandex.ru/surveys/2201, opens only embedded in this page) asks for name, email, site address and consent to the privacy policy; the token field is optional and must stay empty. Subject and message were typed in Chrome on 2026-12-07; the personal fields, the consent and the sending are the owner's. Text below. |
| 2.1 mediapipe#6407: usage logger | comment | https://github.com/google-ai-edge/mediapipe/issues/6407#issuecomment-7469185307 | posted | Tested on 1.3.0. Premises corrected: at most 1 POST per minute per task, and only while there is new usage; a CSP block is 1 attempt per task (2 console errors), not a stream. Proposal: back the flag, or document the host and how to block it in the privacy notice (opt-out was refused in #6291 and #6306). |
| 2.2 tesseract.js#1089: createWorker hang | review (comment) | https://github.com/naptha/tesseract.js/pull/1089#pullrequestreview-6214628626 | posted | HTTP-404 langPath: 7.0.0 and master hang, PR head rejects and exits; Node + headless Chrome |
| 2.3 cloudflare-docs#35597: PBKDF2 limit | comment | https://github.com/cloudflare/cloudflare-docs/pull/35597#issuecomment-7469118257 | posted | exact runtime message + Error 1101 in prod; local wrangler dev has no cap (reproduced, workerd source linked); our CHANGELOG v2.1.1 is correct, nothing to fix |
| 2.4 Dependabot cooldown for Docker | — | — | skipped | as the handoff says: no Dependabot PR held back by cooldown was found |
| 3.0 WeasyPrint #3009 | release check | — | check after release (checked 2026-12-07) | not in 70.0 (the latest); milestone 71.0. Then the workaround in our private repo can go |
| 3.0 aiogram #2115 | release check | — | check after release (checked 2026-12-07) | Not in 3.34.0 (the latest). After the next 3.x release, drop the three read overrides of `LeanMemoryStorage` in `Tofs_DevOps_bot/handlers/common.py` and keep `_drop_if_empty`, because `clear()` still leaves an empty record on dev-3.x (reproduced). |
| 3.0 fetch-metadata #727 | release check | — | check after release (checked 2026-12-07) | Not in v3.1.0 (release PR #706 for v3.2.0 is open). Decision: keep our digest-only step, which is stricter than `previous-version == new-version`. After v3.2.0, only reword its comment. |
| 3.1 aiogram: empty record after `clear()` | — | — | skipped | Deliberate on 3.x: the 3x-05 plan puts pruning out of scope. 4.0 already does it (F-01, #2079 on dev-4.x). |
| 3.2 Fingerprint: drop the ws override | own PR + release | https://github.com/morgunovtech/Fingerprint/pull/62 | merged, tag v3.3.9 (fda3890), live footer v3.3.9, Worker deployed | wrangler ^4.171.0 brings miniflare, which pins ws 8.23.1; `npm audit` finds 0 vulnerabilities without the override. The owner deployed the Worker from the Mac on 2026-12-07 at 07:32 UTC (`npm ci && npm run deploy`, wrangler 4.171.0, version id bcd8fbe4-f4aa-4acf-b19c-c8b8684627a3). Both `fprint.morgunov.tech/api/health` and the workers.dev address report 3.3.9. `/api/whoami`, `/api/stats`, `/api/speedtest/ping`, `/api/speedtest/download` and `/api/scan` answer 200. |
| 4.1 tesseract.js: PSM for photos | docs PR (FAQ) | https://github.com/naptha/tesseract.js/pull/1098 | open | measured on 30 images; PSM 3 vs 11 trade-off described, default 6 kept (#758) |
| 4.2 cloudflare-docs: Content-Signal is per user-agent group | docs PR | https://github.com/cloudflare/cloudflare-docs/pull/36139 | open | RFC 9309 §2.2.1; third cloudflare publication, spaced by other orgs |
| 4.3 pip-audit: one expected skip under `--strict` | — | — | skipped | Premise corrected: a direct-URL wheel of a package that is on PyPI audits fine; what fails is "not on PyPI". In #664 and #874 the maintainer prefers no new flags and post-processing `--format=json`, so a comment on #209 would mostly be a +1. The text is ready in `drafts/pip-audit-url-strict.md` if the owner wants it posted anyway. |
| 4.4 Railway: template project does not offer the update | community post | https://station.railway.com | owner | Posting needs a Railway login (not signed in to Station in Chrome on 2026-12-07). The docs promise a notification (https://docs.railway.com/templates/updates). Searched Station: no duplicate. Related: https://station.railway.com/questions/how-to-keep-this-template-latest-885113a1 (image-based template, "thinks it's on the latest version", workaround "Redeploy source image"). Text below. |
| 4.5 mediapipe: no-SIMD runtime removed | — | — | skipped | Premise corrected: it was removed in 1.2.2, not 1.2.3, and the v1.2.2 release notes say so ("Remove non-SIMD WebAssembly builds…"). The handoff asked for an issue only if the notes were silent. |
| FoundYou: facts found on the way (1.1, 4.5) | own PR + release | https://github.com/morgunovtech/FoundYou/pull/116 | merged (ee8cee2), tag and release v1.10.2, live `<meta name="build">` = ee8cee2 | Uzbekistan has not announced a 2027 Ramazon hayit date, so the hard-coded 2027-03-09 is removed and the computed 2027-03-10 is marked `approximate`. Uzbekistan's holiday cache key is versioned (`holidays-table-v2`) so the edge cache drops the old list. The Qurbon hayit 2026 source is the decree at president.uz/ru/lists/view/9233. The comments in `prepare-assets.mjs` and `useImageAnalysis.ts` now say MediaPipe 1.2.2. |

## Texts for web forms, ready to paste

### 1.5 Google Safe Browsing: a post in https://groups.google.com/group/google-safe-browsing-api (the page itself has no text feedback)

```
Safe Browsing v5 hashes.search: with a valid key, $alt=json returns 400 "Unsupported Output Format"; with an invalid key the error comes back as JSON.

GET https://safebrowsing.googleapis.com/v5/hashes:search?key=KEY&hashPrefixes=...&$alt=json
- Valid key: HTTP 400, "Unsupported Output Format".
- Invalid key: HTTP 400, error as JSON (API_KEY_INVALID).
- Without $alt: the response is protobuf, errors included.

The same parameter is accepted or refused depending on the key. The v5 reference shows a "JSON representation" of the response but does not mention $alt or say that protobuf is the only wire format for this method. A client tested only against the invalid-key case broke on real keys.

Please document the supported output formats for v5 hashes.search, or accept $alt=json consistently.
```

### 1.6 Yandex Webmaster: the API question form on https://yandex.ru/dev/webmaster/doc/ru/troubleshooting

Subject (Тема): `API Вебмастера: право только на чтение статистики`. Message (Сообщение):

```
Яндекс Вебмастер API: прошу отдельное право только на чтение (или чтобы webmaster:hostinfo хватало для методов чтения).

С токеном только с webmaster:hostinfo список сайтов отвечает, а чтение популярных запросов сайта даёт 403 ACCESS_FORBIDDEN (зафиксировано 30.11.2026). Чтобы получить данные, в инструкции https://yandex.ru/dev/webmaster/doc/ru/tasks/how-to-get-oauth предлагается указать ещё webmaster:verify. Это право позволяет токену добавлять сайты в Вебмастер, хотя приложению нужно только читать статистику.

Получается, что для чтения нужно выдавать право на изменение. Пожалуйста, добавьте право только на чтение статистики (запросы, индексация, диагностика) либо разрешите чтение методам при webmaster:hostinfo. Если так задумано, опишите в документации, какие методы какого права требуют.
```

### 4.4 Railway: a new post on https://station.railway.com (Feedback or Help)

Title:

```
Template-deployed project says "latest version" until I click "Check for updates" in Settings
```

Body:

```
A project created from a GitHub-based template stays on its version, and the service's Settings say "You're on the latest version of this repository". The new version appears only after Settings > Source > Upstream Repo > "Check for updates" ("New version of the upstream repo available!" > "Update" > confirm. In our test the project went from 1.20.1 to 1.20.2 this way).

The docs (https://docs.railway.com/templates/updates) say: "If an upstream update is available, you will receive a notification." The project did not offer the update by itself, so template users stay on the old version unless they know the manual path.

Is a notification expected for templates deployed from a GitHub repo, and where is it shown? If not, could the docs name the Check for updates path?
```

## Out of scope, found in our repositories (not changed)

- `Fingerprint/worker/src/whoami.js:103-107`: `header_order` is in alphabetical order, because the Fetch API sorts headers, but the page shows it as the order on the wire.
- `good-pass/src/breachCheck.js`: the HIBP proxy does not send `Add-Padding: true`.
