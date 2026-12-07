# 3.0 — release checks (2026-12-07)

Checked 2026-12-07 (local; 2026-12-06 ~21:45 UTC). Tools: gh 2.106.1, uv 0.13.13. Our repos only read (`git -C <repo> show origin/main:<path>`), nothing changed.

## Summary

| Row | Fix (merge commit) | Latest release now | Fix in it? | Conclusion |
|---|---|---|---|---|
| WeasyPrint: one family split by `unicode-range` | Kozea/WeasyPrint#3009 `45f1a79`, merged 2026-11-12, milestone 71.0 | v70.0 (2026-09-08), PyPI 70.0 | no | not released — check after 71.0. Workaround (`_cyr_family()`, private repo) stays. |
| aiogram: `MemoryStorage` reads create records | aiogram/aiogram#2115 `fd85338`, merged 2026-11-28 into dev-3.x | v3.34.0 (2026-11-22), PyPI 3.34.0 | no | not released — check after the next 3.x release. |
| fetch-metadata: digest-only Docker update | dependabot/fetch-metadata#727 `6a36b8f`, merged 2026-11-14 | v3.1.0 (2026-04-20); moving tag `v3` = v3.1.0 | no | not released — check after v3.2.0 (release PR #706 open since 2026-04-20). |

## Commands and output

### Latest releases

```
$ gh release list --repo Kozea/WeasyPrint --limit 2
v70.0	Latest	v70.0	2026-09-08T12:31:06Z
v69.0		v69.0	2026-06-02T14:42:23Z
$ gh release list --repo aiogram/aiogram --limit 2
Bot API 10.5	Latest	v3.34.0	2026-11-22T21:54:41Z
Security fixes and Testing World		v3.33.0	2026-11-19T22:13:21Z
$ gh release list --repo dependabot/fetch-metadata --limit 2
v3.1.0	Latest	v3.1.0	2026-04-20T03:12:35Z
v3.0.0		v3.0.0	2026-03-26T19:08:57Z

$ curl -s https://pypi.org/pypi/<pkg>/json   # info.version
weasyprint latest 70.0 2026-09-08T12:25:39Z
aiogram    latest 3.34.0 2026-11-22T21:55:24Z

$ gh api repos/dependabot/fetch-metadata/tags --jq '.[0:3][] | .name+" "+.commit.sha[0:10]'
v3.1.0 25dd0e34f4
v3.0.0 ffa630c65f
v3 25dd0e34f4
```

### Merge commits

```
$ gh pr view 3009 --repo Kozea/WeasyPrint --json state,mergedAt,mergeCommit,baseRefName,milestone
MERGED 2026-11-12T22:18:39Z 45f1a7973f09b597dd6fd03358f4a5b7ee857ead base=main milestone=71.0 (closes #3005)
$ gh pr view 2115 --repo aiogram/aiogram ...
MERGED 2026-11-28T20:23:32Z fd85338df504a0c8b3228ce5e9ce56b7100a54ad base=dev-3.x
$ gh pr view 727 --repo dependabot/fetch-metadata ...
MERGED 2026-11-14T00:21:21Z 6a36b8f119f8ab27e194f1323ad1551481080d59 base=main (fixes #726)
```

### Containment (compare API: base = release tag, head = merge commit)

`ahead` with `behind_by: 0` means the merge commit is after the tag; `diverged` means it is on another line. In both cases the tag does not contain it.

```
$ gh api repos/Kozea/WeasyPrint/compare/v70.0...45f1a7973f09 --jq '{status,ahead_by,behind_by}'
{"ahead_by":86,"behind_by":0,"status":"ahead"}
$ gh api repos/aiogram/aiogram/compare/v3.34.0...fd85338df504 --jq '{status,ahead_by,behind_by}'
{"ahead_by":14,"behind_by":27,"status":"diverged"}
$ gh api repos/dependabot/fetch-metadata/compare/v3.1.0...6a36b8f119f8 --jq '{status,ahead_by,behind_by}'
{"ahead_by":77,"behind_by":0,"status":"ahead"}
```

