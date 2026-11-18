"""Generic Android TV / Google TV profile. Applied to every device, vendor profiles add on top."""

from .base import Bloat, Level, Profile, RecommendedLauncher, Tweak

S, M, A = Level.SAFE, Level.MODERATE, Level.ADVANCED

BLOAT = [
    # --- Google extras -----------------------------------------------------
    Bloat("com.google.android.leanbacklauncher.recommendations", "Recomendaciones del launcher clásico", S),
    Bloat("com.google.android.tvrecommendations", "Servicio de recomendaciones/anuncios en la home", S),
    Bloat("com.google.android.feedback", "Envío de feedback a Google", S),
    Bloat("com.google.android.play.games", "Google Play Juegos", S),
    # On Google TV this app feeds the home screen (library, recommendations): moderate (spec 006).
    Bloat("com.google.android.videos", "App Google TV / Play Películas (en Google TV alimenta la pantalla de inicio)", M),
    Bloat("com.google.android.youtube.tvmusic", "YouTube Music", M),
    Bloat("com.android.printspooler", "Cola de impresión (inútil en una TV)", S),
    Bloat("com.google.android.marvin.talkback", "TalkBack (accesibilidad)", M),
    Bloat("com.google.android.backdrop", "Salvapantallas Ambient / fondo de Google", M),
    Bloat("com.google.android.speech.pumpkin", "Reconocimiento de voz offline", M),
    Bloat("com.google.android.katniss", "Búsqueda por voz / Asistente de Google (rompe el micro del mando)", A),
    # --- Preinstalled streaming apps (only if you don't use them) -----------
    Bloat("com.netflix.ninja", "Netflix preinstalado", M),
    Bloat("com.amazon.amazonvideo.livingroom", "Prime Video preinstalado", M),
    Bloat("com.disney.disneyplus", "Disney+ preinstalado", M),
    Bloat("com.spotify.tv.android", "Spotify preinstalado", M),
    # --- Stock launchers (only with an alternative launcher installed) ------
    Bloat("com.google.android.tvlauncher", "Launcher Android TV de stock", A, is_launcher=True),
    Bloat("com.google.android.apps.tv.launcherx", "Launcher Google TV (con anuncios)", A, is_launcher=True),
]

PROTECTED = (
    "android",
    "com.android.systemui",
    "com.android.settings",
    "com.android.tv.settings",
    "com.android.shell",
    "com.android.vending",
    "com.android.packageinstaller",
    "com.google.android.packageinstaller",
    "com.google.android.gms",
    "com.google.android.gsf",
    "com.google.android.tungsten.setupwraith",
    "com.google.android.leanback.ime",
    "com.google.android.inputmethod.",
    "com.android.inputmethod.",
    "com.android.providers.",
    "com.android.bluetooth",
    "com.android.networkstack",
    "com.android.wifi.",
    "com.android.permissioncontroller",
    "com.google.android.permissioncontroller",
    # Reported by community guides as breaking the TV when removed (spec 006).
    "com.google.android.tv.remote.service",  # remote control
    "com.android.location.fused",            # boot loop if disabled
    "com.google.android.apps.mediashell",    # Chromecast built-in
)

TWEAKS = [
    Tweak(
        "animations",
        "Reduce las animaciones a 0.5x (la UI se siente mucho más ágil)",
        apply=(
            "settings put global window_animation_scale 0.5",
            "settings put global transition_animation_scale 0.5",
            "settings put global animator_duration_scale 0.5",
        ),
        revert=(
            "settings put global window_animation_scale 1",
            "settings put global transition_animation_scale 1",
            "settings put global animator_duration_scale 1",
        ),
    ),
    Tweak(
        "trim-cache",
        "Vacía la caché de todas las apps",
        apply=("pm trim-caches 999G",),
        revert=(),
    ),
    Tweak(
        "optimize",
        "Recompila las apps (dexopt) tras la limpieza; tarda unos minutos",
        apply=("cmd package bg-dexopt-job",),
        revert=(),
    ),
]


LAUNCHERS = (
    RecommendedLauncher(
        "Projectivy Launcher", "com.spocky.projengmenu",
        "https://play.google.com/store/apps/details?id=com.spocky.projengmenu",
        "gratis, sin anuncios, mantenida y pensada para Google TV"),
    RecommendedLauncher(
        "FLauncher", "me.efesser.flauncher",
        "https://play.google.com/store/apps/details?id=me.efesser.flauncher",
        "mínima y de código abierto, pero sin actualizaciones recientes"),
)


class GenericAndroidTV(Profile):
    def __init__(self):
        super().__init__(
            name="android-tv",
            description="Android TV / Google TV genérico",
            bloat=list(BLOAT),
            vendor_prefixes=(),
            protected=PROTECTED,
            fake_homes=("com.android.tv.settings", "com.android.settings",
                        "com.google.android.tungsten.setupwraith"),
            tweaks=list(TWEAKS),
            recommended_launchers=LAUNCHERS,
        )

    def matches(self, props: dict[str, str]) -> bool:
        return True
