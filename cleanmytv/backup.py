"""Backup files: one per TV, named after a stable device identifier (spec 005).

v0.1.0 named backups after the model and adb serial (ip:port), so they were lost when the TV
got a new IP. Now the name comes from `ro.serialno` (or `android_id`), and old files are
merged in and kept renamed as `*.json.migrated`.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path

from .adb import AdbError

FORMAT = 2
PLACEHOLDERS = {"", "unknown", "null", "0123456789abcdef"}


class BackupError(RuntimeError):
    pass


@dataclass(frozen=True)
class DeviceIdentity:
    model: str
    source: str | None   # "serialno", "android_id" or None (no stable identity)
    id_hash: str | None  # first 12 hex chars of sha256("<source>:<value>")

    @property
    def stable(self) -> bool:
        return self.id_hash is not None


def _valid(value: str) -> bool:
    v = value.strip()
    return v.lower() not in PLACEHOLDERS and set(v) != {"0"}


def identify(adb, props: dict[str, str]) -> DeviceIdentity:
    model = props.get("ro.product.model", "")
    candidates = [("serialno", lambda: adb.getprop("ro.serialno")),
                  ("android_id", lambda: adb.shell("settings get secure android_id"))]
    for source, read in candidates:
        try:
            value = read().strip()
        except AdbError:
            continue
        if _valid(value):
            digest = hashlib.sha256(f"{source}:{value}".encode()).hexdigest()[:12]
            return DeviceIdentity(model, source, digest)
    return DeviceIdentity(model, None, None)


def _sanitize(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", name)


def legacy_name(model: str, adb_serial: str | None) -> str:
    """File name used by v0.1.0 (model + adb serial)."""
    return _sanitize("-".join(filter(None, [model, adb_serial])) or "device") + ".json"


def backup_name(identity: DeviceIdentity, adb_serial: str | None) -> str:
    if not identity.stable:
        return legacy_name(identity.model, adb_serial)
    return _sanitize("-".join(filter(None, [identity.model, identity.id_hash]))) + ".json"


def load(path: Path) -> dict:
    path = Path(path)
    if not path.exists():
        return {"actions": []}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("actions", []), list):
            raise ValueError("formato inesperado")
    except ValueError as e:
        raise BackupError(f"No se puede leer el backup {path}: {e}") from None
    data.setdefault("actions", [])
    return data


def stamp(state: dict, identity: DeviceIdentity, props: dict[str, str] | None = None) -> dict:
    """Fill the format-2 fields of a backup state in place."""
    state["format"] = FORMAT
    state["device_id"] = identity.id_hash
    state["id_source"] = identity.source
    if props:
        state["device"] = props
    state.setdefault("actions", [])
    state.setdefault("migrated_from", [])
    return state


def save(path: Path, state: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")


def _legacy_candidates(backup_dir: Path, model: str, target: Path) -> list[Path]:
    found = []
    for p in sorted(backup_dir.glob("*.json")):
        if p == target:
            continue
        data = load(p)
        if "device_id" not in data and data.get("device", {}).get("ro.product.model", "") == model:
            found.append(p)
    return found


def _merge_actions(older: list[dict], newer: list[dict]) -> list[dict]:
    """Old entries first; drop exact (package, method) duplicates, keeping the latest one."""
    seen, merged = set(), []
    for a in reversed(older + newer):
        key = (a.get("package"), a.get("method"))
        if key not in seen:
            seen.add(key)
            merged.append(a)
    return list(reversed(merged))


def _migrate(target: Path, legacy: Path, identity: DeviceIdentity, log) -> None:
    old = load(legacy)
    state = load(target)
    state["actions"] = _merge_actions(old["actions"], state["actions"])
    stamp(state, identity, state.get("device") or old.get("device"))
    state["migrated_from"].append(legacy.name)
    save(target, state)  # write the new file first, then rename the old one
    dest = legacy.with_name(legacy.name + ".migrated")
    n = 1
    while dest.exists():
        dest = legacy.with_name(f"{legacy.name}.migrated{n}")
        n += 1
    legacy.rename(dest)
    log(f"Backup antiguo migrado: {legacy.name} → {target.name}")


def locate(backup_dir, identity: DeviceIdentity, adb_serial: str | None,
           explicit=None, log=print) -> Path:
    """Return the backup file for this TV, migrating a v0.1.0 backup if there is one."""
    if explicit:
        p = Path(explicit)
        if not p.is_file():
            raise BackupError(f"No existe el backup {p}")
        return p
    backup_dir = Path(backup_dir)
    if not identity.stable:
        log(f"Aviso: la TV no da un identificador estable; el backup queda ligado a {adb_serial}.")
        return backup_dir / legacy_name(identity.model, adb_serial)

    target = backup_dir / backup_name(identity, adb_serial)
    if not backup_dir.is_dir():
        return target
    candidates = _legacy_candidates(backup_dir, identity.model, target)
    exact = backup_dir / legacy_name(identity.model, adb_serial)
    if exact in candidates:
        chosen = exact
    elif len(candidates) == 1:
        chosen = candidates[0]
    elif candidates:
        names = ", ".join(p.name for p in candidates)
        raise BackupError(f"Hay varios backups antiguos para {identity.model}: {names}. "
                          "Elige uno con --backup-file.")
    else:
        return target
    _migrate(target, chosen, identity, log)
    return target
