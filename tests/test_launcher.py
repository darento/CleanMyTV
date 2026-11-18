"""Spec 007: only real launchers count as a replacement."""

import re
from pathlib import Path

import pytest

from cleanmytv import cli, core
from cleanmytv.profiles import Level

from conftest import make_mosr4

LAUNCHERX = "com.google.android.apps.tv.launcherx"
FLAUNCHER = "me.efesser.flauncher"


def add_flauncher(adb):
    adb.system.add(FLAUNCHER)
    adb.user0.add(FLAUNCHER)
    adb.homes.append(f"{FLAUNCHER}/.MainActivity")


# --- US1: guard -------------------------------------------------------------------------
def test_google_tv_launcher_needs_a_real_replacement():
    adb, profile = make_mosr4()  # homes: launcherx, setupwraith recovery, settings fallback
    with pytest.raises(core.PlanError):
        core.plan(adb, profile, Level.ADVANCED, allow_launcher=True)
    add_flauncher(adb)
    items = core.plan(adb, profile, Level.ADVANCED, allow_launcher=True)
    assert LAUNCHERX in {b.package for b in items}


def test_factory_test_home_does_not_count():
    adb, profile = make_mosr4()
    adb.system.add("com.duokan.factorytest")
    adb.user0.add("com.duokan.factorytest")
    adb.homes.append("com.duokan.factorytest/.FactoryActivity")
    with pytest.raises(core.PlanError):
        core.plan(adb, profile, Level.ADVANCED, allow_launcher=True)


def test_real_homes_skips_fake_ones():
    adb, profile = make_mosr4()
    assert [h.split("/")[0] for h in core.real_homes(adb, profile)] == [LAUNCHERX]


# --- US2: fake homes can't become the default ---------------------------------------------
def test_set_home_refuses_fake_home():
    adb, profile = make_mosr4()
    with pytest.raises(core.PlanError):
        core.set_home(adb, "com.google.android.tungsten.setupwraith", profile)
    assert adb.home is None


def test_install_non_launcher_apk_keeps_default():
    adb, profile = make_mosr4()
    adb.apks["notalauncher.apk"] = (["com.example.app"], [])
    with pytest.raises(core.PlanError, match="no es un launcher"):
        core.install_launcher(adb, "notalauncher.apk", profile, log=lambda *_: None)
    assert adb.home is None


def test_install_real_launcher_sets_it_as_default():
    adb, profile = make_mosr4()
    adb.apks["flauncher.apk"] = ([FLAUNCHER], [f"{FLAUNCHER}/.MainActivity"])
    home = core.install_launcher(adb, "flauncher.apk", profile, log=lambda *_: None)
    assert home == adb.home == f"{FLAUNCHER}/.MainActivity"


def test_cli_list_marks_fake_homes_and_refusals_exit_1(monkeypatch, capsys):
    adb, _ = make_mosr4()
    monkeypatch.setattr(cli, "Adb", lambda serial=None: adb)
    assert cli.main(["launcher", "list"]) == 0
    out = capsys.readouterr().out
    assert f"{LAUNCHERX}/.home.HomeActivity\n" in out
    assert "RecoveryActivity  (no es un launcher)" in out
    assert cli.main(["launcher", "set", "com.google.android.tungsten.setupwraith"]) == 1


# --- FR-005: no package names in core -------------------------------------------------------
def test_core_has_no_package_names():
    src = (Path(core.__file__)).read_text(encoding="utf-8")
    assert not re.findall(r"""["'](?:com|android|me|org)\.[a-z0-9_.]+["']""", src)
