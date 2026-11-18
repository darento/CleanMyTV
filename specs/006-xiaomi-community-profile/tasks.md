---

description: "Tasks for 006-xiaomi-community-profile"
---

# Tasks: Xiaomi Profile From Community Lists

**Input**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md)

**Tests**: Required (Constitution V, FR-010).

## Phase 1: Setup

- [X] T001 Add `make_mosr4()` to tests/conftest.py: a `FakeAdb` with the MOSR4 model/serial and the package set from the real scan (known bloat + unknown Xiaomi packages from research.md R2/R3)

## Phase 2: Foundational

- [X] T002 In cleanmytv/profiles/base.py, change the default of data-model.md `Bloat.method` to `"disable"`, add data-model.md `Bloat.source` (default `""`) and update the field comments

**Checkpoint**: existing 20 tests still pass

## Phase 3: US2 - Disable, not uninstall (P1)

- [X] T003 [P] [US2] Test in tests/test_profiles.py: every entry in the generic, Xiaomi and merged profiles uses method `disable` (no stated `uninstall` exceptions exist)
- [X] T004 [P] [US2] Test in tests/test_profiles.py: safe `clean --apply` on `make_mosr4()` issues only `pm disable-user --user 0` commands and `restore` re-enables them
- [X] T005 [P] [US2] Test in tests/test_profiles.py: an old backup with `"method": "uninstall"` entries restores all packages

## Phase 4: US1 - Safe level removes Xiaomi telemetry and junk (P1)

- [X] T006 [P] [US1] Test in tests/test_profiles.py: safe plan on `make_mosr4()` contains the 7 FR-003 packages and not `com.google.android.videos`
- [X] T007 [US1] Add the 7 safe entries (research.md R2) to cleanmytv/profiles/xiaomi.py with Spanish descriptions, `verified=True`, sources
- [X] T008 [US1] Move `com.google.android.videos` to moderate in cleanmytv/profiles/generic.py with a description saying it powers the Google TV home screen (research.md R4)

## Phase 5: US3 - Protected packages (P1)

- [X] T009 [P] [US3] Test in tests/test_profiles.py: `plan(..., include=[pkg])` raises `PlanError` for every FR-005 package; scan of `make_mosr4()` lists none of them as unknown
- [X] T010 [P] [US3] Test in tests/test_profiles.py: no bloat package is protected in generic, Xiaomi or merged profiles (FR-009)
- [X] T011 [US3] Add the Xiaomi protected names (data-model.md `Profile.protected`) to cleanmytv/profiles/xiaomi.py
- [X] T012 [US3] Add the generic protected names (data-model.md `Profile.protected`) to cleanmytv/profiles/generic.py

## Phase 6: US4 - Moderate and advanced (P2)

- [X] T013 [P] [US4] Test in tests/test_profiles.py: moderate plan adds the 4 FR-004 moderate packages; advanced plan adds the 3 update packages and each description mentions security updates
- [X] T014 [US4] Add the 4 moderate and 3 advanced entries (research.md R2) to cleanmytv/profiles/xiaomi.py

## Phase 7: US5 - Verified and sources (P3)

- [X] T015 [P] [US5] Test in tests/test_profiles.py: every Xiaomi entry has a non-empty data-model.md `Bloat.source`; entries in the MOSR4 package set are verified, the rest are not
- [X] T016 [US5] Set `verified`/`source` on the existing Xiaomi entries (research.md R2) in cleanmytv/profiles/xiaomi.py and cite the sources in its docstring

## Phase 8: Polish

- [X] T017 [P] Update README.md removal wording to `pm disable-user --user 0`
- [X] T018 [P] Mark spec 006 Implemented; update spec 004/002 only if wording conflicts
- [X] T019 Run `python -m pytest`; dry-run `clean` on the real MOSR4 (quickstart step 1)
- [X] T020 Apply on the real MOSR4 and get the user's manual check (quickstart steps 2–3)

## Dependencies

Phase 1 → Phase 2 → US2 → US1 → US3 → US4 → US5 → Polish. All profile edits touch
cleanmytv/profiles/xiaomi.py, so implementation tasks run in order; tests [P] are written first.