aiogram, local clone of dev-3.x (HEAD `1b43ab15`):

```
$ git tag --contains fd85338df504a0c8b3228ce5e9ce56b7100a54ad
(empty)
$ git branch -r --contains fd85338df504   # dev-3.x and feature branches only
$ ls CHANGES/ | grep 2115
2115.bugfix.rst          # fragment still pending, i.e. not yet in a released CHANGES.rst
```

(The repo also has tags `v4.1` and `v4-baseline/3.x-optimised`; `v4.1` is an old tag, the merge commit is 2019 commits after it.)

### Release notes

```
$ gh api repos/Kozea/WeasyPrint/contents/docs/changelog.rst | base64 -d | grep -n 3009
(no match; the top entry is "Version 70.0, Released on 2026-09-08", no unreleased section)
$ gh release view v70.0 --repo Kozea/WeasyPrint --json body | grep -c 3009
0
$ gh release view v3.1.0 --repo dependabot/fetch-metadata --json body
(lists #687 … #705 and #692; no #727)
```

### Behaviour, aiogram (Python 3.13.18, script `SCRATCH/scripts/aio_clear.py`)

1 000 reads of distinct keys, then `set_state` + `update_data` + `FSMContext.clear()` on one key:

```
released 3.34.0 (PyPI):
  records after 1000 reads: 1000
  records after clear(): 1000      (every record MemoryStorageRecord(data={}, state=None))
dev-3.x 1b43ab15 (reports 3.34.0, includes #2115):
  records after 1000 reads: 0
  records after set_state+update_data: 1
  records after clear(): 1        {StorageKey(...): MemoryStorageRecord(data={}, state=None)}
```

So #2115 fixes reads; `clear()` still leaves an empty record on 3.x (item 3.1).

## Per-row conclusion and what the workaround removal would be

**WeasyPrint** — not released. Check after 71.0 (the PR's milestone). Then the workaround in the private repo can go; nothing else in our public repos depends on it.

**aiogram** — not released. Check after the next 3.x release (look for "Reads of an unseen key in `MemoryStorage` … no longer create an empty record" in CHANGES.rst). Removal then, in `Tofs_DevOps_bot/handlers/common.py:440-468` (`LeanMemoryStorage`):
- drop the three read overrides (`get_state`, `get_data`, `get_value`, lines 445-455) — upstream does the same with `self.storage.get(key)`;
- keep `set_state` / `set_data` + `_drop_if_empty` (lines 457-468): 3.x does not drop the empty record after `clear()` (reproduced above), and aiogram does not plan to on 3.x — see `verify/aiogram-memorystorage-clear.md`: the 3x-05 plan puts pruning out of scope and the 4.0 plan F-01 (done on dev-4.x) does it;
- the test `tests/test_navigation.py:307-319` keeps passing as is (no record after reads, a record after writes, none after `set_state(None)` + `set_data({})` — the last part needs `_drop_if_empty`); bump the aiogram pin with a CHANGELOG entry per the repo's rules.

**fetch-metadata** — not released (release PR #706 "v3.2.0" open since 2026-04-20, last updated 2026-07-24). Check after v3.2.0. Our step in `.github/workflows/dependabot-automerge.yml` of both bots (`id: digest`) reads the PR's own diff through the compare API and does not use fetch-metadata's versions or update type, so the fix neither breaks nor replaces it. After #727 a digest-only bump reports the unchanged tag as both `previous-version` and `new-version` and an empty `update-type` (`calculateUpdateType` returns `''` when they are equal — PR diff, `src/dependabot/update_metadata.ts`). A condition `previous-version == new-version` would be weaker than our check (exactly one file, `Dockerfile`; exactly one changed line; both lines `FROM …@sha256:<64 hex>`; tag unchanged). Decision: keep the step. Only its comment ("a digest bump has no versions for fetch-metadata to compare") becomes inaccurate after v3.2.0 — reword it then, together with the Dependabot bump of the pinned SHA.
