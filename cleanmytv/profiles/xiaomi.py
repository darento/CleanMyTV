"""Xiaomi Mi TV / Mi Box profile (PatchWall on Android TV, Google TV on newer models).

Package names vary between models and firmware. `verified=True` means the package was found on
a real device (MiTV-MOSR4, Google TV 11, `cleanmytv scan` on 2026-11-18); `verified=False`
entries come from community lists only. Every entry's `source` cites where it comes from:

- mosr4-scan         `cleanmytv scan` on a real MiTV-MOSR4
- cleanyourtv        https://cleanyourtv.com/models/xiaomi-mitv-mosr4/
- cleanyourtv-mooq0  https://github.com/Gathin23/cleanyourtv (examples/xiaomi-mitv-mooq0)
- alpefe             https://github.com/AlPeFe/xiaomi-tv-debloat
- rc0j               https://github.com/rc0j/xiaomi-smarttv-debloat
- ramxcorp           https://github.com/RamXcorp/mi-tv-limpieza
- tvdebloat          https://tvdebloat.com/devices/xiaomi-mitv-axso0/
- v0.1.0             CleanMyTV's first list, from older community reports

Details and levels: specs/006-xiaomi-community-profile/research.md. Unknown `com.mitv.*` /
`com.xiaomi.*` packages are listed by `scan` so they can be reviewed and added here.
"""

from .base import Bloat, Level, Profile

S, M, A = Level.SAFE, Level.MODERATE, Level.ADVANCED
SEC = " (dejarás de recibir actualizaciones del sistema y parches de seguridad)"

BLOAT = [
    # --- Telemetry -----------------------------------------------------------------------
    Bloat("com.miui.tv.analytics", "Telemetría Mi TV", S,
          source="mosr4-scan, cleanyourtv, alpefe, rc0j, ramxcorp, tvdebloat"),
    Bloat("com.xiaomi.statistic", "Estadísticas de uso Xiaomi (telemetría)", S,
          source="mosr4-scan, cleanyourtv, alpefe, tvdebloat"),
    Bloat("com.xiaomi.tvqs.overseas", "Servicio de calidad de TV (telemetría)", S,
          source="mosr4-scan, cleanyourtv, cleanyourtv-mooq0"),
    Bloat("com.miui.analytics", "Telemetría MIUI", S, verified=False, source="v0.1.0"),
    Bloat("com.xiaomi.mitv.analytics", "Telemetría Mi TV (variante antigua)", S, verified=False,
          source="v0.1.0"),
    # --- Ads, promo, useless apps ----------------------------------------------------------
    Bloat("com.mitv.tvhome.michannel", "Mi Channel / canales promocionados", S,
          source="mosr4-scan, cleanyourtv, rc0j, ramxcorp"),
    Bloat("com.mitv.toolhouse", "Caja de herramientas Xiaomi", S, source="mosr4-scan, cleanyourtv"),
    Bloat("com.xiaomi.mitv.tvmanager", "TV Manager (limpiador de Xiaomi)", S,
          source="mosr4-scan, cleanyourtv, alpefe, tvdebloat"),
    Bloat("com.xiaomi.mitv.manualhelp", "Manual de usuario", S, source="mosr4-scan, cleanyourtv"),
    Bloat("com.xiaomi.mimusic2", "Mi Music", S, source="mosr4-scan, cleanyourtv, alpefe, rc0j, tvdebloat"),
    Bloat("com.mitv.videoplayer", "Reproductor de vídeo Mi", S, source="mosr4-scan, cleanyourtv, rc0j"),
    Bloat("com.mitv.gallery", "Galería Mi", S, source="mosr4-scan, cleanyourtv, alpefe, rc0j"),
    Bloat("com.xiaomi.mitv.payment", "Pagos Xiaomi", S, verified=False, source="v0.1.0"),
    Bloat("com.xiaomi.mitv.advertise", "Servicio de anuncios Xiaomi", S, verified=False, source="v0.1.0"),
    Bloat("com.xiaomi.mitv.appstore", "Tienda de apps Xiaomi", S, verified=False, source="v0.1.0"),
    # --- Features some people use ----------------------------------------------------------
    Bloat("com.mitv.tvhome.mitvplus", "Mi TV+ (canales gratis con anuncios en PatchWall)", M,
          source="mosr4-scan, alpefe, rc0j, tvdebloat"),
    Bloat("com.mitv.tvhome.oemtab", "Pestaña de contenido Xiaomi en la pantalla de inicio", M,
          source="mosr4-scan, cleanyourtv"),
    Bloat("com.xiaomi.mitv.smartshare", "Compartir contenido Xiaomi", M,
          source="mosr4-scan, cleanyourtv, rc0j, tvdebloat"),
    Bloat("com.xiaomi.wfdsinkhelperservice", "Recibir pantalla por Miracast", M,
          source="mosr4-scan, cleanyourtv, tvdebloat"),
    Bloat("com.mitv.screensaver", "Salvapantallas Xiaomi", M, verified=False, source="v0.1.0"),
    Bloat("com.mitv.milinkservice", "Mi Cast / MiLink (enviar pantalla desde móvil Xiaomi)", M,
          verified=False, source="v0.1.0, ramxcorp, tvdebloat"),
    # --- Advanced: updates and launchers ---------------------------------------------------
    Bloat("com.xiaomi.mitv.updateservice", "Servicio de actualizaciones" + SEC, A,
          source="mosr4-scan, cleanyourtv, alpefe, ramxcorp, tvdebloat"),
    Bloat("com.mitv.upgrader", "Actualizador del sistema" + SEC, A, source="mosr4-scan, cleanyourtv"),
    Bloat("com.mitv.ABUpdateStatus", "Estado de actualizaciones A/B" + SEC, A,
          source="mosr4-scan, cleanyourtv"),
    Bloat("com.xiaomi.mitv.upgrade", "Actualizaciones OTA (variante antigua)" + SEC, A, verified=False,
          source="v0.1.0"),
    Bloat("com.mitv.tvhome.atv", "PatchWall (launcher Xiaomi, el principal culpable de la lentitud)", A,
          is_launcher=True, source="mosr4-scan, cleanyourtv, alpefe, rc0j, ramxcorp"),
    Bloat("com.mitv.tvhome", "PatchWall (variante antigua)", A, is_launcher=True, verified=False,
          source="v0.1.0"),
]

