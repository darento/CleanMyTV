"""Spec 005: backups that survive an IP change."""

import json

import pytest

from cleanmytv import backup, cli, core
from cleanmytv.profiles import Level

from conftest import PKGS, make

quiet = lambda *_: None  # noqa: E731
MODEL = "MiTV-AXFR0"
IP_A, IP_B = "192.168.1.50:5555", "192.168.1.77:5555"


def do_clean(adb, profile, backup_dir, include=()):
    props = core.device_props(adb)
    identity = backup.identify(adb, props)
    path = backup.locate(backup_dir, identity, adb.serial, log=quiet)
    items = core.plan(adb, profile, Level.SAFE, include=list(include))
    core.clean(adb, items, path, props, identity, log=quiet)
    return items, path


def do_restore(adb, backup_dir, explicit=None, log=quiet):
    identity = backup.identify(adb, core.device_props(adb))
    path = backup.locate(backup_dir, identity, adb.serial, explicit=explicit, log=log)
    return core.restore(adb, path, log=quiet)


def write_legacy(backup_dir, serial, packages, model=MODEL):
    backup_dir.mkdir(parents=True, exist_ok=True)
    p = backup_dir / backup.legacy_name(model, serial)
    p.write_text(json.dumps({
        "device": {"ro.product.model": model},
        "actions": [{"package": pkg, "method": "uninstall", "time": 1} for pkg in packages],
    }))
    return p


# --- US1: restore after the IP changed ---------------------------------------------------
def test_restore_after_ip_change(tmp_path):
    adb, profile = make(serial=IP_A)
    items, _ = do_clean(adb, profile, tmp_path)
    assert items
    adb.serial = IP_B
    ok, fail = do_restore(adb, tmp_path)
    assert (ok, fail) == (len(items), 0)
    assert adb.user0 == set(PKGS)
    assert len(list(tmp_path.glob("*.json"))) == 1


def test_cleanups_at_two_addresses_share_one_backup(tmp_path):
    adb, profile = make(serial=IP_A)
    first, _ = do_clean(adb, profile, tmp_path)
    adb.serial = IP_B
    second, _ = do_clean(adb, profile, tmp_path, include=["com.mitv.unknownthing"])
    assert [b.package for b in second] == ["com.mitv.unknownthing"]
    ok, _ = do_restore(adb, tmp_path)
    assert ok == len(first) + len(second)
    assert adb.user0 == set(PKGS)


def test_two_tvs_same_model_keep_separate_backups(tmp_path):
    tv1, profile = make(serial=IP_A)
    tv2, _ = make(serial=IP_B)
    tv2.props = dict(tv1.props, **{"ro.serialno": "OTHER456"})
    tv1_items, _ = do_clean(tv1, profile, tmp_path)
    tv2_items, _ = do_clean(tv2, profile, tmp_path, include=["com.mitv.unknownthing"])
    assert len(list(tmp_path.glob("*.json"))) == 2
    tv1.serial = IP_B  # tv1 moves to the address tv2 used before
    ok, _ = do_restore(tv1, tmp_path)
    assert ok == len(tv1_items) and tv1.user0 == set(PKGS)  # only tv1's own packages
    ok, _ = do_restore(tv2, tmp_path)
    assert ok == len(tv2_items) and tv2.user0 == set(PKGS)  # only tv2's own packages


def test_identity_placeholder_serial_falls_back_to_android_id():
    adb, _ = make(android_id="a1b2c3d4e5f60718")
    adb.props["ro.serialno"] = "0123456789ABCDEF"
    ident = backup.identify(adb, core.device_props(adb))
    assert ident.source == "android_id" and ident.stable


def test_no_stable_identity_uses_legacy_name_and_warns(tmp_path):
    adb, _ = make(serial=IP_A)
    adb.props["ro.serialno"] = ""
    ident = backup.identify(adb, core.device_props(adb))
    assert not ident.stable
    messages = []
    path = backup.locate(tmp_path, ident, adb.serial, log=messages.append)
    assert path.name == backup.legacy_name(MODEL, IP_A)
    assert messages and messages[0].startswith("Aviso")


