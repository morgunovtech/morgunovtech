# Verify: naptha/tesseract.js docs PR — page segmentation mode for photos (handoff item 4.1)

Date: 2026-12-07. SCRATCH = `<session scratchpad>/tesseract`.
Versions: tesseract.js 7.0.0 and tesseract.js-core 7.0.0 from npm (`SCRATCH/v700`, `--ignore-scripts`), Node 26.14.0,
macOS 27.2 on Apple M3 Max, Python 3.13 + Pillow 13.0.0 (via `uv run`), FoundYou (`~/meta-data`) at 75ab626 (2026-12-04),
read only. naptha/tesseract.js master = a1ca80d (2026-05-16, `git ls-remote` today: unchanged).

## 1. Default PSM — source and docs

- tesseract.js sets no PSM of its own: `tessedit_pageseg_mode` is passed only from user `setParameters`; the one place
  that touches it, `src/worker-script/index.js:378-397` (master), switches to `PSM.AUTO` temporarily for `FindLines`
  during auto-rotation and restores the user's value.
- So the default is the Tesseract API's. tesseract.js-core v7.0.0 has submodule `third_party/tesseract` =
  Balearica/tesseract@2a9c1c49c360462733c386d2a44fcd22c4e21411 (`gh api .../contents/third_party/tesseract?ref=v7.0.0`).
  There, `src/ccmain/tesseractclass.cpp:77`:
  `INT_MEMBER(tessedit_pageseg_mode, PSM_SINGLE_BLOCK,` — preceded by "The default for pageseg_mode is the old behaviour".
  https://github.com/Balearica/tesseract/blob/2a9c1c49c360462733c386d2a44fcd22c4e21411/src/ccmain/tesseractclass.cpp#L77
- The Tesseract CLI: tesseract-ocr/tesseract@043c237ba0027aa836be7a94813dfbded8e24bb1 `src/tesseract.cpp:669`
  `tesseract::PageSegMode pagesegmode = tesseract::PSM_AUTO;`
  https://github.com/tesseract-ocr/tesseract/blob/043c237ba0027aa836be7a94813dfbded8e24bb1/src/tesseract.cpp#L669
- tesseract.js docs already state it: `docs/faq.md:50` ("Tesseract.js and the Tesseract API use a default `pms` of `6`
  (`PSM_SINGLE_BLOCK`), while the Tesseract CLI uses a default `psm` of `3` (`PSM_AUTO`)" — inside the "different results
  vs. Tesseract CLI" answer, typo `pms` is upstream's); `docs/api.md:139` (table: default `PSM.SINGLE_BLOCK`);
  `docs/examples.md:65-80` (example sets `PSM.SINGLE_BLOCK`). Nothing in the docs says when to change it.
- Exported constants (7.0.0): `PSM.AUTO "3"`, `PSM.SPARSE_TEXT "11"`, `PSM.SINGLE_BLOCK "6"`.
- Tessdoc, https://tesseract-ocr.github.io/tessdoc/ImproveQuality.html#page-segmentation-method : "By default Tesseract
  expects a page of text"; the list marks 3 as "(Default)", 6 "Assume a single uniform block of text.", 11 "Sparse text.
  Find as much text as possible in no particular order." No advice specific to photos.
- Issue #758 (closed 2023-05-12, maintainer Balearica): kept PSM 6 as the default because PSM 3 dropped a line of
  `bill.png`; ends with "We should consider documenting useful configuration settings to make this easier." The draft
  PR is that documentation, not a change of default.

## 2. Bench — PSM isolated

Source of images and truth: `~/meta-data/public/test/ocr-bench/` (30 pictures + `truth.json`, `zz-pass.png` excluded as
in the original bench) copied to `SCRATCH/bench/img/`. 26 are drawn by FoundYou's generator (4 screenshots, 21 photos
with text, 1 photo with no text); 4 are real photos with no text, licences unchecked — not named here, not attached
anywhere. Language data: `~/meta-data/public/ocr/7.0.0/lang/{eng,rus}.traineddata.gz` copied to `SCRATCH/bench/lang/`
(sha256-identical to @tesseract.js-data 4.0.0_best_int).

Preprocessing, once, the same for every mode — `SCRATCH/scripts/preprocess.py`, a copy of FoundYou's
`preprocessImage()` (`~/meta-data/src/hooks/useOCR.ts:304-390`): longest side capped at 2000 px; above 1 MP grayscale
(0.299/0.587/0.114) and contrast 1.4 around 128; saved as PNG to `SCRATCH/bench/pre/`.
Drawn photos 4000×3000 → 2000×1500; screenshots 1170×2532 → 924×2000.

