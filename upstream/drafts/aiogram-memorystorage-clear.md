target: aiogram/aiogram
kind: skip
title: (none)
clone: SCRATCH/aiogram (dev-3.x 1b43ab15, used for the reproduction only)   branch: none, no commits
template/policy notes: CONTRIBUTING and PR template have no AI rule; the repo ships AGENTS.md / CLAUDE.md and the maintainer's own #2115 is Claude Code-generated. Towncrier fragments `CHANGES/<n>.<type>.rst`. Not needed — nothing is posted.
duplicates checked: `gh search issues --repo aiogram/aiogram --include-prs` for "MemoryStorage" (hits: #2113, #2115, #2071, #2079, #2090, #2093, #2016 — none about pruning on 3.x), "MemoryStorage empty record", "MemoryStorage clear", "MemoryStorage memory leak" (none), "storage record" (#2090, #2093, #2016). Details in verify/aiogram-memorystorage-clear.md.
verdict: skip — the empty record after `clear()` on 3.x is a deliberate scope decision, and 4.0 already removes it.
  - 3x-05 plan (dev-4.x, v4/plans/3x-quick-wins/3x-05-memory-storage-get.md:34-36), "Out:": "Pruning records after `clear()` / `set_state(None)` with empty data. That changes when records disappear; leave it to F-01 (4.0), or propose it here as a decision item if it turns out to be trivial."
  - F-01 plan (Status `done`, :37): "`set_state(None)` + empty data removes the record (no empty records retained)." Implemented in #2079 (merged 2026-11-22, dev-4.x): `MemoryStorage._put` pops the key when state is None and data is empty (aiogram/fsm/storage/memory.py:89-94 on dev-4.x).
  - #2016 lists 3x-05 and F-01 as done.
  Reproduced now: dev-3.x 1b43ab15 still keeps `MemoryStorageRecord(data={}, state=None)` after `FSMContext.clear()`; reads no longer create records.
  Open door, not taken: the plan allows proposing 3.x pruning "as a decision item". It changes when records disappear on a line the maintainer is freezing for 4.0; our `_drop_if_empty` covers us until 4.0.
---
(nothing to post)
