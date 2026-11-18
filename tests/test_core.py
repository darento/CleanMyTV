import json

import pytest

from cleanmytv import backup, core
from cleanmytv.profiles import Level, resolve

from conftest import PKGS, make


def test_xiaomi_profile_detected():
    adb, profile = make()
    assert "xiaomi" in profile.name
    assert resolve({"ro.product.manufacturer": "Sony"}).name == "android-tv"


def test_scan_reports_known_and_unknown_vendor_packages():
    adb, profile = make()
    res = core.scan(adb, profile)
    present = {b.package for b in res.present}
    assert {"com.google.android.feedback", "com.mitv.videoplayer", "com.mitv.tvhome.atv"} <= present
    assert res.unknown_vendor == ["com.mitv.unknownthing"]  # tvplayer is protected, not listed


def test_plan_respects_level_and_skips_launcher_by_default():
    adb, profile = make()
    safe = {b.package for b in core.plan(adb, profile, Level.SAFE)}
    assert "com.google.android.feedback" in safe
    assert "com.netflix.ninja" not in safe
    adv = {b.package for b in core.plan(adb, profile, Level.ADVANCED)}
    assert "com.netflix.ninja" in adv
    assert "com.mitv.tvhome.atv" not in adv


def test_launcher_removal_requires_alternative():
    adb, profile = make()
    with pytest.raises(core.PlanError):
        core.plan(adb, profile, Level.ADVANCED, allow_launcher=True)
    adb.user0.add("me.efesser.flauncher")
    adb.homes.append("me.efesser.flauncher/.MainActivity")
    items = core.plan(adb, profile, Level.ADVANCED, allow_launcher=True)
    assert "com.mitv.tvhome.atv" in {b.package for b in items}


def test_protected_packages_cannot_be_included():
    adb, profile = make()
    with pytest.raises(core.PlanError):
        core.plan(adb, profile, Level.SAFE, include=["com.xiaomi.mitv.tvplayer"])


def test_clean_then_restore_round_trip(tmp_path):
    adb, profile = make()
    props = core.device_props(adb)
    items = core.plan(adb, profile, Level.SAFE, include=["com.mitv.unknownthing"])
    identity = backup.identify(adb, props)
    path = backup.locate(tmp_path, identity, adb.serial, log=lambda *_: None)
    ok, fail = core.clean(adb, items, path, props, identity, log=lambda *_: None)
    assert fail == 0 and ok == len(items)
    assert "com.mitv.unknownthing" in adb.disabled
    data = json.loads(path.read_text())
    assert {a["package"] for a in data["actions"]} == {b.package for b in items}

    ok, fail = core.restore(adb, path, log=lambda *_: None)
    assert fail == 0 and ok == len(items)
    assert set(PKGS) == adb.user0 and not adb.disabled
    assert json.loads(next(tmp_path.glob("*.json")).read_text())["actions"] == []


def test_tweaks_apply_and_revert():
    adb, profile = make()
    core.run_tweaks(adb, profile, ["animations"], log=lambda *_: None)
    assert "settings put global window_animation_scale 0.5" in adb.log
    core.run_tweaks(adb, profile, ["animations"], revert=True, log=lambda *_: None)
    assert adb.log[-1] == "settings put global animator_duration_scale 1"