`SCRATCH/scripts/bench-psm.cjs` (`node bench-psm.cjs SCRATCH/v700/node_modules/tesseract.js SCRATCH/bench runN.json`):
one worker per mode `default` (no `setParameters`), `6`, `3`, `11`; each `createWorker('rus+eng', 1, { langPath, cachePath })`
(OEM 1 by default); one warm-up recognition per worker, not counted; then every image through every mode in turn.
Scoring as FoundYou's bench defines it (`~/meta-data/docs/ocr-bench-2026-12-04.md`): words = split on anything but
letters, digits and `'`, case-insensitive; this tokenizer gives exactly 571 truth words for the 30 pictures, the
bench's number. Found = truth words present in the output (multiset). Extra = output words not in the image's truth set.
Time = one `recognize()` with the engine loaded. Raw output only — none of FoundYou's filters.

Run 1 (`SCRATCH/bench/run1.json`, `run1-table.md`); cells = found (+extra) time:

| image | words | default | PSM 6 | PSM 3 | PSM 11 |
| --- | --- | --- | --- | --- | --- |
| 01-chat-light | 51 | 48 (+1) 0.28 s | 48 (+1) 0.28 s | 48 (+1) 0.29 s | 48 (+1) 0.32 s |
| 02-chat-dark | 51 | 50 (+1) 0.54 s | 50 (+1) 0.53 s | 50 (+1) 0.54 s | 50 (+1) 0.55 s |
| 03-uz-screen | 42 | 39 (+3) 0.39 s | 39 (+3) 0.38 s | 39 (+3) 0.40 s | 39 (+3) 0.43 s |
| 04-en-screen | 27 | 27 (+0) 0.28 s | 27 (+0) 0.44 s | 27 (+0) 0.19 s | 27 (+0) 0.18 s |
| 05-sign-large | 5 | 4 (+224) 4.22 s | 4 (+224) 4.02 s | 5 (+0) 0.17 s | 5 (+57) 0.83 s |
| 06-sign-persp | 5 | 1 (+306) 4.75 s | 1 (+306) 4.78 s | 0 (+0) 0.16 s | 5 (+76) 1.22 s |
| 07-sign-small | 5 | 4 (+414) 6.15 s | 4 (+414) 6.09 s | 2 (+8) 0.28 s | 3 (+124) 1.77 s |
| 08-doc | 44 | 44 (+447) 7.23 s | 44 (+447) 7.12 s | 44 (+0) 0.39 s | 42 (+107) 1.85 s |
| 09-doc-tilt12 | 44 | 18 (+489) 7.65 s | 18 (+489) 8.03 s | 0 (+0) 0.17 s | 16 (+123) 1.85 s |
| 10-doc-small | 44 | 11 (+440) 7.20 s | 11 (+440) 7.16 s | 1 (+4) 0.21 s | 3 (+128) 1.82 s |
| 11-plate | 4 | 2 (+359) 5.99 s | 2 (+359) 6.03 s | 0 (+0) 0.16 s | 2 (+95) 1.34 s |
| 12-plate-small | 4 | 1 (+367) 6.68 s | 1 (+367) 6.41 s | 0 (+5) 0.23 s | 1 (+95) 1.43 s |
| 13-plate-persp | 4 | 3 (+392) 5.65 s | 3 (+392) 5.72 s | 0 (+7) 0.24 s | 2 (+98) 1.46 s |
| 14-parcel | 25 | 22 (+364) 5.91 s | 22 (+364) 5.90 s | 24 (+15) 0.47 s | 22 (+131) 1.87 s |
| 15-parcel-small | 25 | 2 (+430) 6.24 s | 2 (+430) 6.36 s | 2 (+15) 0.35 s | 19 (+153) 2.19 s |
| 16-shop | 4 | 2 (+309) 4.67 s | 2 (+309) 4.66 s | 1 (+2) 0.19 s | 3 (+96) 1.40 s |
| 17-low-contrast | 8 | 8 (+304) 4.08 s | 8 (+304) 4.10 s | 8 (+7) 0.31 s | 8 (+105) 1.67 s |
| 18-badge | 8 | 5 (+434) 7.02 s | 5 (+434) 7.01 s | 7 (+7) 0.31 s | 6 (+115) 1.62 s |
| 19-sign-blur | 5 | 3 (+218) 3.73 s | 3 (+218) 3.67 s | 5 (+0) 0.22 s | 5 (+87) 1.18 s |
| 20-doc-blur | 44 | 40 (+397) 6.62 s | 40 (+397) 6.71 s | 40 (+8) 0.45 s | 40 (+110) 1.83 s |
| 21-no-text | 0 | 0 (+420) 6.63 s | 0 (+420) 6.60 s | 0 (+5) 0.22 s | 0 (+101) 1.33 s |
| 22-doc-tilt20 | 44 | 7 (+514) 7.62 s | 7 (+514) 7.53 s | 0 (+0) 0.16 s | 3 (+153) 1.97 s |
| 23-doc-tilt-8 | 44 | 19 (+496) 7.35 s | 19 (+496) 7.44 s | 0 (+0) 0.17 s | 27 (+126) 1.89 s |
| 24-sign-tilt15 | 5 | 0 (+239) 3.43 s | 0 (+239) 3.51 s | 0 (+2) 0.21 s | 2 (+92) 1.17 s |
| 25-parcel-tilt-18 | 25 | 3 (+441) 6.36 s | 3 (+441) 6.37 s | 0 (+4) 0.21 s | 1 (+149) 1.96 s |
| 26-plate-tilt10 | 4 | 3 (+360) 5.11 s | 3 (+360) 5.11 s | 0 (+0) 0.15 s | 1 (+92) 1.32 s |
| real photo 1 (no text) | 0 | 0 (+126) 1.54 s | 0 (+126) 1.52 s | 0 (+0) 0.09 s | 0 (+35) 0.33 s |
| real photo 2 (no text) | 0 | 0 (+339) 4.55 s | 0 (+339) 4.55 s | 0 (+0) 0.12 s | 0 (+135) 1.37 s |
| real photo 3 (no text) | 0 | 0 (+445) 6.24 s | 0 (+445) 6.23 s | 0 (+0) 0.12 s | 0 (+80) 0.76 s |
| real photo 4 (no text) | 0 | 0 (+380) 6.91 s | 0 (+380) 6.99 s | 0 (+0) 0.15 s | 0 (+71) 0.57 s |