def test_corrupt_backup_is_reported_and_left_untouched(tmp_path):
    adb, _ = make()
    ident = backup.identify(adb, core.device_props(adb))
    path = tmp_path / backup.backup_name(ident, adb.serial)
    path.write_text("{not json")
    with pytest.raises(backup.BackupError, match=path.name):
        core.restore(adb, path, log=quiet)
    assert path.read_text() == "{not json"


def test_dry_run_clean_does_not_touch_backups(tmp_path, monkeypatch):
    adb, _ = make()
    monkeypatch.setattr(cli, "Adb", lambda serial=None: adb)
    assert cli.main(["clean", "--backup-dir", str(tmp_path / "b")]) == 0
    assert not (tmp_path / "b").exists()


# --- US2: v0.1.0 backups -----------------------------------------------------------------
def test_legacy_backup_for_current_address_is_migrated(tmp_path):
    adb, _ = make(serial=IP_A)
    adb.user0.discard("com.netflix.ninja")
    old = write_legacy(tmp_path, IP_A, ["com.netflix.ninja"])
    ok, _ = do_restore(adb, tmp_path)
    assert ok == 1 and "com.netflix.ninja" in adb.user0
    assert not old.exists()
    assert (tmp_path / (old.name + ".migrated")).exists()
    new = json.loads(next(tmp_path.glob("*.json")).read_text())
    assert new["format"] == 2 and new["migrated_from"] == [old.name]


def test_single_legacy_backup_at_other_address_is_migrated(tmp_path):
    adb, _ = make(serial=IP_B)
    adb.user0.discard("com.netflix.ninja")
    old = write_legacy(tmp_path, IP_A, ["com.netflix.ninja"])
    messages = []
    ok, _ = do_restore(adb, tmp_path, log=messages.append)
    assert ok == 1
    assert any(old.name in m for m in messages)


def test_several_legacy_backups_are_not_guessed(tmp_path):
    adb, _ = make(serial=IP_B)
    a = write_legacy(tmp_path, IP_A, ["com.netflix.ninja"])
    b = write_legacy(tmp_path, "192.168.1.99:5555", ["com.mitv.videoplayer"])
    with pytest.raises(backup.BackupError, match="--backup-file"):
        do_restore(adb, tmp_path)
    assert sorted(p.name for p in tmp_path.iterdir()) == sorted([a.name, b.name])


def test_new_and_legacy_backups_merge_without_duplicates(tmp_path):
    adb, profile = make(serial=IP_B)
    _, path = do_clean(adb, profile, tmp_path)  # writes the new-format file
    removed = [a["package"] for a in json.loads(path.read_text())["actions"]]
    write_legacy(tmp_path, IP_A, removed[:1] + ["com.mitv.unknownthing"])
    adb.user0.discard("com.mitv.unknownthing")
    ident = backup.identify(adb, core.device_props(adb))
    backup.locate(tmp_path, ident, adb.serial, log=quiet)
    pkgs = [a["package"] for a in json.loads(path.read_text())["actions"]]
    assert sorted(pkgs) == sorted(set(removed) | {"com.mitv.unknownthing"})


# --- US3: choose the backup file by hand -------------------------------------------------
def test_explicit_backup_file(tmp_path):
    adb, _ = make(serial=IP_B)
    adb.user0.discard("com.netflix.ninja")
    chosen = write_legacy(tmp_path / "elsewhere", IP_A, ["com.netflix.ninja"])
    write_legacy(tmp_path, "192.168.1.99:5555", ["x"])  # would be ambiguous/irrelevant
    ok, _ = do_restore(adb, tmp_path, explicit=chosen)
    assert ok == 1 and "com.netflix.ninja" in adb.user0
    assert (tmp_path / backup.legacy_name(MODEL, "192.168.1.99:5555")).exists()  # nothing migrated


def test_explicit_backup_file_missing(tmp_path, monkeypatch):
    adb, _ = make()
    with pytest.raises(backup.BackupError):
        do_restore(adb, tmp_path, explicit=tmp_path / "nope.json")
    monkeypatch.setattr(cli, "Adb", lambda serial=None: adb)
    assert cli.main(["restore", "--backup-file", str(tmp_path / "nope.json")]) == 1
