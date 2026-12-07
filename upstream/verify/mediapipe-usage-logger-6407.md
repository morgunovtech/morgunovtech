# Verify: mediapipe-usage-logger-6407 (handoff 2.1)

Date: 2026-12-07 (runs at 02:50–02:56 UTC+5). Machine: macOS 27.2.1 arm64, Node v26.14.0, Playwright 1.65.2 driving installed Google Chrome 158.0.8127.108 (`channel: 'chrome'`, headless; UA `HeadlessChrome/158.0.0.0`).
SCRATCH = session scratch directory `.../scratchpad/mediapipe`; scripts in SCRATCH/run (`server.mjs`, `page.html`, `measure.mjs`, `snippet.js`, `summarize.py`), raw JSON in SCRATCH/run/out-*.json.

## 1. Issue state and prior comments

```
$ gh issue view 6407 --repo google-ai-edge/mediapipe
tasks-vision (web): allow turning off usage logging to odml.pa.googleapis.com | OPEN | jurisb-vistera | 2026-11-16 | labels: none | assignee: HarishPermal | updatedAt 2026-11-27
```
Body (1.2.2): logger per task, posts every 60 s and on close to `/v1/log` with an embedded API key via global `fetch`; no option; asks for `baseOptions.disableUsageLogging` or a global switch; CSP block leaves console errors.
Comment 1 (hjosugi, 2026-11-27): table of versions with the logger (rc.20260716 onward, all stable 1.0.0–1.2.3); points to #6306 (blocking the host); proposes `disableUsageLogging` in `TaskRunnerOptions` with a diff; says skipping the logger sent nothing over 75 s.
=> Already covered: the flag proposal (with diff), the version range up to 1.2.3, "blocking leaves failed requests in the console" (unquantified). Not covered: 1.3.0, per-task cadence numbers, what a block does to the logger, exact console output, a no-noise workaround, docs.

Maintainer statements in linked issues (relevant to the proposal):
- #6306 (closed completed, 2026-06-10, schmidt-sebastian): "We currently are not planning to have an opt-out mechanism ... You can block outgoing requests, or block the destination host ... and continue to use our SDK normally."
- #6291 (closed completed, 2026-07-06, schmidt-sebastian): "We are not adding an official API to disable this data collection ... You can build the SDK from source ... or you can block access to the host." Also: telemetry "should not be printing any logs even if we cannot send data to the server (so a fix for this is coming)".
- #6397 (closed completed, 2026-11-16, HarishPermal, assignee of #6407): "MediaPipe v1.2.3 has no telemetry opt-out API for iOS or Android ... block the telemetry endpoint".

## 2. Latest version

```
$ npm view @mediapipe/tasks-vision dist-tags --json
{ "latest": "1.3.0", "nightly": "1.3.1-rc.20261206" }
$ npm view @mediapipe/tasks-vision time --json | grep '"1.3.0"'
  "1.3.0": "2026-12-03T20:05:33.462Z",
$ gh release list --repo google-ai-edge/mediapipe --limit 3
MediaPipe 1.3.0  Latest  v1.3.0  2026-12-03
```
Release notes mentioning telemetry/logging (`gh release view <tag> --json body | grep -i 'telemetry\|logg'`):
v1.1.0 "Add stats logging to Web Tasks."; v1.2.0 "Support Web Worker platform detection and Flutter Web telemetry overrides.", "Fix MediaPipe Tasks telemetry fields ..."; v1.2.3 "Forward BaseOptions app telemetry in C++ tasks and Swift wrappers." None adds a web opt-out.

## 3. Search for an existing switch (1.3.0 package, `npm pack` -> SCRATCH/x/1.3.0/package)

