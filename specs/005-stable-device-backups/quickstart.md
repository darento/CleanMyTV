# Quickstart: Validate Backups That Survive an IP Change

## Automated (no TV needed)

```bash
python -m pytest tests/test_backup.py -v
python -m pytest
```

Expected: all tests pass, including the scenarios below (each maps to spec acceptance
scenarios; see [data-model.md](data-model.md) for the lookup rules).

| Scenario | Spec |
|---|---|
| Clean at serial A, restore at serial B → all packages restored | US1-1 |
| Clean at A, clean again at B, restore → both batches restored | US1-2 |
| Two fake TVs, same model, different serialno → separate files | US1-3 |
| v0.1.0 file with current serial → migrated, old renamed `.migrated` | US2-1 |
| Single v0.1.0 file, other serial → migrated, message names it | US2-2 |
| Two v0.1.0 files same model → `BackupError`, no file changed | US2-3 |
| `restore --backup-file` existing / missing | US3-1, US3-2 |
| No serialno and no android_id → v0.1.0 naming + warning | Edge case |
| Placeholder serial `0123456789ABCDEF` → falls back to android_id | Edge case |
| Corrupt JSON → error names file, file unchanged | FR-008 |
| Dry-run `clean` → backup folder untouched | Constitution II |

## Manual (real TV)

1. `cleanmytv connect <ip>` then `cleanmytv clean --apply` (safe level).
2. Check `backups/`: one file `<model>-<12 hex>.json` with `"format": 2`.
3. Give the TV a new IP (router DHCP reservation, or switch Wi-Fi ↔ Ethernet).
4. `cleanmytv connect <new ip>` then `cleanmytv restore` → the same packages are restored.
5. Upgrade check: copy an old `backups/<model>-<ip>_5555.json` from v0.1.0, run `restore` →
   it is migrated and renamed `.json.migrated`.
