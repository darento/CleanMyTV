# Implementation Plan: Xiaomi Profile From Community Lists

**Branch**: n/a (spec directory `006-xiaomi-community-profile`) | **Date**: 2026-11-18 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/006-xiaomi-community-profile/spec.md`

## Summary

Data change to the profiles plus one default: `Bloat.method` defaults to `disable`, `Bloat`
gains a `source` field, the Xiaomi profile gets 14 new entries and 6 protected names, the generic
profile protects remote service, fused location and Chromecast, and the Google TV app moves to
moderate. No CLI or backup format change. See [research.md](research.md).

## Technical Context

**Language/Version**: Python 3.9+

**Primary Dependencies**: none at runtime

**Storage**: unchanged (backup files from spec 005)

**Testing**: pytest with `FakeAdb`; new `tests/test_profiles.py`

**Target Platform**: Xiaomi Android TV / Google TV over ADB

**Project Type**: CLI

**Performance Goals**: n/a (fewer background apps on the TV is the user-facing gain)

**Constraints**: no new commands on the device; `disable-user` is already supported by `core.clean`

**Scale/Scope**: ~30 profile entries, ~30 protected names

## Constitution Check

| Principle | Check | Result |
|---|---|---|
| I. Reversible by Default | `disable` is reversible; restore handles both methods; backups unchanged. | Pass |
| II. Dry Run Before Apply | Unchanged. | Pass |
| III. Never Leave the TV Unusable | Strengthened: remote pairing, Netflix, inputs, settings, boot, casting protected; overlap test. | Pass |
| IV. Generic Core, Vendor Profiles | Only `profiles/` change, plus the `Bloat` default in `base.py`. `core.py` untouched. | Pass |
| V. Device-Free Tests | All stories tested with `FakeAdb`. | Pass |
| Technical constraints | Spanish descriptions; standard library only. | Pass |

Post-design re-check: passes.

## Project Structure

### Documentation (this feature)

```text
specs/006-xiaomi-community-profile/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── tasks.md
```

No `contracts/`: the CLI doesn't change.

### Source Code

```text
cleanmytv/profiles/
├── base.py      # Bloat.method default "disable"; new Bloat.source
├── generic.py   # videos → moderate; 3 protected added
└── xiaomi.py    # 14 new entries, verified flags, sources, 6 protected added
tests/
├── conftest.py      # make_mosr4(): fake with the real MOSR4 package set
└── test_profiles.py # NEW
README.md            # removal method wording
```

**Structure Decision**: existing layout.

## Complexity Tracking

No violations.
