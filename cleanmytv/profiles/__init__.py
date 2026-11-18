"""Profile registry. Add new brands to VENDOR_PROFILES."""

from __future__ import annotations

from .base import Bloat, Level, Profile, RecommendedLauncher, Tweak
from .generic import GenericAndroidTV
from .xiaomi import Xiaomi

VENDOR_PROFILES: dict[str, type[Profile]] = {
    "xiaomi": Xiaomi,
}


def resolve(props: dict[str, str], forced: str | None = None) -> Profile:
    """Return the generic profile merged with the matching (or forced) vendor profile."""
    profile: Profile = GenericAndroidTV()
    if forced:
        if forced == "generic":
            return profile
        if forced not in VENDOR_PROFILES:
            raise ValueError(f"Unknown profile '{forced}'. Available: generic, {', '.join(VENDOR_PROFILES)}")
        return profile.merged_with(VENDOR_PROFILES[forced]())
    for cls in VENDOR_PROFILES.values():
        vendor = cls()
        if vendor.matches(props):
            return profile.merged_with(vendor)
    return profile


__all__ = ["Bloat", "Level", "Profile", "RecommendedLauncher", "Tweak", "resolve", "VENDOR_PROFILES"]
