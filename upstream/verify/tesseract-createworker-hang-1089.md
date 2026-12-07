# Verify: naptha/tesseract.js PR #1089 (createWorker hangs when language data returns 404)

Date: 2026-12-07. Machine: macOS 27.2.1, Apple M3 Max, Node 26.14.0, npm 11.21.3.
SCRATCH = <session scratchpad>/tesseract

## Upstream state (gh, 2026-12-07)

- PR #1089 "Terminate worker when createWorker initialization fails", by HassanM0hiuddin, OPEN, not draft,
  mergeable, created 2026-11-14, 0 comments, 0 reviews, one commit 58466a2, base master a1ca80d.
  Files: src/createWorker.js (+19 −5), tests/assets/workers/failing-core.js, tests/createWorker.test.mjs.
- Issue #1087 "Worker survives failed createWorker initialization", by nextor2k, OPEN, 0 comments.
- Related, same author: PR #1090 "Don't throw from the message listener when a job fails" (OPEN, refs #1075) —
  covers the no-`errorHandler` crash, so that is left out of our review.
- Issue #1075 (OPEN, 0 comments, an AI-style dump of three reports) describes the same hang in its first section.
- npm: `tesseract.js` latest = 7.0.0 (dist-tags.latest), so "7.0.0" is also "latest".
- Last commit on master: a1ca80d 2026-05-16 (maintainer). Many open PRs since (1052, 1073, 1081, 1089, 1090) have no review.

What the PR's own tests cover: a failing core (custom workerPath) and missing language data from a
**local directory** (`langPath: path.resolve('tests/assets/does-not-exist')`, `gzip: false`, `cacheMethod: 'none'`).
Our scenario adds the **HTTP** branch of `loadLanguage` (`fetch` → `!resp.ok` → throw,
src/worker-script/index.js:141-143), which is the common production case (CDN/self-hosted langPath).

## Builds

```
SCRATCH/v700       npm install --ignore-scripts tesseract.js@7.0.0   -> tesseract.js 7.0.0, tesseract.js-core 7.0.0
SCRATCH/repo       git clone https://github.com/naptha/tesseract.js.git ; git fetch origin pull/1089/head:pr-1089
SCRATCH/master-wt  worktree of master a1ca80d, npm install --omit=dev --ignore-scripts (core 7.0.0)
SCRATCH/pr1089     worktree of pr-1089 58466a2,  npm install --omit=dev --ignore-scripts (core 7.0.0)
```

## Node repro (self-contained; the draft quotes this script without the timing lines)

`SCRATCH/scripts/repro-self.cjs`:

```js
// node repro-self.cjs <path to tesseract.js> <empty cache dir>
const http = require('http');
const [pkg, cachePath] = process.argv.slice(2);
const { createWorker } = require(pkg);

// Answers 404 to everything; unref() so that it does not keep the process alive itself.
const server = http.createServer((req, res) => { res.writeHead(404); res.end(); });
server.listen(0, '127.0.0.1', () => {
  server.unref();
  const { port } = server.address();
  const t0 = Date.now();
  const t = () => `${((Date.now() - t0) / 1000).toFixed(1)}s`;
  const timer = setTimeout(() => console.log(`${t()} not settled within 30 s`), 30000);
  createWorker('eng', 1, {
    langPath: `http://127.0.0.1:${port}`,
    cachePath,
    errorHandler: (err) => console.log(`${t()} errorHandler: ${err}`),
  }).then(
    async (worker) => { clearTimeout(timer); console.log(`${t()} resolved`); await worker.terminate(); },
    (err) => { clearTimeout(timer); console.log(`${t()} rejected: ${err}`); },
  );
});
```

`SCRATCH/scripts/harness.cjs` spawns the command, prefixes its output, and after 60 s either reports
"process exited by itself, code N" or kills it and reports "process still running after 60 s".
`SCRATCH/cache` is an empty directory before and after every run (`ls -A | wc -l` → 0), so no cache hit.

```
$ node harness.cjs 7.0.0-npm 60 -- node repro-self.cjs SCRATCH/v700/node_modules/tesseract.js SCRATCH/cache
[7.0.0-npm] 0.0s errorHandler: Error: Network error while fetching http://127.0.0.1:52957/eng.traineddata.gz. Response code: 404
[7.0.0-npm] 30.0s not settled within 30 s
[7.0.0-npm] 60.0s process still running after 60 s, killed

$ node harness.cjs master-a1ca80d 60 -- node repro-self.cjs SCRATCH/master-wt SCRATCH/cache
[master-a1ca80d] 0.0s errorHandler: Error: Network error while fetching http://127.0.0.1:54542/eng.traineddata.gz. Response code: 404
[master-a1ca80d] 30.0s not settled within 30 s
[master-a1ca80d] 60.0s process still running after 60 s, killed

