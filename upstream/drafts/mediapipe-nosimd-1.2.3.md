target: google-ai-edge/mediapipe
kind: skip
title: (none)
template/policy notes: CONTRIBUTING.md accepts bug/doc PRs, CLA required, no AI-contribution policy found. Issue forms in .github/ISSUE_TEMPLATE (00-task, 14-feature-request, 16-bug, 19-other, ...). Not used: nothing to file.
duplicates checked: gh search issues "nosimd", "non-SIMD", "SIMD fallback", "vision_wasm_nosimd_internal", "SIMD Safari tasks-vision"; gh search prs "SIMD" (open+closed). No report about the removal; hits are license/notice threads (#6431, #6424, #6355, #6306), #6391 (WebGPU), #5498 (2024 requirements). Details in verify/mediapipe-nosimd-1.2.3.md.
verdict: skip — the handoff's premise does not hold. The no-SIMD runtime (`vision_wasm_nosimd_internal.{js,wasm}`) and the SIMD probe in `FilesetResolver` were removed in 1.2.2 (first nightly without them: 1.2.0-rc.20261029), not in 1.2.3, and the v1.2.2 release notes state it under "Javascript": "Remove non-SIMD WebAssembly builds from the MediaPipe Tasks Web SDK." The task said to file only if the release notes are silent. A semver complaint (removal in a patch release) would be opinion without new data.
---
(nothing to post)
