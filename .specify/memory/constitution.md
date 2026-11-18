# CleanMyTV Constitution

## Core Principles

### I. Reversible by Default

Every change CleanMyTV makes to a device MUST be undoable with `cleanmytv restore` or a matching
`--revert`.

- Packages MUST be removed only with `pm uninstall -k --user 0` (method `uninstall`) or
  `pm disable-user --user 0` (method `disable`). Full uninstalls, deleting from the system
  partition, and anything needing root are forbidden.
- Each successful removal MUST be written to the device's backup file
  (`<backup-dir>/<model>-<serial>.json`) right away, before the next package is touched, so
  an interrupted run can still be restored.
- Every `Tweak` that changes a persistent setting MUST define `revert` commands that bring it
  back to its stock value. One-shot maintenance tweaks that leave no setting behind (clearing
  caches, recompiling apps) may have an empty `revert`, and their description says so.

Rationale: users run this on TVs they own and depend on; a factory reset should never be the
only way back.

### II. Dry Run Before Apply

Commands that change a device MUST show what they will do before doing it.

- `clean` MUST print its plan and stop unless `--apply` is passed.
- New commands that change a device MUST follow the same rule (dry run by default, an
  explicit flag to apply) unless the change is a direct single-package action the user named.

Rationale: package names differ between models and firmwares; the user has to see the
list for their own TV before anything happens.

### III. Never Leave the TV Unusable

CleanMyTV MUST refuse any action that could leave the TV without picture, input, settings or
a home screen.

- Packages in a profile's `protected` list (exact names, or prefixes ending in `.`) MUST never
  be removed, whatever the bloat lists, `--include` or the level say. Trying to MUST raise
  `PlanError`.
- Launcher entries (`is_launcher=True`) MUST be left out of the plan unless the user passes
  `--replace-launcher`, and even then the plan MUST be refused if no other HOME activity is
  installed.
- Packages for HDMI inputs, the tuner, picture settings, system settings and Google Play
  Services belong in `protected`.

Rationale: a TV with no launcher or no working input is hard for the user to recover.

### IV. Generic Core, Vendor Profiles

Device logic MUST stay independent of brands; everything brand-specific lives in a profile.

- `core.py` MUST NOT contain package names or brand checks. Bloat lists, protected packages,
  vendor prefixes and tweaks belong in `profiles/`.
- Every vendor profile is merged on top of `GenericAndroidTV` and registered in
  `VENDOR_PROFILES`. It MUST detect its own devices through `matches(props)`.
- Bloat entries MUST have a removal `Level` (SAFE, MODERATE, ADVANCED). Entries not yet checked
  on a real device MUST be marked `verified=False`.
- `scan` MUST keep listing vendor packages the profile doesn't know about, so the lists can grow.

Rationale: support for a new brand should be one new file, with no risk to the brands that
already work.

### V. Device-Free Tests

All behaviour MUST be testable without a TV or the `adb` binary.

- `core` functions take an `Adb`-like object; tests use `FakeAdb`, which models user-0
  packages, system packages, disabled packages and HOME activities.
- Every change to plan/clean/restore/tweak logic, and every safety rule in Principles I–III,
  MUST be covered by a test in `tests/`. `python -m pytest` MUST pass before merging.

Rationale: contributors rarely own the TV a profile targets, so the safety rules have to be
checked in code.

## Technical Constraints

- Python 3.9 or newer, standard library only at runtime. Adding a runtime dependency requires
  amending this constitution.
- The only thing CleanMyTV talks to is the external `adb` binary (Android platform-tools), run
  through `cleanmytv/adb.py`. Network access is limited to ADB.
- Every value put into a device shell command MUST be escaped with `shlex.quote`.
- Messages, help text and README are in Spanish. Code, comments, docstrings and Spec Kit
  documents (specs, plans, tasks) are in English.
- The layers are `adb.py` (transport) → `core.py` (operations) → `cli.py` (argparse, output,
  exit codes). The CLI turns `AdbError`, `PlanError` and `ValueError` into exit code 1.

## Development Workflow

- New features and brand profiles follow Spec Kit: `/speckit-specify` → (`/speckit-clarify`) →
  `/speckit-plan` → `/speckit-tasks` → `/speckit-implement`, with documents in `specs/NNN-*/`.
- Specs for features that already exist describe current behaviour and are kept up to date
  when that behaviour changes.
- Plans MUST include a Constitution Check against Principles I–V. Any exception MUST be
  justified in the plan's Complexity Tracking section.
- Changes to a profile's bloat list SHOULD say where each package name came from (tested
  device/firmware, or a community list → `verified=False`).

## Governance

This constitution takes priority over other guidance in the repository. CLAUDE.md and the
README MUST agree with it; if they don't, the constitution wins and the other file is fixed.

- Amendments are made with `/speckit-constitution`, in a commit that only touches the
  constitution and the files that must change with it.
- Versioning follows semver: MAJOR for removing or redefining a principle, MINOR for a new
  principle or section or for expanding one significantly, PATCH for wording changes.
- Reviews MUST check that changes follow Principles I–V. Weakening a safety rule
  (I–III) requires a MAJOR bump and a stated reason.

**Version**: 1.0.0 | **Ratified**: 2026-11-18 | **Last Amended**: 2026-11-18
