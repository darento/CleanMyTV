# Data Model: Xiaomi Profile From Community Lists

## Bloat (changed)

| Field | Type | Change |
|---|---|---|
| `package` | str | — |
| `description` | str | Spanish, user-facing |
| `level` | Level | — |
| `method` | `"disable"` \| `"uninstall"` | default changes from `"uninstall"` to `"disable"` |
| `is_launcher` | bool | — |
| `verified` | bool | True only when confirmed on a real device (MOSR4 scan) |
| `source` | str | NEW: comma-separated source ids from research.md; empty allowed for generic entries |

Rules:
- `uninstall` is only allowed with a comment stating why (none today).
- No `Bloat.package` may match `Profile.protected` in the same profile or in the merged
  generic + vendor profile (FR-009).

## Profile.protected (extended)

Generic adds: `com.google.android.tv.remote.service`, `com.android.location.fused`,
`com.google.android.apps.mediashell`.

Xiaomi adds: `com.xiaomi.android.tvsetup.partnercustomizer`, `com.mitv.overseaservice`,
`mitv.service`, `com.xiaomi.gtv.settings`, `com.mitv.livetv`, `com.mitv.livetv.` (prefix).

## Backup actions

Unchanged. Entries may carry `"method": "uninstall"` (v0.1.0, spec 005) or `"disable"`; restore
handles both.
