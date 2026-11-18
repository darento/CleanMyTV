"""Spec 008: light home screen on Google TV (Projectivy)."""

from cleanmytv import cli, core

from conftest import make_mosr4

LAUNCHERX = "com.google.android.apps.tv.launcherx"
PROJ = "com.spocky.projengmenu"
PROJ_HOME = f"{PROJ}/.ui.home.MainActivity"
PROJ_A11Y = f"{PROJ}/{PROJ}.services.ProjectivyAccessibilityService"
WRITES = ("pm ", "cmd package set-home-activity", "settings put", "cmd package install")


def with_projectivy():
    adb, profile = make_mosr4()
    adb.system.add(PROJ)
    adb.user0.add(PROJ)
    adb.homes.append(PROJ_HOME)
    return adb, profile


def no_writes(adb):
    return not [c for c in adb.log if c.startswith(WRITES)]


# --- US1: status --------------------------------------------------------------------------
def test_status_recommends_projectivy_when_only_stock_launcher():
    adb, profile = make_mosr4()
    st = core.launcher_status(adb, profile)
    assert st.step == "install"
    assert st.default.startswith(LAUNCHERX)
    assert st.recommended.package == PROJ and "play.google.com" in st.recommended.play_url
    assert [h.split("/")[0] for h in st.real] == [LAUNCHERX] and len(st.fake) == 2
    assert no_writes(adb)


def test_status_suggests_set_when_installed_but_not_default():
    adb, profile = with_projectivy()
    st = core.launcher_status(adb, profile)
    assert st.step == "set" and st.third_party == [PROJ_HOME] and not st.overrides
    assert no_writes(adb)


def test_status_done_when_default_or_override():
    adb, profile = with_projectivy()
    adb.home = PROJ_HOME
    assert core.launcher_status(adb, profile).step == "done"
    adb, profile = with_projectivy()
    adb.a11y = [PROJ_A11Y, "com.other.app/.SomeService"]
    st = core.launcher_status(adb, profile)
    assert st.step == "done" and st.overrides == [PROJ_A11Y]  # unrelated services ignored


def test_status_unreadable_default(monkeypatch):
    adb, profile = with_projectivy()
    monkeypatch.setattr(adb, "default_home", lambda: None)
    st = core.launcher_status(adb, profile)
    assert st.default is None and st.step == "set"


def test_cli_status_messages(monkeypatch, capsys):
    adb, _ = make_mosr4()
    monkeypatch.setattr(cli, "Adb", lambda serial=None: adb)
    assert cli.main(["launcher", "status"]) == 0
    out = capsys.readouterr().out
    assert "Projectivy Launcher" in out and "Google Play" in out
    adb.system.add(PROJ); adb.user0.add(PROJ); adb.homes.append(PROJ_HOME)  # noqa: E702
    adb.a11y = [PROJ_A11Y, "me.efesser.flauncher/.Svc"]
    adb.system.add("me.efesser.flauncher"); adb.user0.add("me.efesser.flauncher")  # noqa: E702
    adb.homes.append("me.efesser.flauncher/.MainActivity")
    assert cli.main(["launcher", "status"]) == 0
    out = capsys.readouterr().out
    assert "Listo" in out and "más de uno" in out
    assert no_writes(adb)


# --- US2: set Projectivy both ways ----------------------------------------------------------
def test_set_projectivy_and_back_keeps_stock_launcher():
    adb, profile = with_projectivy()
    assert core.set_home(adb, PROJ, profile) == PROJ_HOME == adb.home
    assert core.set_home(adb, LAUNCHERX, profile).startswith(LAUNCHERX)
    assert LAUNCHERX in adb.user0 and LAUNCHERX not in adb.disabled
    assert not [c for c in adb.log if c.startswith("pm ")]


def test_set_home_reports_when_google_tv_ignores_it(monkeypatch):
    adb, profile = with_projectivy()
    monkeypatch.setattr(adb, "default_home", lambda: f"{LAUNCHERX}/.home.HomeActivity")
    try:
        core.set_home(adb, PROJ, profile)
    except core.PlanError as e:
        assert "accesibilidad" in str(e)
    else:
        raise AssertionError("set_home should fail when the default didn't change")
