# CLI Contract Changes

## `cleanmytv restore`

```text
cleanmytv restore [PKG ...] [--backup-file PATH] [--host IP] [-s SERIAL] [--profile P] [--backup-dir DIR]
```

| Option | New? | Behaviour |
|---|---|---|
| `--backup-file PATH` | yes | Use this backup file; skip identity lookup and migration. Missing file → `Error: ...`, exit 1. Restored entries are removed from this file. |

Messages (Spanish, user-facing):
- Migration: `Backup antiguo migrado: <old name> → <new name>`
- No stable identity: `Aviso: la TV no da un identificador estable; el backup queda ligado a <serial>.`
- Ambiguous: `Hay varios backups antiguos para <model>: <a>, <b>. Elige uno con --backup-file.` (exit 1)

## `cleanmytv clean`

No new options. With `--apply`, the backup is located/migrated exactly like `restore` (same
messages). Without `--apply`, the backup folder is not read or written.

## Exit codes

Unchanged: 0 success, 1 handled error (now including `BackupError`), 2 missing argument.
