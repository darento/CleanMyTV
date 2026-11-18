---

description: "Tasks for 008-projectivy-launcher"
---

# Tasks: Light Home Screen on Google TV (Projectivy)

**Input**: [plan.md](plan.md), [spec.md](spec.md) · **Tests**: required (Constitution V)

## Phase 1: Setup

- [X] T001 FakeAdb in tests/conftest.py answers `cmd package resolve-activity` (from `self.home` or the first home) and `settings get secure enabled_accessibility_services` (from `self.a11y`)

## Phase 2: Foundational

- [X] T002 Add `default_home()` and `accessibility_services()` to cleanmytv/adb.py
- [X] T003 Add `RecommendedLauncher` and `Profile.recommended_launchers` (merged) to cleanmytv/profiles/base.py; declare Projectivy and FLauncher in cleanmytv/profiles/generic.py

## Phase 3: US1 - Launcher status (P1)

- [X] T004 [P] [US1] Tests in tests/test_launcher_status.py: install / set / done states, override detection, two-overrides warning, unreadable default, and no write commands sent
- [X] T005 [US1] Add `LauncherStatus` and `launcher_status()` to cleanmytv/core.py
- [X] T006 [US1] Add the `status` action to `cmd_launcher` in cleanmytv/cli.py with the Spanish messages

## Phase 4: US2 - Set Projectivy both ways (P1)

- [X] T007 [P] [US2] Test in tests/test_launcher_status.py: `set_home` to Projectivy and back on a fake MOSR4; stock launcher never disabled

## Phase 5: US3 - README (P2)

- [X] T008 Rewrite the "Capa limpia" section of README.md with the Google TV + Projectivy path and keep the classic Android TV path

## Phase 6: Polish

- [X] T009 Run `python -m pytest`; run `launcher status` on the real MOSR4 (read-only)
- [X] T010 User installs Projectivy from Google Play on the TV; run `status`, `launcher set`, check Home button and undo (SC-001..003)
