import json

import pytest

from cleanmytv import core
from cleanmytv.profiles import Level, resolve


class FakeAdb:
    """Simulates the parts of `pm` / `cmd package` that CleanMyTV uses."""

    serial = "192.168.1.50:5555"

    def __init__(self, packages, props=None, homes=None):
        self.system = set(packages)
        self.user0 = set(packages)
        self.disabled = set()
        self.props = props or {"ro.product.manufacturer": "Xiaomi", "ro.product.model": "MiTV-AXFR0"}
        self.homes = homes if homes is not None else []
        self.log = []

    def getprop(self, k):
        return self.props.get(k, "")

    def installed_packages(self):
        return set(self.user0)

    def all_packages(self):
        return set(self.system)

    def disabled_packages(self):
        return set(self.disabled)

    def home_activities(self):
        return [h for h in self.homes if h.split("/")[0] in self.user0 - self.disabled]

    def shell(self, cmd, timeout=60):
        self.log.append(cmd)
        parts = cmd.split()
        pkg = parts[-1]
        if cmd.startswith("pm uninstall"):
            self.user0.discard(pkg)
            return "Success"
        if cmd.startswith("pm disable-user"):
            self.disabled.add(pkg)
            return f"Package {pkg} new state: disabled-user"
        if cmd.startswith("cmd package install-existing"):
            if pkg in self.system:
                self.user0.add(pkg)
                return f"Package {pkg} installed for user: 0"
            return "Failure"
        if cmd.startswith("pm enable"):
            self.disabled.discard(pkg)
            return f"Package {pkg} new state: enabled"
        return ""


PKGS = [
    "android", "com.android.systemui", "com.google.android.gms",
    "com.google.android.feedback", "com.netflix.ninja",
    "com.mitv.videoplayer", "com.mitv.tvhome.atv", "com.mitv.unknownthing",
    "com.xiaomi.mitv.tvplayer",
]


def make():
    adb = FakeAdb(PKGS, homes=["com.mitv.tvhome.atv/.MainActivity"])
    return adb, resolve(core.device_props(adb))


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
    ok, fail = core.clean(adb, items, tmp_path, props, log=lambda *_: None)
    assert fail == 0 and ok == len(items)
    assert "com.mitv.unknownthing" not in adb.user0
    backup = json.loads(next(tmp_path.glob("*.json")).read_text())
    assert {a["package"] for a in backup["actions"]} == {b.package for b in items}

    ok, fail = core.restore(adb, tmp_path, props, log=lambda *_: None)
    assert fail == 0 and ok == len(items)
    assert set(PKGS) == adb.user0
    assert json.loads(next(tmp_path.glob("*.json")).read_text())["actions"] == []


def test_tweaks_apply_and_revert():
    adb, profile = make()
    core.run_tweaks(adb, profile, ["animations"], log=lambda *_: None)
    assert "settings put global window_animation_scale 0.5" in adb.log
    core.run_tweaks(adb, profile, ["animations"], revert=True, log=lambda *_: None)
    assert adb.log[-1] == "settings put global animator_duration_scale 1"
