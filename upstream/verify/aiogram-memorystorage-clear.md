# 3.1 — aiogram `MemoryStorage`: empty record after `clear()` (2026-12-07)

Checked 2026-12-07 (local; 2026-12-06 ~21:45 UTC). aiogram dev-3.x at `1b43ab15`, dev-4.x at `8d8edd9f`. Python 3.13.18 via `uv venv --python 3.13` (aiogram CI matrix: 3.11–3.15, pypy3.11). gh 2.106.1, uv 0.13.13.

Verdict: **skip**. Keeping the empty record on 3.x is a deliberate scope decision, and 4.0 already drops it.

## 1. Reproduction on dev-3.x (premise holds)

```
$ git clone --branch dev-3.x https://github.com/aiogram/aiogram.git   # SCRATCH/aiogram, HEAD 1b43ab15
$ uv venv --python 3.13 .venv313 && VIRTUAL_ENV=.venv313 uv pip install -e .
$ .venv313/bin/python -I ../scripts/aio_clear.py
aiogram 3.34.0 python 3.13.18
records after 1000 reads: 0
records after set_state+update_data: 1
records after clear(): 1 {StorageKey(bot_id=1, chat_id=5, user_id=5, thread_id=None, business_connection_id=None, destiny='default', is_guest=False): MemoryStorageRecord(data={}, state=None)}
```

Same script on PyPI aiogram 3.34.0: `records after 1000 reads: 1000` (reads still create records in the release; #2115 is unreleased — see `release-checks.md`).

Script (`SCRATCH/scripts/aio_clear.py`): 1 000 `get_state`/`get_data`/`get_value` on distinct keys, then `FSMContext.set_state("Form:step")`, `update_data(a=1)`, `clear()` on one key, printing `len(storage.storage)` after each step.

## 2. Discussion in #2113 and #2115

- #2113 (closed 2026-11-28, by the maintainer): "The read paths should use `.get(key)` and leave the dict untouched; writes keep creating records." Plan: `v4/plans/3x-quick-wins/3x-05-memory-storage-get.md` on dev-4.x. No comments.
- #2115 (merged 2026-11-28): "Writes still create records; data is still copied on read." Comments are bots only (changelog check, codecov); no review discussion.

## 3. The 3.x plan puts pruning out of scope

`git show origin/dev-4.x:v4/plans/3x-quick-wins/3x-05-memory-storage-get.md`, lines 34-36
(https://github.com/aiogram/aiogram/blob/dev-4.x/v4/plans/3x-quick-wins/3x-05-memory-storage-get.md):

```
**Out:**
- Pruning records after `clear()` / `set_state(None)` with empty data. That changes when records disappear; leave it
  to F-01 (4.0), or propose it here as a decision item if it turns out to be trivial.
```

## 4. 4.0 does it, and it is done

`v4/plans/F-fsm/F-01-thread-safe-memory-storage.md` (Status `done`), line 37: "`set_state(None)` + empty data removes the record (no empty records retained)."; line 54: "The 3.x `.get()` fix ships separately as 3x-05 on `dev-3.x`; this plan supersedes it on `dev-4.x`."

#2016 (open, "aiogram 4.0: overview and plan tracking") checklist:

```
- [x] 3x-05 `MemoryStorage` reads stop creating records — #2113, #2115
- [x] F-01 Thread-safe `MemoryStorage` (one dict + one lock) — #2071, #2079
- [x] F-05 Storage record and batch API (`get_records` / `apply_writes`) with fallbacks — #2090, #2093
```

#2079 merged 2026-11-22 into dev-4.x. Code on dev-4.x, `aiogram/fsm/storage/memory.py` (last change `a6f4f274`, 2026-12-06), lines 89-94:

```python
    def _put(self, key: StorageKey, record: MemoryStorageRecord) -> None:
        """Store the record, or drop it when it holds nothing. Call with the lock held."""
        if record.state is None and not record.data:
            self.storage.pop(key, None)
        else:
            self.storage[key] = record
```

Docstring, line 49-50: "Reads never create records, and a record whose state is :code:`None` and whose data is empty is removed."

F-05 (record and batch API) is about `get_records` / `apply_writes`; it does not change the 3.x behaviour either.

## 5. Duplicates

```
$ gh search issues --repo aiogram/aiogram "MemoryStorage" --include-prs --limit 30
#2115 [merged] MemoryStorage: reads no longer create records
#2079 [merged] F-01: Thread-safe MemoryStorage
#2071 [closed] F-01: Thread-safe MemoryStorage
#2113 [closed] 3x-05: MemoryStorage reads stop creating records
#2090 [closed] / #2093 [merged] F-05: Storage record and batch API
#2016 [open]  aiogram 4.0: overview and plan tracking
... (older, unrelated)
$ gh search issues --repo aiogram/aiogram "MemoryStorage empty record" --include-prs    → none
$ gh search issues --repo aiogram/aiogram "MemoryStorage clear" --include-prs           → none
$ gh search issues --repo aiogram/aiogram "MemoryStorage memory leak" --include-prs     → none
$ gh search issues --repo aiogram/aiogram "storage record" --include-prs               → #2090, #2093, #2016
```

No open issue or PR asks for pruning on 3.x.

## 6. Policy

`CONTRIBUTING.md`, `.github/PULL_REQUEST_TEMPLATE.md`: no AI-contribution rule; the repo ships `AGENTS.md` and `CLAUDE.md`, and #2115 itself ends with "Generated with Claude Code". Towncrier fragments in `CHANGES/<n>.<type>.rst`. Not used — no PR.

## 7. Consequence for us

`_drop_if_empty` in `Tofs_DevOps_bot/handlers/common.py:457-468` stays for the whole 3.x line; the read overrides (lines 445-455) can go once #2115 is released (`release-checks.md`).
