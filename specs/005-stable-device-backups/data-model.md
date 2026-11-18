# Data Model: Backups That Survive an IP Change

## DeviceIdentity

| Field | Type | Notes |
|---|---|---|
| `model` | str | `ro.product.model`, may be empty |
| `source` | `"serialno"` \| `"android_id"` \| `None` | Where the identifier came from; `None` = no stable identity |
| `id_hash` | str \| None | First 12 hex chars of SHA-256 of `"<source>:<value>"`; `None` when `source` is `None` |

Rules:
- Values that are empty, `unknown`, `null`, `0123456789ABCDEF` or all zeros are treated as
  missing (research R1).
- `stable` is true when `id_hash` is set.

## Backup file (format v2)

Name: `<sanitized model>-<id_hash>.json`. Without a stable identity: the v0.1.0 name
`<sanitized model>-<sanitized adb serial>.json`.

```json
{
  "format": 2,
  "device_id": "3f2a9c01b7e4",
  "id_source": "serialno",
  "device": { "ro.product.manufacturer": "Xiaomi", "ro.product.model": "MiTV-AXFR0", "...": "..." },
  "actions": [ { "package": "com.mitv.screensaver", "method": "uninstall", "time": 1763490000 } ],
  "migrated_from": ["MiTV-AXFR0-192.168.1.50_5555.json"]
}
```

- `device_id` / `id_source` are `null` for a backup without a stable identity.
- `migrated_from` lists the legacy file names merged into this one (informational).

## Legacy backup (format v1, v0.1.0)

`{"device": {...}, "actions": [...]}` with no `format` and no `device_id`. Recognized by the
missing `device_id` key. After migration it is renamed to `<name>.json.migrated`.

## Backup lookup (state transitions)

```text
explicit --backup-file ──► use that path (must exist) ──► done
        │ no
stable identity? ── no ──► v0.1.0 name for model+serial (warn)
        │ yes
target = <model>-<id_hash>.json
legacy candidates = *.json without device_id
  exact v0.1.0 name for model+current serial? ──► migrate it into target
  else exactly one with same model           ──► migrate it into target (log which)
  else several with same model                ──► BackupError (list them), nothing changed
  else none                                   ──► target as is
```

## Errors

- `BackupError(RuntimeError)`: unreadable JSON (names the file; file not touched), ambiguous
  legacy backups, `--backup-file` not found. The CLI shows `Error: ...`, exit code 1.
