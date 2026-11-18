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
        self.apks = {}  # apk path -> (packages, home activities) for install()
        self.home = None  # activity set with set-home-activity
        self.a11y = []    # enabled accessibility services
        self.log = []

    def install(self, apk):
        packages, homes = self.apks[apk]
        self.system |= set(packages)
        self.user0 |= set(packages)
        self.homes += [h for h in homes if h not in self.homes]
        return "Success"

    def getprop(self, k):
        return self.props.get(k, "")

    def installed_packages(self):
        return set(self.user0)

    def all_packages(self):
        return set(self.system)

    def disabled_packages(self):
        return set(self.disabled)

    def default_home(self):
        homes = self.home_activities()
        if self.home and self.home in homes:
            return self.home
        return homes[0] if homes else None

    def accessibility_services(self):
        self.log.append("settings get secure enabled_accessibility_services")
        return list(self.a11y)

    def home_activities(self):
        return [h for h in self.homes if h.split("/")[0] in self.user0 - self.disabled]

    def shell(self, cmd, timeout=60):
        self.log.append(cmd)
        if cmd == "settings get secure android_id":
            return self.android_id + "\n"
        if cmd.startswith("cmd package set-home-activity "):
            self.home = cmd.split()[-1].strip("'")
            return ""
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


# Package set seen by `cleanmytv scan` on a real MiTV-MOSR4 (Google TV 11), 2026-11-18,
# plus the core packages the profiles protect.
MOSR4_PKGS = [
    "android", "com.android.systemui", "com.android.tv.settings", "com.google.android.gms",
    "com.google.android.apps.tv.launcherx", "com.google.android.tungsten.setupwraith",
    "com.google.android.apps.mediashell", "com.google.android.tv.remote.service",
    "com.android.location.fused",
    # known bloat present
    "com.android.printspooler", "com.google.android.feedback", "com.google.android.play.games",
    "com.google.android.videos", "com.mitv.gallery", "com.mitv.tvhome.michannel",
    "com.mitv.videoplayer", "com.amazon.amazonvideo.livingroom", "com.disney.disneyplus",
    "com.google.android.marvin.talkback", "com.google.android.youtube.tvmusic", "com.netflix.ninja",
    "com.spotify.tv.android", "com.xiaomi.mitv.smartshare", "com.google.android.katniss",
    "com.mitv.tvhome.atv",
    # Xiaomi packages that were not in the v0.1.0 profile
    "com.mitv.ABUpdateStatus", "com.mitv.livetv", "com.mitv.livetv.ci_mediatek",
    "com.mitv.overseaservice", "com.mitv.toolhouse", "com.mitv.tvhome.mitvplus",
    "com.mitv.tvhome.oemtab", "com.mitv.upgrader", "com.miui.tv.analytics",
    "com.xiaomi.android.tvsetup.partnercustomizer", "com.xiaomi.gtv.settings", "com.xiaomi.mimusic2",
    "com.xiaomi.mitv.manualhelp", "com.xiaomi.mitv.mediaexplorer", "com.xiaomi.mitv.scenemode",
    "com.xiaomi.mitv.tvmanager", "com.xiaomi.mitv.updateservice", "com.xiaomi.statistic",
    "com.xiaomi.tvqs.overseas", "com.xiaomi.wfdsinkhelperservice",
]


def make_mosr4():
    adb = FakeAdb(
        MOSR4_PKGS,
        props={"ro.product.manufacturer": "Xiaomi", "ro.product.brand": "Xiaomi",
               "ro.product.model": "MiTV-MOSR4", "ro.build.version.release": "11",
               "ro.serialno": "MOSR4SERIAL"},
        homes=["com.google.android.apps.tv.launcherx/.home.HomeActivity",
               "com.google.android.tungsten.setupwraith/.RecoveryActivity",
               "com.android.tv.settings/.system.FallbackHome"],
        serial="192.168.1.132:5555",
    )
    return adb, resolve(core.device_props(adb))
