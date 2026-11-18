"""Thin wrapper around the `adb` binary."""

from __future__ import annotations

import shlex
import shutil
import subprocess


class AdbError(RuntimeError):
    pass


class Adb:
    """Runs commands against one device (identified by its serial, e.g. 192.168.1.50:5555)."""

    def __init__(self, serial: str | None = None, binary: str = "adb"):
        self.serial = serial
        self.binary = binary

    # -- low level ---------------------------------------------------------
    def _run(self, args: list[str], timeout: int = 60) -> str:
        if shutil.which(self.binary) is None:
            raise AdbError(
                f"'{self.binary}' not found. Install Android platform-tools: "
                "https://developer.android.com/tools/releases/platform-tools"
            )
        cmd = [self.binary]
        if self.serial:
            cmd += ["-s", self.serial]
        cmd += args
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        if proc.returncode != 0:
            raise AdbError((proc.stderr or proc.stdout).strip() or f"adb failed: {cmd}")
        return proc.stdout

    def connect(self, host: str) -> str:
        if ":" not in host:
            host = f"{host}:5555"
        out = self._run(["connect", host], timeout=20)
        if "connected" not in out or "unable" in out or "failed" in out:
            raise AdbError(out.strip())
        self.serial = host
        return out.strip()

    def shell(self, command: str, timeout: int = 60) -> str:
        return self._run(["shell", command], timeout=timeout)

    def install(self, apk_path: str) -> str:
        return self._run(["install", "-r", apk_path], timeout=300)

    # -- helpers -----------------------------------------------------------
    def getprop(self, name: str) -> str:
        return self.shell(f"getprop {shlex.quote(name)}").strip()

    def _packages(self, flags: str = "") -> set[str]:
        out = self.shell(f"pm list packages {flags}".strip())
        return {line.split(":", 1)[1].strip() for line in out.splitlines() if line.startswith("package:")}

    def installed_packages(self) -> set[str]:
        """Packages installed for user 0 (what the user actually sees)."""
        return self._packages("--user 0")

    def all_packages(self) -> set[str]:
        """Includes packages removed for user 0 but still on the system partition."""
        return self._packages("-u")

    def disabled_packages(self) -> set[str]:
        return self._packages("-d")

    def default_home(self) -> str | None:
        """The activity Home currently opens, or None if it can't be read."""
        try:
            out = self.shell(
                "cmd package resolve-activity --brief -a android.intent.action.MAIN "
                "-c android.intent.category.HOME"
            )
        except AdbError:
            return None
        lines = [l.strip() for l in out.splitlines() if "/" in l and not l.strip().startswith("priority")]
        return lines[-1] if lines else None

    def accessibility_services(self) -> list[str]:
        """Enabled accessibility services (read-only)."""
        out = self.shell("settings get secure enabled_accessibility_services").strip()
        return [] if out in ("", "null") else [s for s in out.split(":") if s]

    def home_activities(self) -> list[str]:
        out = self.shell(
            "cmd package query-activities --brief -a android.intent.action.MAIN "
            "-c android.intent.category.HOME"
        )
        return [l.strip() for l in out.splitlines() if "/" in l and not l.strip().startswith("priority")]