$ node harness.cjs pr1089-58466a2 60 -- node repro-self.cjs SCRATCH/pr1089 SCRATCH/cache
[pr1089-58466a2] 0.0s errorHandler: Error: Network error while fetching http://127.0.0.1:56122/eng.traineddata.gz. Response code: 404
[pr1089-58466a2] 0.0s rejected: Error: Network error while fetching http://127.0.0.1:56122/eng.traineddata.gz. Response code: 404
[pr1089-58466a2] 0.1s process exited by itself, code 0
```

The exact script in the draft body (`SCRATCH/scripts/repro-draft.cjs` = repro-self.cjs without the `t0`/`t()`
timing lines), re-run 2026-12-07 on the same three builds, same harness, `SCRATCH/cache` empty before and after:

```
[pr1089] errorHandler: Error: Network error while fetching http://127.0.0.1:57493/eng.traineddata.gz. Response code: 404
[pr1089] rejected: Error: Network error while fetching http://127.0.0.1:57493/eng.traineddata.gz. Response code: 404
[pr1089] 0.1s process exited by itself, code 0
[v700] errorHandler: Error: Network error while fetching http://127.0.0.1:57495/eng.traineddata.gz. Response code: 404
[v700] not settled within 30 s
[v700] 60.0s process still running after 60 s, killed
[master] errorHandler: Error: Network error while fetching http://127.0.0.1:57494/eng.traineddata.gz. Response code: 404
[master] not settled within 30 s
[master] 60.0s process still running after 60 s, killed
```

An earlier variant with a separate 404 server process on port 8841 (`scripts/server404.cjs` + `scripts/repro.cjs`)
gave the same three outcomes (7.0.0 and master: not settled at 30 s, alive at 60 s; PR: rejected at 0.0 s, exited 0).
The server log showed one `404 GET /eng.traineddata.gz` per run.

Side check, not in the draft (it is PR #1090's scope): without `errorHandler`, both 7.0.0 and the PR exit
at once with code 1 and an uncaught `Error: Error: Network error while fetching … Response code: 404`
thrown from the message listener (`node:internal/event_target:1138`).

## Browser repro (headless Chrome)

Builds: 7.0.0 = `node_modules/tesseract.js/dist/{tesseract,worker}.min.js` from npm; PR = `npx webpack --config
scripts/webpack.config.prod.js` in SCRATCH/pr1089 (webpack 5.98.0, "compiled successfully"). Core for both:
tesseract.js-core 7.0.0 served from `/core/`. `SCRATCH/browser/server.cjs` on 127.0.0.1:8842 serves `/lib/<build>/`,
`/core/`, `/page.html`, and answers 404 to everything else, including `/lang/*`.

The page (`SCRATCH/browser/page.html`) calls
`Tesseract.createWorker('eng', 1, { workerPath: '/lib/<build>/worker.min.js', corePath: '/core/', langPath: origin + '/lang', errorHandler })`.
`SCRATCH/browser/run.cjs` (playwright-core 1.65.1 from ~/meta-data/node_modules, Chrome at
/Applications/Google Chrome.app, fresh context per run) waits up to 30 s for settle, then 2 s, then counts
`page.workers()` (live dedicated workers).

```
[v700] 0.0s errorHandler: Error: Network error while fetching http://127.0.0.1:8842/lang/eng.traineddata.gz. Response code: 404
[v700] createWorker has not settled within 30 s
[v700] live dedicated workers on the page 2 s after that: 1
[v700] 158.0.8127.108
[pr1089] 0.0s errorHandler: Error: Network error while fetching http://127.0.0.1:8842/lang/eng.traineddata.gz. Response code: 404
[pr1089] 0.0s rejected: Error: Network error while fetching http://127.0.0.1:8842/lang/eng.traineddata.gz. Response code: 404
[pr1089] live dedicated workers on the page 2 s after that: 0
[pr1089] 158.0.8127.108
```

## Our own context (not quoted in the draft)

`~/meta-data/src/hooks/useOCR.ts:129` (each failed attempt leaks a half-spawned Worker) and `:194-210`
(races `createWorker` against `errorHandler`) — consistent with the 7.0.0 behaviour above.

## Not checked

- The PR's own mocha tests were not run: the `test:node` command without nyc
  (`npx mocha --exit --bail --require ./scripts/test-helper.mjs ./tests/*.test.mjs` in SCRATCH/pr1089, full dev
  deps, mocha 10.8.2) fails to start on Node 26.14.0 before any test: `node_modules/yargs/yargs:3` throws
  `ReferenceError: require is not defined in ES module scope`. Not pursued (would need an older Node); the author reports 71 passing; CI on the PR was not
  inspected. The draft does not mention the tests' result.
- Firefox/Safari not run.
