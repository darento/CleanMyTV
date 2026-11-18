"""Base types shared by every manufacturer profile.

To add a new brand, create `profiles/<brand>.py` with a `Profile` subclass and
register it in `profiles/__init__.py`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum


class Level(IntEnum):
    """How aggressive a removal is. `clean --level X` includes X and everything below."""

    SAFE = 1      # Pure bloat: ads, telemetry, promo apps. No visible functionality lost.
    MODERATE = 2  # Features some people use (screensaver, casting, preinstalled streaming apps).
    ADVANCED = 3  # Launchers, voice, updates. Only if you know what you are doing.


@dataclass(frozen=True)
class Bloat:
    package: str
    description: str
    level: Level = Level.SAFE
    # "disable"   = pm disable-user --user 0 (default; package and data stay, reversible)
    # "uninstall" = pm uninstall -k --user 0 (also reversible; only with a stated reason,
    #               community guides report broken features after uninstalling, spec 006)
    method: str = "disable"
    is_launcher: bool = False
    verified: bool = True  # False = taken from community reports, check it on your device
    source: str = ""       # where the entry comes from (see specs/006-*/research.md)


@dataclass(frozen=True)
class Tweak:
    name: str
    description: str
    apply: tuple[str, ...]
    revert: tuple[str, ...]


@dataclass(frozen=True)
class RecommendedLauncher:
    name: str
    package: str
    play_url: str
    reason: str


@dataclass
class Profile:
    name: str = "base"
    description: str = ""
    bloat: list[Bloat] = field(default_factory=list)
    # Package-name prefixes that belong to the vendor; `scan` lists unknown ones for review.
    vendor_prefixes: tuple[str, ...] = ()
    # Never touched, whatever the lists say.
    protected: tuple[str, ...] = ()
    # Packages that declare HOME but aren't usable home screens (setup, recovery, settings,
    # factory test). They never count as a replacement launcher (spec 007).
    fake_homes: tuple[str, ...] = ()
    # Light home screens to suggest, best first (spec 008). Installed by the user from Google Play.
    recommended_launchers: tuple[RecommendedLauncher, ...] = ()
    tweaks: list[Tweak] = field(default_factory=list)

    def matches(self, props: dict[str, str]) -> bool:  # pragma: no cover - overridden
        return False

    def merged_with(self, other: "Profile") -> "Profile":
        """Combine two profiles (e.g. generic Android TV + Xiaomi). `other` wins on conflicts."""
        by_pkg = {b.package: b for b in self.bloat}
        by_pkg.update({b.package: b for b in other.bloat})
        tweaks = {t.name: t for t in self.tweaks}
        tweaks.update({t.name: t for t in other.tweaks})
        return Profile(
            name=f"{self.name}+{other.name}",
            description=other.description or self.description,
            bloat=list(by_pkg.values()),
            vendor_prefixes=tuple(dict.fromkeys(self.vendor_prefixes + other.vendor_prefixes)),
            protected=tuple(dict.fromkeys(self.protected + other.protected)),
            fake_homes=tuple(dict.fromkeys(self.fake_homes + other.fake_homes)),
            recommended_launchers=other.recommended_launchers + tuple(
                r for r in self.recommended_launchers
                if r.package not in {o.package for o in other.recommended_launchers}),
            tweaks=list(tweaks.values()),
        )

    def is_protected(self, package: str) -> bool:
        return _matches(package, self.protected)

    def is_fake_home(self, package: str) -> bool:
        return _matches(package, self.fake_homes)


def _matches(package: str, names: tuple[str, ...]) -> bool:
    """Exact name, or prefix when the entry ends with a dot (e.g. `com.mediatek.`)."""
    return any(package == p or (p.endswith(".") and package.startswith(p)) for p in names)
