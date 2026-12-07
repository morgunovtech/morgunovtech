# Verify: mediapipe-nosimd-1.2.3 (handoff 4.5)

Date: 2026-12-07. Machine: macOS 27.2.1 arm64, Node v26.14.0, npm registry and `gh` as of that date.
SCRATCH = a session scratch directory (`.../scratchpad/mediapipe`); nothing written outside it except this file and the draft.

Premise from the handoff (from FoundYou CHANGELOG 1.5.1, `[из репо]`): "1.2.3 dropped `vision_wasm_nosimd_internal.{js,wasm}` and the SIMD probe in `FilesetResolver.forVisionTasks`, without a note in the release notes."

Result: **the premise is wrong on both counts.** The no-SIMD runtime and the SIMD probe were removed in **1.2.2** (first nightly without them: `1.2.0-rc.20261029`), and the **v1.2.2 release notes say so** ("Remove non-SIMD WebAssembly builds from the MediaPipe Tasks Web SDK."). FoundYou jumped from 1.2.0 (lockfile) straight to 1.2.3, so it saw the change at 1.2.3. Verdict: skip.

## 1. Versions on npm

```
$ npm view @mediapipe/tasks-vision dist-tags --json
{ "latest": "1.3.0", "nightly": "1.3.1-rc.20261206" }

$ npm view @mediapipe/tasks-vision time --json | grep -E '"1\.2\.[0-4]"|"1\.3\.0"'
  "1.2.0": "2026-10-27T22:54:54.971Z",
  "1.2.2": "2026-11-03T18:00:14.139Z",
  "1.2.3": "2026-11-11T22:49:09.236Z",
  "1.3.0": "2026-12-03T20:05:33.462Z",
```
(No stable 1.2.1; only `1.2.1-rc.*` nightlies.)

## 2. Tarball file lists (`npm pack @mediapipe/tasks-vision@<v>` in SCRATCH/pack, extracted to SCRATCH/x/<v>)

```
== 1.2.0
334128   wasm/vision_wasm_internal.js
14466654 wasm/vision_wasm_internal.wasm
334166   wasm/vision_wasm_module_internal.js
14466676 wasm/vision_wasm_module_internal.wasm
333931   wasm/vision_wasm_nosimd_internal.js
12915401 wasm/vision_wasm_nosimd_internal.wasm
== 1.2.2
334128   wasm/vision_wasm_internal.js
14603354 wasm/vision_wasm_internal.wasm
334166   wasm/vision_wasm_module_internal.js
14603372 wasm/vision_wasm_module_internal.wasm
== 1.2.3
336624   wasm/vision_wasm_internal.js
14665716 wasm/vision_wasm_internal.wasm
336662   wasm/vision_wasm_module_internal.js
14665738 wasm/vision_wasm_module_internal.wasm
== 1.3.0
336957   wasm/vision_wasm_internal.js
14936533 wasm/vision_wasm_internal.wasm
336995   wasm/vision_wasm_module_internal.js
14936553 wasm/vision_wasm_module_internal.wasm
```
(1.3.0 also adds `LICENSE` and `NOTICE`; not relevant here.)

Bracketing the nightly that removed them:

```
$ for v in 1.2.0 1.2.0-rc.20261028 1.2.0-rc.20261029 1.2.1-rc.20261030 1.2.2-rc.20261103 1.2.2; do npm view @mediapipe/tasks-vision@$v dist.fileCount dist.unpackedSize --json; done
1.2.0             {"dist.fileCount":14,"dist.unpackedSize":44247137}
1.2.0-rc.20261028 {"dist.fileCount":17,"dist.unpackedSize":46555446}
1.2.0-rc.20261029 {"dist.fileCount":15,"dist.unpackedSize":33141135}
1.2.1-rc.20261030 {"dist.fileCount":15,"dist.unpackedSize":33133501}
1.2.2-rc.20261103 {"dist.fileCount":15,"dist.unpackedSize":33138782}
1.2.2             {"dist.fileCount":12,"dist.unpackedSize":31269184}

$ tar -tzf mediapipe-tasks-vision-1.2.0-rc.20261028.tgz | grep wasm/   -> includes vision_wasm_nosimd_internal.{js,wasm}; bundle has 1 "_nosimd"
$ tar -tzf mediapipe-tasks-vision-1.2.0-rc.20261029.tgz | grep wasm/   -> no nosimd files;                              bundle has 0 "_nosimd"
```