```
vision.d.ts: grep -n -i 'logg|telemetry|usage|analytics|optout|opt-out|disable'
  2851:    enableLogging(options: TaskRunnerOptions): void;     (on abstract class TaskRunner)
  BaseOptions: modelAssetPath, modelAssetBuffer, delegate only. TaskRunnerOptions: baseOptions only.
vision_bundle.mjs keyword counts:
  telemetry 0, usageLogging 0, disableLogging 0, disableUsage 0, optOut 0, opt_out 0, enableLogging 0, logging 0,
  __HOST_ENVIRONMENT__ 1, _mediapipeLoggerGetEncodedApiKey 2, odml.pa 1, setInterval 1
wasm/vision_wasm_internal.js: odml 0, googleapis 0, telemetry 0;
  8701: _mediapipeLoggerGetEncodedApiKey = Module["_mediapipeLoggerGetEncodedApiKey"] = wasmExports["oe"];
wasm/vision_wasm_internal.wasm (strings): no odml.pa / telemetry strings.
Runtime (all runs below): typeof detector.enableLogging === 'undefined'  (declared in d.ts, renamed by the minifier)
```
Logger code in 1.3.0 `vision_bundle.mjs` (minified, relevant parts):
```js
// task creation: key from the WASM export, logger always constructed
Ra(){if("function"==typeof this.oa._mediapipeLoggerGetEncodedApiKey){let t=this.oa._mediapipeLoggerGetEncodedApiKey();return this.oa._decodeBase64(t)}}
... function(t,e){e=e.runningMode??"";var r=t.h.Ra();t.o=new Fh(t.D(),e,r)}(t,n) ...
// uploader
Sh=class{constructor(t){this.i=[],this.o=new mh,this.l=t??"",this.h=setInterval(()=>{this.flush()},6e4)}
close(){void 0!==this.h&&(clearInterval(this.h),this.h=void 0),this.flush()}
flush(t,e){if(this.error)e?.("net-send-failed");else if(0===this.i.length)t?.();else{...this.o.send({url:"https://odml.pa.googleapis.com/v1/log",ab:"POST",ka:1e4,body:r,fb:2,Za:{"Content-Type":"application/x-protobuf","x-goog-api-key":this.l},withCredentials:!1},()=>{t?.()},t=>{this.error=Error(`Logging failed with HTTP error: ${t}`),this.i=[],void 0!==this.h&&(clearInterval(this.h),this.h=void 0),e?.("net-send-failed",t)})}}}
// transport: global fetch, rejection caught
mh: try{let s=await fetch(t.url,{method:...,headers:{...},body,...,signal}); s.ok?e?.(await s.text()):r?.(s.status)}catch(t){if("AbortError"===t?.name)r?.(408);else r?.(0)}
```
=> flush every 60 s, sends only when events are queued, and on the first failed send (network error, non-2xx, 10 s timeout) sets `this.error` and clears the interval: no further sends from that task, including on `close()`. The only global it reads is `__HOST_ENVIRONMENT__` (platform enum for Flutter etc.), not a switch.
Same logic in 1.2.0, 1.2.2, 1.2.3 (string check on each bundle: `setInterval(()=>{this.flush()},6e4)`, `0===this.i.length`, `clearInterval(...),e?.("net-send-failed"` all present).

## 4. Measurement

Page (`page.html`, served by `server.mjs` on 127.0.0.1:8831): `FilesetResolver.forVisionTasks('/node_modules/@mediapipe/tasks-vision/wasm')` (resolved to `vision_wasm_internal.js/.wasm`), then
`FaceDetector` (storage.googleapis.com/mediapipe-models/face_detector/blaze_face_short_range/float16/1/...) and
`ObjectDetector` (.../object_detector/efficientdet_lite0/int8/1/..., scoreThreshold 0.1), both `runningMode: 'IMAGE'`, `delegate: 'CPU'`, on a 320x240 canvas drawing.
`once`: one `detect()` per task, idle 130 s, `close()` both, wait 5 s. `loop`: `detect()` on both every 250 ms for 130 s, then the same close.
`/csp.html` = same page with header `Content-Security-Policy: connect-src 'self' https://storage.googleapis.com`.
Init script wraps `fetch`/XHR/`sendBeacon` to time every attempt to the logger host; `securitypolicyviolation` listener; Playwright `page.route('https://odml.pa.googleapis.com/**')` answers 200 locally, so nothing was sent to Google.
Command: `node measure.mjs <once|loop|csp|guard|snippet> 130` (four first in parallel).

Results (t = seconds since navigation; loggers are created right after WASM load, ~1.5–2 s):

```
=== once (no CSP)        detections=1 faces=1 objects=1  enableLogging: undefined
  t=60.2  POST 39 B  HTTP 200      t=61.6  POST 39 B  HTTP 200        <- first 60 s tick, one per task
  (no request at the 120 s tick)
  t=134.2 POST 103 B HTTP 200      t=134.2 POST 103 B HTTP 200        <- close()
  reached network layer: 4, headers seen: content-type, x-goog-api-key (value not logged); XHR 0, sendBeacon 0; keepalive false

=== loop (no CSP)        detections=436 faces=1 objects=1
  t=60.3  POST 88 B   t=61.9  POST 89 B                               <- tick 1, one per task
  t=120.3 POST 101 B  t=121.9 POST 101 B                              <- tick 2, one per task
  t=154.6 POST 202 B  t=154.6 POST 153 B                              <- close()
  (ObjectDetector model load took 24 s in this run because four runs shared the network; its logger ticked from WASM load)

=== csp                  detections=436 faces=1 objects=1
  t=60.2 POST 88 B rejected: TypeError: Failed to fetch
  t=61.6 POST 88 B rejected: TypeError: Failed to fetch
  (nothing at the 120 s tick, nothing on close())
  reached network layer: 0
  securitypolicyviolation: [60.2, connect-src, https://odml.pa.googleapis.com/v1/log], [61.6, connect-src, https://odml.pa.googleapis.com/v1/log]
  console: 17 messages = the 13 of the no-CSP runs + 4 errors:
    error | Connecting to 'https://odml.pa.googleapis.com/v1/log' violates the following Content Security Policy directive: "connect-src 'self' https://storage.googleapis.com". The action has been blocked.
    error | Fetch API cannot load https://odml.pa.googleapis.com/v1/log. Refused to connect because it violates the document's Content Security Policy.
    (same pair again for the second task)
  no pageerror / unhandled rejection

=== guard (no CSP, init-script wrapper rejecting the host, no logging)   detections=436 faces=1 objects=1
  t=60.3 POST 88 B rejected by wrapper    t=61.6 POST 88 B rejected by wrapper
  (nothing at 120 s, nothing on close()); reached network layer: 0; securitypolicyviolation: none
  console: 13 messages, 0 about the logger
```
The 13 baseline console lines are the SDK's own (`gl_context.cc` GL version / "OpenGL error checking is disabled", "Graph successfully started running.") and are identical across runs.

