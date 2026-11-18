# Research: Backups That Survive an IP Change

## R1. Which stable identifier to read from the TV

- **Decision**: Use `getprop ro.serialno` first; if it is empty or a known placeholder, use
  `settings get secure android_id`; if both fail, there is no stable identity (legacy naming
  + warning, FR-004).
- **Rationale**: `ro.serialno` is the hardware serial (the same value adb shows for USB
  connections), it doesn't depend on the network, and it survives factory resets. Both
  commands run as the shell user without root. `android_id` is a good fallback: stable until
  a factory reset, which already undoes every removal anyway (spec edge case).
- **Placeholders treated as missing**: empty, `unknown`, `null`, `0123456789ABCDEF` (common on
  Amlogic/MediaTek boards that never set a serial), and values made only of `0`.
- **Alternatives considered**:
  - Wi-Fi/Ethernet MAC address: hidden or randomized on recent Android; needs extra
    permissions.
  - `ro.boot.serialno`: usually the same as `ro.serialno`; not worth a third read.
  - A marker file written to the TV: it would itself be a change to the device and could be
    wiped; it goes against keeping CleanMyTV read-only outside removals.

## R2. How to name the backup file

- **Decision**: `<model>-<id-hash>.json`, where `id-hash` is the first 12 hex characters of
  the SHA-256 of `<source>:<identifier>`. The model is sanitized as today.
- **Rationale**: The name stays readable (model first) and filesystem-safe, and the raw serial
  isn't exposed in file names if users share their backups folder. 12 hex characters (48 bits)
  make collisions between a user's TVs practically impossible.
- **Alternatives considered**: raw serial in the name (leaks the serial, may contain odd
  characters); identifier only, without the model (harder to tell files apart by eye).

## R3. Recognizing and migrating v0.1.0 backups

- **Decision**: A legacy backup is any `*.json` in the backup folder whose content has no
  `device_id` key. It belongs to this TV when:
  1. its name is exactly the v0.1.0 name for this model and the current adb serial, or
  2. otherwise, it's the only legacy backup whose stored `ro.product.model` matches.
  Several candidates under rule 2 → `BackupError` listing them (FR-006).
  Migration merges its actions into the new file, writes the new file, then renames the old one
  to `<name>.json.migrated` (FR-005). Renaming keeps it out of the `*.json` scan next time.
- **When**: Only when a backup is about to be used: `clean --apply` and `restore`. A dry-run
  `clean` doesn't touch the backup folder (Constitution II).
- **Alternatives considered**: deleting the old file (goes against Constitution I); leaving
  it in place without renaming (it would be merged again on every run).

## R4. Merging actions

- **Decision**: Old entries first, then new ones, keeping one entry per package (the latest).
  Restore undoes both methods, so the method doesn't matter for deduplication (amended by spec
  006, when the default method changed and old/new entries started to differ).

## R5. Where the code lives

- **Decision**: New module `cleanmytv/backup.py` (identity, locate/migrate, load/save,
  `BackupError`). `core.clean` and `core.restore` receive a resolved backup `Path` instead of
  `backup_dir` + props, and `cli.py` resolves it. `--backup-file` is added to `restore`.
- **Rationale**: Keeps `core.py` about device operations; backup storage becomes testable on
  its own with `tmp_path` and `FakeAdb` (Constitution V). No new dependencies (`hashlib`,
  `json` are in the standard library).
