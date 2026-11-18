"""Device-independent operations: scan, plan, clean, restore, tweaks, launcher."""

from __future__ import annotations

import json
import re
import shlex
import time
from dataclasses import dataclass
from pathlib import Path

from .adb import Adb, AdbError
from .profiles import Bloat, Level, Profile

PROP_KEYS = ("ro.product.manufacturer", "ro.product.brand", "ro.product.model", "ro.build.version.release")


def device_props(adb: Adb) -> dict[str, str]:
    return {k: adb.getprop(k) for k in PROP_KEYS}


# ---------------------------------------------------------------------------
# Scan
# ---------------------------------------------------------------------------
@dataclass
class ScanResult:
    present: list[Bloat]          # known bloat currently installed
    already_removed: list[Bloat]  # known bloat present on system but removed/disabled
    unknown_vendor: list[str]     # vendor packages not in the profile -> review these


def scan(adb: Adb, profile: Profile) -> ScanResult:
    installed = adb.installed_packages()
    every = adb.all_packages()
    disabled = adb.disabled_packages()
    known = {b.package for b in profile.bloat}
    present = [b for b in profile.bloat if b.package in installed and b.package not in disabled]
    removed = [b for b in profile.bloat if b.package in every and (b.package not in installed or b.package in disabled)]
    unknown = sorted(
        p for p in installed
        if p not in known and not profile.is_protected(p) and p.startswith(profile.vendor_prefixes or ("\0",))
    )
    return ScanResult(present, removed, unknown)


# ---------------------------------------------------------------------------
# Plan & clean
# ---------------------------------------------------------------------------
class PlanError(RuntimeError):
    pass


def plan(adb: Adb, profile: Profile, level: Level, include: list[str] = (), exclude: list[str] = (),
         allow_launcher: bool = False) -> list[Bloat]:
    installed = adb.installed_packages()
    disabled = adb.disabled_packages()
    active = installed - disabled
    selected = [b for b in profile.bloat if b.level <= level and b.package in active]
    known = {b.package for b in profile.bloat}
    for pkg in include:
        if pkg in active and pkg not in known:
            selected.append(Bloat(pkg, "Añadido manualmente (--include)", Level.SAFE))
        elif pkg in known and pkg in active and all(b.package != pkg for b in selected):
            selected.append(next(b for b in profile.bloat if b.package == pkg))
    selected = [b for b in selected if b.package not in set(exclude)]

    for b in selected:
        if profile.is_protected(b.package):
            raise PlanError(f"{b.package} está protegido y no se puede tocar.")

    launchers = [b for b in selected if b.is_launcher]
    if launchers:
        if not allow_launcher:
            selected = [b for b in selected if not b.is_launcher]
        else:
            removing = {b.package for b in launchers}
            homes = [a.split("/")[0] for a in adb.home_activities()]
            alternatives = [h for h in homes if h not in removing and h not in {"com.android.tv.settings", "com.android.settings"}]
            if not alternatives:
                raise PlanError(
                    "No hay otro launcher instalado. Instala uno primero con "
                    "`cleanmytv launcher install <apk>`, o te quedarías sin pantalla de inicio."
                )
    return selected


def _backup_path(backup_dir: Path, props: dict[str, str], serial: str | None) -> Path:
    name = "-".join(filter(None, [props.get("ro.product.model"), serial])) or "device"
    return backup_dir / (re.sub(r"[^A-Za-z0-9._-]+", "_", name) + ".json")


def load_backup(path: Path) -> dict:
    if path.exists():
        return json.loads(path.read_text())
    return {"actions": []}


def clean(adb: Adb, items: list[Bloat], backup_dir: Path, props: dict[str, str], log=print) -> tuple[int, int]:
    backup_dir.mkdir(parents=True, exist_ok=True)
    path = _backup_path(backup_dir, props, adb.serial)
    state = load_backup(path)
    state["device"] = props
    ok = fail = 0
    for b in items:
        q = shlex.quote(b.package)
        cmd = f"pm uninstall -k --user 0 {q}" if b.method == "uninstall" else f"pm disable-user --user 0 {q}"
        try:
            out = adb.shell(cmd).strip()
        except AdbError as e:
            out = str(e)
        success = "Success" in out or "disabled" in out.lower()
        if success:
            ok += 1
            state["actions"].append({"package": b.package, "method": b.method, "time": int(time.time())})
            path.write_text(json.dumps(state, indent=2))  # save after each step
            log(f"  ✔ {b.package}")
        else:
            fail += 1
            log(f"  ✘ {b.package}: {out}")
    return ok, fail


def restore(adb: Adb, backup_dir: Path, props: dict[str, str], packages: list[str] | None = None,
            log=print) -> tuple[int, int]:
    path = _backup_path(backup_dir, props, adb.serial)
    state = load_backup(path)
    actions = state.get("actions", [])
    if packages:
        targets = list(packages)
    else:
        targets = list(dict.fromkeys(a["package"] for a in reversed(actions)))
    ok = fail = 0
    remaining = []
    for pkg in targets:
        q = shlex.quote(pkg)
        try:
            out1 = adb.shell(f"cmd package install-existing {q}").strip()
            out2 = adb.shell(f"pm enable --user 0 {q}").strip()
            good = "installed" in out1.lower() or "enabled" in out2.lower()
        except AdbError as e:
            good, out1 = False, str(e)
        if good:
            ok += 1
            log(f"  ✔ restaurado {pkg}")
        else:
            fail += 1
            remaining.append(pkg)
            log(f"  ✘ {pkg}: {out1}")
    restored = set(targets) - set(remaining)
    state["actions"] = [a for a in actions if a["package"] not in restored]
    if path.exists() or state["actions"]:
        backup_dir.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(state, indent=2))
    return ok, fail


# ---------------------------------------------------------------------------
# Tweaks & launcher
# ---------------------------------------------------------------------------
def run_tweaks(adb: Adb, profile: Profile, names: list[str], revert: bool = False, log=print) -> None:
    by_name = {t.name: t for t in profile.tweaks}
    for name in names:
        if name not in by_name:
            raise ValueError(f"Tweak desconocido '{name}'. Disponibles: {', '.join(by_name)}")
        tweak = by_name[name]
        cmds = tweak.revert if revert else tweak.apply
        log(f"• {name}: {'revertir' if revert else tweak.description}")
        for c in cmds:
            adb.shell(c, timeout=900)


def install_launcher(adb: Adb, apk: str, log=print) -> str:
    before = set(adb.installed_packages())
    log(adb.install(apk).strip())
    new = set(adb.installed_packages()) - before
    homes = adb.home_activities()
    candidates = [h for h in homes if h.split("/")[0] in new] or homes
    if not new:
        log("  (el paquete ya estaba instalado; se ha actualizado)")
    return set_home(adb, candidates[0].split("/")[0]) if new else candidates[0]


def set_home(adb: Adb, package: str) -> str:
    homes = [h for h in adb.home_activities() if h.split("/")[0] == package]
    if not homes:
        raise AdbError(f"{package} no tiene una actividad HOME; ¿es realmente un launcher?")
    adb.shell(f"cmd package set-home-activity {shlex.quote(homes[0])}")
    return homes[0]
