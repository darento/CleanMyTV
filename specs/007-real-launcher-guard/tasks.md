---

description: "Tasks for 007-real-launcher-guard"
---

# Tasks: Only Real Launchers Count as a Replacement

**Input**: [plan.md](plan.md), [spec.md](spec.md) · **Tests**: required (Constitution V)

## Phase 1: Setup

- [X] T001 Add `FakeAdb.install(apk)` to tests/conftest.py: installs the packages and HOME activities registered for that APK path in `self.apks`

## Phase 2: Foundational

- [X] T002 Add `fake_homes`, `is_fake_home()` and a shared package matcher to cleanmytv/profiles/base.py; union `fake_homes` in `merged_with`
- [X] T003 Declare fake homes in cleanmytv/profiles/generic.py and cleanmytv/profiles/xiaomi.py (FR-001)

## Phase 3: US1 - Guard counts only real launchers (P1)

- [X] T004 [P] [US1] Tests in tests/test_launcher.py: MOSR4 advanced + replace-launcher refused; with FLauncher included; `com.duokan.factorytest` doesn't count
- [X] T005 [US1] Add `real_homes()` and use it in the `plan` guard in cleanmytv/core.py, removing the hard-coded settings packages

## Phase 4: US2 - Fake homes can't become the default (P1)

- [X] T006 [P] [US2] Tests in tests/test_launcher.py: `set_home` refuses setupwraith; `install_launcher` with a non-launcher APK raises and leaves the default unchanged; with FLauncher sets it; `launcher list` marks fake homes; CLI refusals exit 1
- [X] T007 [US2] Update `set_home` and `install_launcher` in cleanmytv/core.py (plan.md Design)
- [X] T008 [US2] Pass the profile and mark fake homes in `cmd_launcher` in cleanmytv/cli.py

## Phase 5: Polish

- [X] T009 [P] Test in tests/test_launcher.py: cleanmytv/core.py contains no package names (FR-005)
- [X] T010 [P] Update specs/003-launcher-replacement/spec.md edge case on settings apps to reference spec 007; mark spec 007 Implemented
- [X] T011 Run `python -m pytest`; dry-run `clean --level advanced --replace-launcher` on the real MOSR4 (SC-001)