Run 2 (`run2.json`, same command, separate process): every found/extra count and every output text identical to run 1
(`texts differing run1 vs run2: 0`); times differ. Group figures, `SCRATCH/scripts/summary.cjs`:

```
== run1
screens: 4 images, 171 words
  6       found 164 (96%)  extra/image 0–3  time/image 0.28–0.53 s
  3       found 164 (96%)  extra/image 0–3  time/image 0.19–0.54 s
  11      found 164 (96%)  extra/image 0–3  time/image 0.18–0.55 s
photosWithText: 21 images, 400 words
  default found 202 (51%)  extra/image 218–514  time/image 3.43–7.65 s  total 123.7 s
  6       found 202 (51%)  extra/image 218–514  time/image 3.51–8.03 s  total 123.7 s
  3       found 139 (35%)  extra/image 0–15  time/image 0.15–0.47 s  total 5.2 s
  11      found 216 (54%)  extra/image 57–153  time/image 0.83–2.19 s  total 33.6 s
framesNoText: 5 images, 0 words
  6       found 0  extra/image 126–445  time/image 1.52–6.99 s  total 25.9 s
  3       found 0  extra/image 0–5  time/image 0.09–0.22 s  total 0.7 s
  11      found 0  extra/image 35–135  time/image 0.33–1.37 s  total 4.4 s
all: 30 images, 571 words
  6       found 366 (64%)  total 151.3 s
  3       found 303 (53%)  total 7.3 s
  11      found 380 (67%)  total 39.5 s
default text === PSM 6 text: 30/30
== run2
photosWithText: 21 images, 400 words
  default found 202 (51%)  extra/image 218–514  time/image 3.41–7.52 s  total 120.4 s
  6       found 202 (51%)  extra/image 218–514  time/image 3.4–7.49 s  total 120.3 s
  3       found 139 (35%)  extra/image 0–15  time/image 0.15–0.46 s  total 5.1 s
  11      found 216 (54%)  extra/image 57–153  time/image 0.84–2.1 s  total 33.1 s
framesNoText: 5 images, 0 words
  6       found 0  extra/image 126–445  time/image 1.51–6.83 s  total 25.6 s
  3       found 0  extra/image 0–5  time/image 0.09–0.22 s  total 0.7 s
  11      found 0  extra/image 35–135  time/image 0.33–1.36 s  total 4.3 s
all: 30 images, 571 words
  6       found 366 (64%)  total 147.2 s
  3       found 303 (53%)  total 7.2 s
  11      found 380 (67%)  total 38.8 s
default text === PSM 6 text: 30/30
```