Exact snippet from the draft (`snippet.js`, installed as the first init script; the counting wrapper is installed after it and passes through to it):
```js
const pageFetch = globalThis.fetch;
globalThis.fetch = (input, init) => {
  const url = input instanceof Request ? input.url : String(input);
  return url.startsWith('https://odml.pa.googleapis.com/')
    ? Promise.reject(new TypeError('blocked'))
    : pageFetch(input, init);
};
```
```
=== snippet (no CSP, loop)   detections=428 faces=1 objects=1
  t=60.1 POST 88 B rejected: TypeError: blocked
  t=61.3 POST 88 B rejected: TypeError: blocked
  (nothing at 120 s, nothing on close() at 132.4)
  reached network layer: 0; securitypolicyviolation: none; console: 13 messages, 0 about the logger
```

## 5. Duplicates (open + closed)

```
gh search issues --repo google-ai-edge/mediapipe "odml.pa.googleapis.com" -> #6407 only
gh search issues ... "usage logging"           -> #6407 only
gh search issues ... "telemetry opt-out"       -> #6397 (closed, iOS/Android)
gh search issues ... "telemetry web"           -> 0
gh search issues ... "logger tasks-vision"     -> 0
gh search issues ... "x-goog-api-key"          -> 0
gh search issues ... "Content Security Policy" -> #6259, #4028, #4501, #2799, #3458, #4198 (all closed; unsafe-eval / extensions, not the logger)
gh search prs    ... "usage logging" | "telemetry" | "disableUsageLogging" | "odml.pa" -> 0 each
Known related: #6291 (closed, Python clearcut), #6306 (closed, web telemetry question), #6397 (closed, mobile).
```
=> Comment in #6407; no new issue.

## 6. Docs

`https://developers.google.com/edge/mediapipe/solutions/privacy` ("MediaPipe Tasks Privacy Notice", last modified June 5, 2026): says Tasks APIs "send metrics about the performance and utilization of the APIs in your app to Google"; names no host, no cadence, says nothing about blocking. `curl ... | grep -c 'odml.pa'` on that page, `/solutions/tasks`, `/solutions/setup_web`, `/legal/tos`: 0 each. ToS lists the categories (engagement, inference counts/performance, app ID and media characteristics, host system).

## 7. Policy

`CONTRIBUTING.md`: PRs for bug/doc fixes only, features not accepted, CLA; no AI-contribution policy. No org `.github` repo (404). Issue forms exist but do not apply to a comment. Footer per R.6.

## 8. Our workaround (public file)

`morgunovtech/FoundYou` is public (`gh api repos/morgunovtech/FoundYou --jq .visibility` -> public). Pinned link:
https://github.com/morgunovtech/FoundYou/blob/27fb8c380ec2ab4ae178d256718d49d20b9d0c60/src/utils/networkGuard.ts
(last commit touching the file; wraps `fetch`, `XMLHttpRequest.open`, `navigator.sendBeacon` against an allow-list mirroring `connect-src`; production CSP `connect-src 'self'` in `public/_headers`).

## 9. Premises from the handoff that changed

- "3 requests a minute after one photo, one per detector" — measured: one request per task at the first 60 s tick after the task is created, then nothing while idle; one per task per minute only while the task keeps running `detect()`. Plus one per task on `close()`.
- "CSP blocks them and they spill errors into the console" — measured: one blocked attempt per task instance, two console errors each, then the logger stops itself. Not a recurring stream. The comment says exactly that.
- "API key baked into the WASM" — confirmed (`_mediapipeLoggerGetEncodedApiKey` WASM export, base64-decoded in JS); the endpoint URL is in the JS bundle, not the WASM.
- Proposal: the flag is already proposed in the thread (with a diff) and maintainers declined an opt-out in #6291/#6306; the comment supports it in one line and asks for a docs change that fits their stated position.
