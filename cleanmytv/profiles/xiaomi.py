"""Xiaomi Mi TV / Mi Box (PatchWall) profile.

Package names vary between models and firmware. Entries marked `verified=False`
come from community debloat lists: run `cleanmytv scan` first and check what your
TV actually has. Unknown `com.mitv.*` / `com.xiaomi.*` packages are listed by `scan`
so they can be reviewed and added here.
"""

from .base import Bloat, Level, Profile

S, M, A = Level.SAFE, Level.MODERATE, Level.ADVANCED

BLOAT = [
    # --- Ads, telemetry, promo ----------------------------------------------
    Bloat("com.xiaomi.mitv.payment", "Pagos Xiaomi", S, verified=False),
    Bloat("com.xiaomi.mitv.advertise", "Servicio de anuncios Xiaomi", S, verified=False),
    Bloat("com.miui.analytics", "Telemetría MIUI", S, verified=False),
    Bloat("com.xiaomi.mitv.analytics", "Telemetría Mi TV", S, verified=False),
    Bloat("com.mitv.videoplayer", "Reproductor de vídeo Mi", S, verified=False),
    Bloat("com.mitv.gallery", "Galería Mi", S, verified=False),
    Bloat("com.xiaomi.mitv.appstore", "Tienda de apps Xiaomi", S, verified=False),
    Bloat("com.mitv.tvhome.michannel", "Mi Channel / canales promocionados", S, verified=False),
    # --- Features some people use ------------------------------------------
    Bloat("com.mitv.screensaver", "Salvapantallas Xiaomi", M, verified=False),
    Bloat("com.mitv.milinkservice", "Mi Cast / MiLink (enviar pantalla desde móvil Xiaomi)", M, verified=False),
    Bloat("com.xiaomi.mitv.smartshare", "Compartir contenido Xiaomi", M, verified=False),
    # --- Advanced ------------------------------------------------------------
    Bloat("com.xiaomi.mitv.upgrade", "Actualizaciones OTA del sistema (dejarás de recibir updates)", A,
          method="disable", verified=False),
    Bloat("com.mitv.tvhome.atv", "PatchWall (launcher Xiaomi, el principal culpable de la lentitud)", A,
          method="disable", is_launcher=True, verified=False),
    Bloat("com.mitv.tvhome", "PatchWall (variante antigua)", A,
          method="disable", is_launcher=True, verified=False),
]

PROTECTED = (
    # TV input / tuner / picture settings: removing these can break HDMI or the tuner.
    "com.xiaomi.mitv.tvplayer",
    "com.mitv.tvplayer",
    "com.xiaomi.mitv.settings",
    "com.mitv.settings",
    "com.droidlogic.",
    "com.mediatek.",
    "com.amlogic.",
)


class Xiaomi(Profile):
    def __init__(self):
        super().__init__(
            name="xiaomi",
            description="Xiaomi Mi TV / Mi Box con PatchWall",
            bloat=list(BLOAT),
            vendor_prefixes=("com.mitv.", "com.xiaomi.", "com.miui."),
            protected=PROTECTED,
            tweaks=[],
        )

    def matches(self, props: dict[str, str]) -> bool:
        blob = " ".join(
            props.get(k, "") for k in ("ro.product.manufacturer", "ro.product.brand", "ro.product.model")
        ).lower()
        return any(word in blob for word in ("xiaomi", "mitv", "mibox", "mi box"))