Time per photo with text across both runs: PSM 6/default 3.40–8.03 s, PSM 3 0.15–0.47 s, PSM 11 0.83–2.19 s.
Run-to-run spread is not uniform: the largest relative difference among readings over 0.3 s is 66% (04-en-screen,
PSM 6, 0.44 s vs 0.15 s), so the draft gives ranges from both runs and no "within N %" claim.

Robustness of "found" to short tokens (run 1, words of 3+ characters only):
photos with text, 302 words — PSM 6 144 (48%), PSM 3 107 (35%), PSM 11 149 (49%);
all 30, 441 words — PSM 6 278 (63%), PSM 3 241 (55%), PSM 11 283 (64%). Same order as with all words.

What the numbers support (and the FAQ text says nothing beyond it):
- Default output is PSM 6 output (30/30 identical texts).
- On photos PSM 6 returns 218–514 words not in the image per photo and 126–445 on frames with no text; it takes
  3.4–8.0 s per photo vs 0.15–0.47 s (PSM 3) and 0.8–2.2 s (PSM 11).
- PSM 3: few extra words (0–15), but loses text it does not see as a block — 0 of 44 on each of the three tilted
  documents (8°, 12°, 20°), 0 of 5 on the perspective sign, 0 of 5 on the 15° sign. So it is not "better" overall:
  202 → 139 found on photos.
- PSM 11: most found (216/400), extra 57–153 per photo, i.e. fewer than PSM 6 and more than PSM 3.
- Screenshots: all modes find 164/171 with the same 5 extra words.

Premise check against the handoff and the `useOCR.ts:70-83` comment ("300–470 words of noise in 7–10 s"): isolated,
in Node, raw output, PSM 6 gives 218–514 extra words in 3.4–8.0 s per photo. The draft uses these numbers. The
2026-12-04 bench's 48% → 87% compares FoundYou's whole pipeline (several modes + filters, Chromium) and is not used.

## 3. FAQ snippet check

The snippet as committed, with only the package path and image path substituted (`SCRATCH/scripts/faq-snippet.cjs`),
run from `SCRATCH/bench/cache` (cached `eng.traineddata`, no download) on `pre/05-sign-large.png`: exit 0; prints text,
among it `27` and `Navoiy ko'chasi` (the English-script words of the sign) plus sparse noise, as PSM 11 is expected to.

## 4. Clone and commit (unpushed)

`SCRATCH/repo` = clone of naptha/tesseract.js; branch `docs/faq-psm-photos` from master a1ca80d; commit 2304da3
"Add FAQ entry on page segmentation mode for photos", `docs/faq.md | 21 +++++++`, message ends with a blank line and
the Co-Authored-By trailer. The new section sits after "What configuration settings should I use?"; its link
`#why-am-i-getting-different-results-vs-tesseract-cli` matches the existing heading "Why am I getting different results
vs. Tesseract CLI?". No `git push`, no fork.

## 5. Policy and duplicates

- No CONTRIBUTING, no PR template, no AI-contribution policy (community profile: contributing and PR template null;
  no naptha/.github repo); README "Contributing" asks to run lint and tests — not applicable to a Markdown-only change.
- `gh search prs --repo naptha/tesseract.js` "psm", "page segmentation", "pageseg" → only #1073 (open: types/docs for
  recognize parameters in `docs/api.md`, `src/index.d.ts`, tests — does not touch `docs/faq.md`). Open PRs matching "faq": none.
- `gh search issues` "psm", "pageseg", "page segmentation", "PSM 3", "SINGLE_BLOCK", "PSM.AUTO", "sparse text",
  "default psm", "photo", "scene text" → #758 (closed, "Investigate changing default PSM value to AUTO"), #730 (closed,
  vertical Chinese garbled), #1084 (open, AUTO_OSD 180° vs CLI), #391 (open, AUTO_ONLY still returns OCR), #963 (open,
  angled text fails), #783 (closed, iPhone images) — none asks for photo guidance in the docs. "garbage output" and "noise words"
  were hit by the search rate limit and not re-run.
- An issue proposing to change the default would repeat #758; the docs PR follows the maintainer's own suggestion there.

## Not checked

- Browser (the bench ran in Node only); other languages than rus+eng; OEM other than 1; PSM 4/7/12.
- Real-world photos with text: none with checked licences, so photos with text are the drawn ones only.
