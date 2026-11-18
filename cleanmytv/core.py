"""Device-independent operations: scan, plan, clean, restore, tweaks, launcher."""

from __future__ import annotations

import shlex
import time
from dataclasses import dataclass
from pathlib import Path

from . import backup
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
            alternatives = [h for h in real_homes(adb, profile) if h.split("/")[0] not in removing]
            if not alternatives:
                raise PlanError(
                    "No hay otro launcher instalado. Instala uno primero con "
                    "`cleanmytv launcher install <apk>`, o te quedarías sin pantalla de inicio."
                )
    return selected


def clean(adb: Adb, items: list[Bloat], backup_path: Path, props: dict[str, str],
          identity: backup.DeviceIdentity, log=print) -> tuple[int, int]:
    state = backup.stamp(backup.load(backup_path), identity, props)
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
            backup.save(backup_path, state)  # save after each step
            log(f"  ✔ {b.package}")
        else:
            fail += 1
            log(f"  ✘ {b.package}: {out}")
    return ok, fail


def restore(adb: Adb, backup_path: Path, packages: list[str] | None = None, log=print) -> tuple[int, int]:
    state = backup.load(backup_path)
    actions = state["actions"]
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
    if Path(backup_path).exists() or state["actions"]:
        backup.save(backup_path, state)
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


def real_homes(adb: Adb, profile: Profile) -> list[str]:
    """HOME activities that are usable home screens (not setup/recovery/settings, spec 007)."""
    return [h for h in adb.home_activities() if not profile.is_fake_home(h.split("/")[0])]


@dataclass
class LauncherStatus:
    default: str | None          # activity Home opens now (None = couldn't read it)
    real: list[str]              # usable home screens installed
    fake: list[str]              # HOME activities that aren't launchers
    overrides: list[str]         # accessibility services of installed launchers (Home takeover)
    third_party: list[str]       # real home screens that aren't the stock launchers
    step: str                    # "install" | "set" | "done"
    recommended: object = None   # RecommendedLauncher to suggest when step == "install"


def launcher_status(adb: Adb, profile: Profile) -> LauncherStatus:
    """Read-only summary of the home screen setup (spec 008)."""
    homes = adb.home_activities()
    real = [h for h in homes if not profile.is_fake_home(h.split("/")[0])]
    fake = [h for h in homes if h not in real]
    stock = {b.package for b in profile.bloat if b.is_launcher}
    third = [h for h in real if h.split("/")[0] not in stock]
    third_pkgs = {h.split("/")[0] for h in third}
    real_pkgs = {h.split("/")[0] for h in real}
    overrides = [s for s in adb.accessibility_services() if s.split("/")[0] in real_pkgs]
    default = adb.default_home()
    if not third:
        step = "install"
    elif (default and default.split("/")[0] in third_pkgs) or any(
            s.split("/")[0] in third_pkgs for s in overrides):
        step = "done"
    else:
        step = "set"
    recommended = next(iter(profile.recommended_launchers), None) if step == "install" else None
    return LauncherStatus(default, real, fake, overrides, third, step, recommended)


def install_launcher(adb: Adb, apk: str, profile: Profile, log=print) -> str:
    before = set(adb.installed_packages())
    log(adb.install(apk).strip())
    new = set(adb.installed_packages()) - before
    if not new:
        log("  (el paquete ya estaba instalado; se ha actualizado, el launcher por defecto no cambia)")
        homes = real_homes(adb, profile)
        return homes[0] if homes else "(ninguno)"
    candidates = [h for h in real_homes(adb, profile) if h.split("/")[0] in new]
    if not candidates:
        raise PlanError(f"{', '.join(sorted(new))} se ha instalado pero no es un launcher; "
                        "el launcher por defecto no cambia.")
    return set_home(adb, candidates[0].split("/")[0], profile)


def set_home(adb: Adb, package: str, profile: Profile) -> str:
    if profile.is_fake_home(package):
        raise PlanError(f"{package} no es un launcher (es una pantalla de sistema); no se puede poner por defecto.")
    homes = [h for h in adb.home_activities() if h.split("/")[0] == package]
    if not homes:
        raise AdbError(f"{package} no tiene una actividad HOME; ¿es realmente un launcher?")
    adb.shell(f"cmd package set-home-activity {shlex.quote(homes[0])}")
    now = adb.default_home()
    if now is not None and now.split("/")[0] != package:
        # Google TV ignores set-home-activity and keeps its own launcher (seen on a MiTV-MOSR4).
        raise PlanError(
            f"El sistema no ha aceptado el cambio: el botón Home sigue abriendo {now}. "
            "En Google TV hay que activar en el propio launcher la opción de quedarse con el "
            "botón Home (permiso de accesibilidad, en la TV).")
    return homes[0]