PROTECTED = (
    # TV input / tuner / picture settings: removing these can break HDMI or the tuner.
    "com.xiaomi.mitv.tvplayer",
    "com.mitv.tvplayer",
    "com.xiaomi.mitv.settings",
    "com.mitv.settings",
    "com.xiaomi.gtv.settings",           # Xiaomi settings on Google TV models
    "com.mitv.livetv",                   # live TV, inputs
    "com.mitv.livetv.",                  # e.g. com.mitv.livetv.ci_mediatek (CI module)
    "com.droidlogic.",
    "com.mediatek.",
    "com.amlogic.",
    # Reported by community guides as breaking the TV when removed (spec 006).
    "com.xiaomi.android.tvsetup.partnercustomizer",  # Bluetooth remote pairing
    "com.mitv.overseaservice",                       # holds the Netflix key
    "mitv.service",                                  # core Xiaomi TV service
)


class Xiaomi(Profile):
    def __init__(self):
        super().__init__(
            name="xiaomi",
            description="Xiaomi Mi TV / Mi Box (PatchWall o Google TV)",
            bloat=list(BLOAT),
            vendor_prefixes=("com.mitv.", "com.xiaomi.", "com.miui."),
            protected=PROTECTED,
            fake_homes=("com.duokan.factorytest",),  # factory test app declares HOME (cleanyourtv-mooq0)
            tweaks=[],
        )

    def matches(self, props: dict[str, str]) -> bool:
        blob = " ".join(
            props.get(k, "") for k in ("ro.product.manufacturer", "ro.product.brand", "ro.product.model")
        ).lower()
        return any(word in blob for word in ("xiaomi", "mitv", "mibox", "mi box"))
