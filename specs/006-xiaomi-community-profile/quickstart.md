# Quickstart: Validate the Xiaomi Profile Update

## Automated

```bash
python -m pytest tests/test_profiles.py -v
python -m pytest
```

Covers: default method `disable` (US2), safe/moderate/advanced contents on a fake MOSR4 (US1,
US4), Google TV app only from moderate (US1-3), every FR-005 package refused with `--include`
and absent from scan's unknown list (US3), no bloat/protected overlap in any profile (FR-009),
verified flags and sources (US5), restore of an old `uninstall` backup (US2-2).

## Manual (MiTV-MOSR4)

1. `cleanmytv clean -s <ip>:5555` → plan shows the 7 new safe entries plus the 6 from before,
   all `[disable]`, and no `com.google.android.videos`.
2. `cleanmytv clean -s <ip>:5555 --apply`, then `adb reboot`.
3. Check on the TV: home screen, remote (including Bluetooth and mic), HDMI inputs, Netflix,
   casting (SC-004).
4. `cleanmytv restore -s <ip>:5555` → everything back.