## 3. FilesetResolver code (`vision_bundle.mjs`, minified; `grep -o '.\{600\}forVisionTasks.\{200\}'`)

1.2.0 — SIMD probe (instantiates a 31-byte module using a SIMD opcode) and `_nosimd` fallback:
```js
var ih,sh=new Uint8Array([0,97,115,109,1,0,0,0,1,5,1,96,0,1,123,3,2,1,0,10,10,1,8,0,65,0,253,15,253,98,11]);
async function oh(t){if(t)return!0;if(void 0===ih)try{await WebAssembly.instantiate(sh),ih=!0}catch{ih=!1}return ih}
async function ah(t,e,r){return{wasmLoaderPath:`${e}/${t}_${r=`wasm${r?"_module":""}${await oh(r)?"":"_nosimd"}_internal`}.js`,wasmBinaryPath:`${e}/${t}_${r}.wasm`}}
hh.forVisionTasks=function(t,e=!1){return ah("vision",t??Hs``,e)}
```
1.2.2 (identical shape in 1.2.3 and 1.3.0) — no probe, always the SIMD build:
```js
function sh(t,e,r){return r=`wasm${r?"_module":""}_internal`,Promise.resolve({wasmLoaderPath:`${e}/${t}_${r}.js`,wasmBinaryPath:`${e}/${t}_${r}.wasm`})}
oh.forVisionTasks=function(t,e=!1){return sh("vision",t??Ks``,e)}
```
`grep -o 'nosimd[a-z_]*' vision_bundle.mjs | sort | uniq -c`: 1.2.0 -> 1; 1.2.2, 1.2.3, 1.3.0 -> 0.

Runtime check (from the 2.1 measurement, headless Chrome 158, 1.3.0): `FilesetResolver.forVisionTasks('/node_modules/@mediapipe/tasks-vision/wasm')` returned `vision_wasm_internal.js` / `.wasm`. No browser without SIMD was available, so no claim about runtime failure is made.

## 4. GitHub release notes

```
$ gh release list --repo google-ai-edge/mediapipe --limit 8
MediaPipe 1.3.0   Latest v1.3.0 2026-12-03
MediaPipe v1.2.3         v1.2.3 2026-11-11
MediaPipe v1.2.2         v1.2.2 2026-11-03
MediaPipe v1.2.0         v1.2.0 2026-10-28
...
$ gh release view v1.2.2 --repo google-ai-edge/mediapipe --json body -q .body | grep -n -i simd
45:- Remove non-SIMD WebAssembly builds from the MediaPipe Tasks Web SDK.
```
(under the `#### Javascript` heading). v1.2.3 and v1.3.0 notes: no SIMD mention (not needed — the change is in 1.2.2).

## 5. Duplicates / prior reports

```
gh search issues --repo google-ai-edge/mediapipe "nosimd"                      -> 10 hits, none about the removal (license/notice threads #6431 #6424 #6355 #6306, #6391 WebGPU, older)
gh search issues --repo google-ai-edge/mediapipe "non-SIMD"                    -> #5498 (open, 2024, minimum requirements), older closed; none about 1.2.x
gh search issues --repo google-ai-edge/mediapipe "SIMD fallback"               -> 0
gh search issues --repo google-ai-edge/mediapipe "vision_wasm_nosimd_internal" -> #6391 only (unrelated)
gh search issues --repo google-ai-edge/mediapipe "SIMD Safari tasks-vision"    -> 0
gh search prs    --repo google-ai-edge/mediapipe "SIMD"                        -> 0
```

## 6. Policy

`CONTRIBUTING.md` (36 lines): PRs only for bug and doc fixes, CLA required; no AI-contribution policy. Issue templates: `00-task`, `14-feature-request`, `16-bug`, `19-other` and others (yaml forms). No AI policy found in `.github/` or by code search. Not needed: nothing to publish.

## 7. Side finding in our own repo (not upstream)

`~/meta-data/CHANGELOG.md:250` (1.5.1) and `~/meta-data/scripts/prepare-assets.mjs:106-107` say 1.2.3 dropped the pair and the probe. Accurate wording: dropped in 1.2.2 (announced in its release notes); FoundYou went 1.2.0 -> 1.2.3. The CHANGELOG entry is history; the code comment could say "since 1.2.2". Owner's call.
