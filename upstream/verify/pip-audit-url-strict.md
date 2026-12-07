# 4.3 — pip-audit: `--strict` and a hashed direct-URL dependency (2026-12-07)

Checked 2026-12-07 (local; 2026-12-06 ~21:50 UTC). pip-audit 2.10.1 (latest on PyPI, uploaded 2026-06-10) via `uvx --python 3.13 pip-audit@2.10.1`; pip-audit main at `864264b` (2026-11-19) via `uvx --from <clone>`. Python 3.13.18. uv 0.13.13. Our CI runs pip-audit on Python 3.12–3.14 (`Tofs_DevOps_bot/.github/workflows/ci.yml:25`).

## Result in one paragraph

The premise holds for our lock: `botkit @ <GitHub release wheel> --hash=…` makes `pip-audit -r … --strict` exit 1. But the cause is "not on PyPI", not "direct URL": in the default mode (pip installs the file into a temp venv) a direct-URL wheel of a package that is on PyPI (`six` from files.pythonhosted.org) is audited normally. Only with `--disable-pip` is every URL requirement skipped ("URL requirements cannot be pinned to a specific package version"), on PyPI or not. `--help` has no flag to exempt a named dependency (only `--skip-editable` and `--ignore-vuln`). An open issue covers the feature: pypa/pip-audit#209 "explicitly ignore (e.g. internal) libraries?". So the draft is a comment there, not a new issue, and not `--skip-url-requirements` (wrong shape: a URL is not what fails).

## Requirement files (all two lines, both hashed)

```
idna==3.21 --hash=sha256:387ab0bbea1ee7a196ea5b24eb007bad0242cc3127fe96713939942bc9e720d7
```
plus one of:
- `req-pypi-url.txt`: `six @ https://files.pythonhosted.org/packages/b7/ce/149a00dd41f10bc29e5921b496af8b574d8413afcd5e30dfa0ed46c2cc5e/six-1.17.0-py2.py3-none-any.whl --hash=sha256:4721f391ed90541fddacab5acf947aa0d3dc7d27b2e1e8eda2be8970586c3274` (on PyPI)
- `req-github-url.txt`: our `botkit @ https://github.com/morgunovtech/botkit/releases/download/v0.1.0/botkit-0.1.0-py3-none-any.whl --hash=sha256:6020e37e…` (line copied from `Tofs_DevOps_bot/requirements.txt:213-214`; not on PyPI)
- `req-file-url.txt`: `notonpypi-demo @ file://SCRATCH/pipaudit/dist/notonpypi_demo-0.1.0-py3-none-any.whl --hash=sha256:7615288021…` (built locally with `uv build --wheel`, no deps; name 404 on PyPI)
- `req.txt` (the one in the draft): `en-core-web-sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl --hash=sha256:1932429db727d4bff3deed6b34cfc05df17794f4a52eeb26cf8928f7c1a0fb85` (neutral public wheel; `https://pypi.org/pypi/en-core-web-sm/json` → 404; METADATA has no Requires-Dist; sha256 computed from the downloaded file)

