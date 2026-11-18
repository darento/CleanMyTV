# Research: Xiaomi Profile From Community Lists

Sources read on 2026-11-18:

| Id | Source | Target |
|---|---|---|
| `mosr4-scan` | `cleanmytv scan` on the user's MiTV-MOSR4 | Google TV 11, MediaTek (the real device) |
| `cleanyourtv` | https://cleanyourtv.com/models/xiaomi-mitv-mosr4/ | MiTV-MOSR4 |
| `cleanyourtv-mooq0` | https://github.com/Gathin23/cleanyourtv/blob/main/examples/xiaomi-mitv-mooq0/debloat.txt | MiTV-MOOQ0, P1, Q1 (Android TV 10/11) |
| `alpefe` | https://github.com/AlPeFe/xiaomi-tv-debloat | MiTV-MSSP3, Android TV 9 |
| `rc0j` | https://github.com/rc0j/xiaomi-smarttv-debloat | Xiaomi TV A 43, Android TV |
| `ramxcorp` | https://github.com/RamXcorp/mi-tv-limpieza | Mi TV / Mi Box (Spanish) |
| `tvdebloat` | https://tvdebloat.com/devices/xiaomi-mitv-axso0/ | MiTV-AXSO0, Android TV 9 |

## R1. Removal method

- **Decision**: `disable` (`pm disable-user --user 0`) becomes the default for every entry.
- **Rationale**: cleanyourtv, cleanyourtv-mooq0, alpefe and tvdebloat all disable; alpefe says
  never uninstall. ramxcorp uninstalled and reported lost functions (options button, video
  smoothing). Both methods are reversible, but disable keeps the package and its data in place.
- **Alternatives**: keep `uninstall -k` (frees slightly more storage; rejected for the reported
  breakage).
- **Compatibility**: `restore` already runs `cmd package install-existing` + `pm enable`, which
  undoes both, so v0.1.0 and spec 005 backups with `uninstall` keep working.

## R2. Entries and levels (all present on the MOSR4 → `verified=True`)

| Package | Level | Sources |
|---|---|---|
| `com.miui.tv.analytics` | safe | mosr4-scan, cleanyourtv, alpefe, rc0j, ramxcorp, tvdebloat |
| `com.xiaomi.statistic` | safe | mosr4-scan, cleanyourtv, alpefe, tvdebloat |
| `com.xiaomi.tvqs.overseas` | safe | mosr4-scan, cleanyourtv, cleanyourtv-mooq0 |
| `com.mitv.toolhouse` | safe | mosr4-scan, cleanyourtv |
| `com.xiaomi.mitv.tvmanager` | safe | mosr4-scan, cleanyourtv, alpefe, tvdebloat |
| `com.xiaomi.mitv.manualhelp` | safe | mosr4-scan, cleanyourtv |
| `com.xiaomi.mimusic2` | safe | mosr4-scan, cleanyourtv, alpefe, rc0j, tvdebloat |
| `com.mitv.tvhome.mitvplus` | moderate | mosr4-scan; cleanyourtv skips it by default |
| `com.mitv.tvhome.oemtab` | moderate | mosr4-scan; cleanyourtv skips it by default |
| `com.xiaomi.mitv.smartshare` | moderate | mosr4-scan, cleanyourtv; optional in cleanyourtv-mooq0 |
| `com.xiaomi.wfdsinkhelperservice` | moderate | mosr4-scan, cleanyourtv; caution in tvdebloat |
| `com.xiaomi.mitv.updateservice` | advanced | mosr4-scan; optional in cleanyourtv; caution in tvdebloat |
| `com.mitv.upgrader` | advanced | mosr4-scan; optional in cleanyourtv |
| `com.mitv.ABUpdateStatus` | advanced | mosr4-scan; optional in cleanyourtv |

Existing entries confirmed by the MOSR4 scan (become verified): `com.mitv.gallery`,
`com.mitv.videoplayer`, `com.mitv.tvhome.michannel` (all removed and restored on the real TV
with no problems), `com.xiaomi.mitv.smartshare`, `com.mitv.tvhome.atv`. Existing entries not on
the MOSR4 stay `verified=False`.

## R3. Protected

| Package | Why | Sources |
|---|---|---|
| `com.xiaomi.android.tvsetup.partnercustomizer` | Bluetooth remote pairing (BleRcActivity) | cleanyourtv-mooq0; ramxcorp reported problems after removing it |
| `com.mitv.overseaservice` | holds the Netflix key | cleanyourtv |
| `mitv.service` | core Xiaomi TV service | alpefe, cleanyourtv-mooq0 |
| `com.xiaomi.gtv.settings` | Xiaomi settings on Google TV | mosr4-scan (name) |
| `com.mitv.livetv`, `com.mitv.livetv.*` | live TV / inputs / CI module | mosr4-scan (names); inputs are protected in every source |
| `com.google.android.tv.remote.service` | remote control | alpefe |
| `com.android.location.fused` | boot loop if disabled | alpefe |
| `com.google.android.apps.mediashell` | Chromecast built-in | alpefe, cleanyourtv-mooq0, tvdebloat (keep if you cast) |

## R4. Google TV app

- **Decision**: `com.google.android.videos` moves from safe to moderate (generic profile).
- **Rationale**: cleanyourtv's MOSR4 (Google TV) list doesn't touch it; the guides that remove it
  target classic Android TV. On Google TV it provides the home screen's library and
  recommendations.

## R5. Source field

- **Decision**: add `source: str = ""` to `Bloat`; Xiaomi entries cite the ids above
  (comma-separated). Shown only in code; `scan` output unchanged.
