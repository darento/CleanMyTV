"""Shared test helpers: a fake device that needs no TV or adb binary."""

from cleanmytv import core
from cleanmytv.profiles import resolve


class FakeAdb:
    """Simulates the parts of `pm` / `cmd package` / `settings` that CleanMyTV uses."""

    def __init__(self, packages, props=None, homes=None, serial="192.168.1.50:5555", android_id=""):
        self.serial = serial
        self.system = set(packages)
        self.user0 = set(packages)
        self.disabled = set()
        self.props = props or {
            "ro.product.manufacturer": "Xiaomi",
            "ro.product.model": "MiTV-AXFR0",
            "ro.serialno": "SER123",
        }
        self.android_id = android_id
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
        if cmd == "settings get secure android_id":
            return self.android_id + "\n"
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


def make(**kwargs):
    adb = FakeAdb(PKGS, homes=["com.mitv.tvhome.atv/.MainActivity"], **kwargs)
    return adb, resolve(core.device_props(adb))