idna 3.10 was the first pick but has PYSEC-2026-215 (fixed in 3.15), so the files use idna 3.21 (latest) to keep the output about the skip only. (With 3.10 the vulnerability is printed twice; main's CHANGELOG already lists "Deduplicate vulnerability results that share the same PYSEC identifier" (#1068) as unreleased.)

## Runs, pip-audit 2.10.1 (trimmed to the decisive lines)

```
### pip-audit -r req-pypi-url.txt                         → No known vulnerabilities found; exit=0
### pip-audit -r req-pypi-url.txt --strict                → No known vulnerabilities found; exit=0
### pip-audit -r req-pypi-url.txt --disable-pip           → six  URL requirements cannot be pinned to a specific package version; exit=0
### pip-audit -r req-pypi-url.txt --disable-pip --strict
ERROR:pip_audit._cli:six: URL requirements cannot be pinned to a specific package version
exit=1

### pip-audit -r req-github-url.txt
botkit Dependency not found on PyPI and could not be audited: botkit (0.1.0)
exit=0
### pip-audit -r req-github-url.txt --strict
ERROR:pip_audit._cli:botkit: Dependency not found on PyPI and could not be audited: botkit (0.1.0)
exit=1
### pip-audit -r req-github-url.txt --disable-pip --strict
ERROR:pip_audit._cli:botkit: URL requirements cannot be pinned to a specific package version
exit=1

### pip-audit -r req-file-url.txt --strict
ERROR:pip_audit._cli:notonpypi-demo: Dependency not found on PyPI and could not be audited: notonpypi-demo (0.1.0)
exit=1
### pip-audit -r req-file-url.txt --disable-pip --strict
ERROR:pip_audit._cli:notonpypi-demo: URL requirements cannot be pinned to a specific package version
exit=1
```

`req.txt` (spaCy model), full output:

```
$ pip-audit -r req.txt
No known vulnerabilities found
Name           Skip Reason
-------------- -----------------------------------------------------------------------------
en-core-web-sm Dependency not found on PyPI and could not be audited: en-core-web-sm (3.8.0)
exit=0
$ pip-audit -r req.txt --strict
ERROR:pip_audit._cli:en_core_web_sm: Dependency not found on PyPI and could not be audited: en-core-web-sm (3.8.0)
exit=1
$ pip-audit -r req.txt --disable-pip --strict
ERROR:pip_audit._cli:en-core-web-sm: URL requirements cannot be pinned to a specific package version
exit=1
```

Same three results on main `864264b` (`uvx --from SCRATCH/pipaudit-src/pip-audit pip-audit`, reports version 2.10.1).

Note the two spellings of one skip: `en_core_web_sm` in the `--strict` error (installed distribution name), `en-core-web-sm` in the table and in the skip reason.

JSON route (what the maintainer suggested in #664):

```
$ pip-audit -r req-file-url.txt -f json
{"dependencies": [{"name": "notonpypi-demo", "skip_reason": "Dependency not found on PyPI and could not be audited: notonpypi-demo (0.1.0)"},
                  {"name": "idna", "version": "3.21", "vulns": []}], "fixes": []}
exit=0
```

## `--help` (2.10.1)

```
  -S, --strict          fail the entire audit if dependency collection fails
                        on any dependency (default: False)
  --skip-editable       don't audit packages that are marked as editable
  --no-deps             don't perform any dependency resolution; requires all
                        requirements are pinned to an exact version
  --ignore-vuln ID      ignore a specific vulnerability by its vulnerability ID; this option can be used multiple times
  --disable-pip         don't use `pip` for dependency resolution; this can
                        only be used with hashed requirements files or if the
                        `--no-deps` flag has been provided
```

No option to exempt a dependency by name. Unreleased CHANGELOG on main: only #1024 (`--skip-editable` + hashes) and #1068 (dedupe) — nothing for this.

## Code (main `864264b`)

- `pip_audit/_cli.py:555-558`: `if spec.is_skipped(): … if args.strict: _fatal(f"{spec.name}: {spec.skip_reason}")` — every skip is fatal under `--strict`, no exception list.
- `pip_audit/_service/pypi.py:79-85`: 404 from `https://pypi.org/pypi/<name>/<version>/json` → `SkippedDependency("Dependency not found on PyPI and could not be audited: …")`.
- `pip_audit/_dependency_source/requirement.py:349-353` (`--disable-pip` path): `if req.is_url: yield SkippedDependency(… "URL requirements cannot be pinned to a specific package version")`.
- `requirement.py:161-186`: without `--disable-pip` the file is installed into a temp venv with pip and the installed (name, version) pairs are audited.

## Issues read

- #478 (open, 2023-01-12) "Add a config/command line option to treat some downstream errors as warning instead of complete error exit": about tracebacks from invalid (non-PEP 440) requirement specifiers of dependencies (celery / `pytz (>dev)`); #507 improved the error message. Not about skipped dependencies or `--strict`. Does not cover this.
- #209 (open, enhancement, 2022-01-06) "explicitly ignore (e.g. internal) libraries?": asks for a list of packages to ignore (motivation: clutter of "Dependency not found on PyPI" lines). Maintainer (woodruffw, https://github.com/pypa/pip-audit/issues/209#issuecomment-1007001384): useful; "Another thought is a CLI option that can be passed to ignore a list of dependencies"; concern: "ignoring dependencies will probably cause broken/impossible dependency resolution states" with `-r`. Last comment 2022-01-08. Covers the feature; does not mention `--strict` or hashed files.
- #664 (closed 2023-09-14) "Despite --skip-editable, --strict still fails due to editable packages": same "expected vs unexpected skips" need. Maintainer: "`--strict`'s behavior is defined to mean 'fail on *any* skip'"; "Your use case is one we'd ideally handle … ideally without adding more CLI flags"; suggested `--format=json` + own post-processing.
- #874 (closed 2025-01-21) "Bug: Can't disable dependency that's not on PYPI" (git+https install, `--strict`): maintainer: `--strict` is "only used to turn a skipped dependency into a fatal error"; drop `--strict`. Closed as a misunderstanding.
- #354 (closed 2022) URL requirements with `--no-deps`: by design pip-audit needs name and version given, does not download the archive.
- #599 (open) extra-index packages not on PyPI; #157 (closed) non-PyPI deps now skipped instead of crashing.

## Duplicate searches

```
$ gh search issues --repo pypa/pip-audit --include-prs "<q>"
"not found on PyPI"   → #599 open, #209 open, #156 open, #874 closed, #664 closed, #601, #354, #310, #157 … closed
"strict skipped"      → #664 closed
"URL requirements cannot be pinned" → none
"private package"     → #599 open, #563 closed, #742/#706/#684 closed (index auth)
"skip package"        → #563, #163, #240, #253 closed
"ignore dependency"   → #209 open, #874 closed
"ignore-package"      → #209 open (others unrelated)
"skip dependency"     → #211 closed PR (skip empty PyPI listing), #1065, #328, #874, #354 …
"internal libraries"  → #209 open, #157 closed
"exclude package", "exclude dependency", "strict URL requirement" → none
#209 cross-references: #210, #211, #237, #243, #245, #676 — none adds a named ignore.
```

## Policy

pip-audit `CONTRIBUTING.md`, `.github/ISSUE_TEMPLATE/{bug-report,feature-request}.yml`, README: no AI-contribution rule (grep for AI/LLM/generated/Copilot/Claude: nothing). pypa/.github holds only CODE_OF_CONDUCT.md and LICENSE (PSF Code of Conduct). The feature-request form is for new issues; a comment needs none.
