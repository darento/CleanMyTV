# CleanMyTV

Limpia el bloatware (anuncios, telemetría, apps promocionadas) de Smart TVs Android/Google TV
y deja una capa limpia y rápida. Funciona por **ADB en red** desde un ordenador, sin root.

- **Genérico + perfiles por marca**: `profiles/generic.py` sirve para cualquier Android TV;
  cada fabricante tiene su módulo (`profiles/xiaomi.py`) que se detecta automáticamente.
- **Seguro**: `clean` es una simulación hasta que añades `--apply`; las apps se ocultan para el
  usuario (`pm disable-user --user 0`, como hacen las guías de la comunidad) sin borrarse del sistema, así que todo se puede deshacer
  con `restore`. Los paquetes críticos (ajustes, entradas HDMI, sintonizador, Play Services)
  están protegidos.

## 1. Preparar la TV (Xiaomi)

1. *Ajustes → Preferencias del dispositivo → Información* → pulsa 7 veces en **Compilación**.
2. *Preferencias del dispositivo → Opciones de desarrollador* → activa **Depuración USB**
   (en algunos modelos también **Depuración por red/ADB inalámbrico**).
3. Apunta la IP de la TV: *Ajustes → Red e Internet → tu red*.

## 2. Preparar el ordenador

- Instala [Android platform-tools](https://developer.android.com/tools/releases/platform-tools) (`adb`).
- Python 3.9 o superior. Instala la herramienta con `pip install .` o ejecútala con `python -m cleanmytv`.

## 3. Uso

```bash
cleanmytv connect 192.168.1.50         # acepta el aviso que sale en la TV
cleanmytv scan                         # qué bloatware hay y qué paquetes Xiaomi no están catalogados
cleanmytv clean                        # simulación, nivel "safe"
cleanmytv clean --apply                # ejecutar
cleanmytv clean --level moderate --exclude com.netflix.ninja --apply
cleanmytv tweak animations trim-cache optimize
adb reboot
```

Niveles:

| Nivel | Qué quita |
|---|---|
| `safe` | Anuncios, telemetría, apps promocionales. No pierdes nada que uses. |
| `moderate` | Salvapantallas, Mi Cast, apps de streaming preinstaladas, TalkBack. |
| `advanced` | Launcher de stock, OTA, búsqueda por voz. Solo si sabes lo que haces. |

### Capa limpia: una pantalla de inicio ligera

La pantalla de inicio de serie (Google TV o PatchWall) es lo que más ralentiza la TV y la que
muestra anuncios. `cleanmytv launcher status` te dice cómo la tienes y cuál es el siguiente paso.

**Google TV (Xiaomi recientes y la mayoría de TVs actuales)**: se recomienda
[Projectivy Launcher](https://play.google.com/store/apps/details?id=com.spocky.projengmenu)
(gratis, sin anuncios). La pantalla de Google TV no se quita, así que volver atrás es inmediato.

1. En la TV, instala **Projectivy Launcher** desde Google Play. Durante la configuración puedes
   rechazar los permisos de canales y notificaciones; no hacen falta.
2. Google TV no deja cambiar la pantalla de inicio por defecto (`launcher set` lo intenta y te
   avisa si el sistema lo ignora). En Projectivy, ve a sus ajustes y activa **Reemplazar el
   launcher actual**.
3. Activa su permiso en **Ajustes > Sistema > Accesibilidad > Projectivy Launcher**. Projectivy
   dice que solo lo usa para el botón Home y el mando. Esto lo tienes que aceptar tú en la TV.
4. Comprueba que el botón Home abre Projectivy:

   ```bash
   cleanmytv launcher status
   ```

5. Para volver a Google TV: desactiva ese permiso de accesibilidad o la opción de reemplazar el
   launcher. La pantalla de Google TV sigue instalada.

**Android TV clásico con PatchWall**: instala un launcher ligero y después desactiva el de serie:

```bash
cleanmytv launcher install flauncher.apk
cleanmytv clean --level advanced --replace-launcher --apply
```

La herramienta se niega a quitar el launcher de serie si no hay otro de verdad instalado (las
pantallas de configuración o recuperación no cuentan), para que no te quedes sin pantalla de
inicio.

### Deshacer

```bash
cleanmytv restore                      # todo lo que se eliminó
cleanmytv restore com.mitv.screensaver # solo un paquete
cleanmytv tweak animations --revert
```

Lo eliminado se guarda en `backups/<modelo>-<id>.json`, donde `<id>` sale del número de serie de la
TV, así que el backup sigue sirviendo aunque la TV cambie de IP. Los backups de la v0.1.0
(`<modelo>-<ip>.json`) se migran solos y el archivo viejo se conserva como `.json.migrated`. Si hay
varios backups antiguos del mismo modelo, elige uno:

```bash
cleanmytv restore --backup-file backups/MiTV-AXFR0-192.168.1.50_5555.json
```

Un restablecimiento de fábrica también lo devuelve todo.

## Añadir una marca nueva

1. Crea `cleanmytv/profiles/<marca>.py` con una subclase de `Profile` (copia `xiaomi.py`):
   lista de `Bloat`, prefijos de paquetes del fabricante, paquetes protegidos y `matches()`.
2. Regístrala en `VENDOR_PROFILES` en `cleanmytv/profiles/__init__.py`.
3. `python -m pytest`.

> Los nombres de paquete de Xiaomi cambian entre modelos y firmwares. Los marcados como
> `verified=False` vienen de listas de la comunidad: haz `scan` primero y comprueba.
