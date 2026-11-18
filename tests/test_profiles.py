"""Spec 006: Xiaomi profile from community lists."""

import json

import pytest

from cleanmytv import backup, core
from cleanmytv.profiles import Level, VENDOR_PROFILES
from cleanmytv.profiles.generic import GenericAndroidTV
from cleanmytv.profiles.xiaomi import Xiaomi

from conftest import MOSR4_PKGS, make_mosr4

quiet = lambda *_: None  # noqa: E731

NEW_SAFE = ["com.miui.tv.analytics", "com.xiaomi.statistic", "com.xiaomi.tvqs.overseas",
            "com.mitv.toolhouse", "com.xiaomi.mitv.tvmanager", "com.xiaomi.mitv.manualhelp",
            "com.xiaomi.mimusic2"]
NEW_MODERATE = ["com.mitv.tvhome.mitvplus", "com.mitv.tvhome.oemtab", "com.xiaomi.mitv.smartshare",
                "com.xiaomi.wfdsinkhelperservice"]
NEW_ADVANCED = ["com.xiaomi.mitv.updateservice", "com.mitv.upgrader", "com.mitv.ABUpdateStatus"]
PROTECTED = ["com.xiaomi.android.tvsetup.partnercustomizer", "com.mitv.overseaservice", "mitv.service",
             "com.xiaomi.gtv.settings", "com.mitv.livetv", "com.mitv.livetv.ci_mediatek",
             "com.google.android.tv.remote.service", "com.android.location.fused",
             "com.google.android.apps.mediashell"]


def all_profiles():
    generic = GenericAndroidTV()
    yield generic
    for cls in VENDOR_PROFILES.values():
        yield cls()
        yield generic.merged_with(cls())


def planned(level, **kw):
    adb, profile = make_mosr4()
    return {b.package for b in core.plan(adb, profile, level, **kw)}


# --- US2: disable, not uninstall ---------------------------------------------------------
@pytest.mark.parametrize("profile", list(all_profiles()), ids=lambda p: p.name)
def test_every_entry_disables(profile):
    assert [b.package for b in profile.bloat if b.method != "disable"] == []


def test_clean_issues_only_disable_and_restore_reenables(tmp_path):
    adb, profile = make_mosr4()
    props = core.device_props(adb)
    ident = backup.identify(adb, props)
    path = backup.locate(tmp_path, ident, adb.serial, log=quiet)
    items = core.plan(adb, profile, Level.SAFE)
    core.clean(adb, items, path, props, ident, log=quiet)
    removals = [c for c in adb.log if c.startswith("pm ")]
    assert removals and all(c.startswith("pm disable-user --user 0 ") for c in removals)
    assert adb.disabled == {b.package for b in items} and adb.user0 == set(MOSR4_PKGS)
    ok, fail = core.restore(adb, path, log=quiet)
    assert (ok, fail) == (len(items), 0) and not adb.disabled


def test_old_uninstall_backup_still_restores(tmp_path):
    adb, _ = make_mosr4()
    for pkg in ("com.mitv.gallery", "com.mitv.videoplayer"):
        adb.user0.discard(pkg)
    path = tmp_path / "old.json"
    path.write_text(json.dumps({"actions": [
        {"package": "com.mitv.gallery", "method": "uninstall", "time": 1},
        {"package": "com.mitv.videoplayer", "method": "uninstall", "time": 2}]}))
    ok, fail = core.restore(adb, path, log=quiet)
    assert (ok, fail) == (2, 0) and adb.user0 == set(MOSR4_PKGS)


# --- US1: safe level ----------------------------------------------------------------------
def test_safe_plan_has_xiaomi_telemetry_and_junk_but_not_google_tv_app():
    safe = planned(Level.SAFE)
    assert set(NEW_SAFE) <= safe
    assert "com.google.android.videos" not in safe
    assert not safe & set(NEW_MODERATE + NEW_ADVANCED)
    assert "com.google.android.videos" in planned(Level.MODERATE)


def test_google_tv_app_description_mentions_home_screen():
    entry = next(b for b in GenericAndroidTV().bloat if b.package == "com.google.android.videos")
    assert entry.level == Level.MODERATE and "inicio" in entry.description.lower()


# --- US3: protected -----------------------------------------------------------------------
@pytest.mark.parametrize("pkg", PROTECTED)
def test_protected_packages_cannot_be_included(pkg):
    adb, profile = make_mosr4()
    adb.system.add(pkg)
    adb.user0.add(pkg)  # make sure it's installed, so --include isn't just ignored
    assert profile.is_protected(pkg)
    with pytest.raises(core.PlanError):
        core.plan(adb, profile, Level.ADVANCED, include=[pkg])


def test_scan_does_not_offer_protected_packages():
    adb, profile = make_mosr4()
    unknown = set(core.scan(adb, profile).unknown_vendor)
    assert not unknown & set(PROTECTED)


@pytest.mark.parametrize("profile", list(all_profiles()), ids=lambda p: p.name)
def test_no_bloat_entry_is_protected(profile):
    assert [b.package for b in profile.bloat if profile.is_protected(b.package)] == []


# --- US4: moderate and advanced -----------------------------------------------------------
def test_moderate_and_advanced_levels():
    moderate = planned(Level.MODERATE)
    assert set(NEW_MODERATE) <= moderate and not moderate & set(NEW_ADVANCED)
    assert set(NEW_ADVANCED) <= planned(Level.ADVANCED)
    by_pkg = {b.package: b for b in Xiaomi().bloat}
    for pkg in NEW_ADVANCED:
        assert "seguridad" in by_pkg[pkg].description.lower()


# --- US5: verified and sources ------------------------------------------------------------
def test_xiaomi_entries_have_sources_and_verified_matches_mosr4():
    on_tv = set(MOSR4_PKGS)
    for b in Xiaomi().bloat:
        assert b.source, b.package
        assert b.verified == (b.package in on_tv), b.package
