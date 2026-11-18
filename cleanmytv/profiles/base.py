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
    # "uninstall" = pm uninstall -k --user 0 (hidden, reversible, frees RAM/CPU)
    # "disable"   = pm disable-user (softer; use for things that may misbehave when missing)
    method: str = "uninstall"
    is_launcher: bool = False
    verified: bool = True  # False = taken from community reports, check it on your device


@dataclass(frozen=True)
class Tweak:
    name: str
    description: str
    apply: tuple[str, ...]
    revert: tuple[str, ...]


@dataclass
class Profile:
    name: str = "base"
    description: str = ""
    bloat: list[Bloat] = field(default_factory=list)
    # Package-name prefixes that belong to the vendor; `scan` lists unknown ones for review.
    vendor_prefixes: tuple[str, ...] = ()
    # Never touched, whatever the lists say.
    protected: tuple[str, ...] = ()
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
            tweaks=list(tweaks.values()),
        )

    def is_protected(self, package: str) -> bool:
        return any(package == p or (p.endswith(".") and package.startswith(p)) for p in self.protected)
