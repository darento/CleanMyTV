"""Command line interface: `python -m cleanmytv <command>`."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import backup, core
from .adb import Adb, AdbError
from .profiles import Level, resolve

LEVELS = {"safe": Level.SAFE, "moderate": Level.MODERATE, "advanced": Level.ADVANCED}
LEVEL_NAMES = {v: k for k, v in LEVELS.items()}


def _device(args) -> tuple[Adb, dict, object]:
    adb = Adb(args.serial)
    if args.host:
        print(adb.connect(args.host))
    props = core.device_props(adb)
    profile = resolve(props, args.profile)
    print(f"Dispositivo: {props.get('ro.product.manufacturer')} {props.get('ro.product.model')} "
          f"(Android {props.get('ro.build.version.release')}) · perfil: {profile.name}\n")
    return adb, props, profile


def cmd_connect(args):
    adb = Adb()
    print(adb.connect(args.target))
    print("Si en la TV aparece un aviso de depuración USB/red, acéptalo y vuelve a ejecutar el comando.")


def cmd_scan(args):
    adb, _, profile = _device(args)
    res = core.scan(adb, profile)
    print("Bloatware conocido instalado:")
    for b in sorted(res.present, key=lambda b: (b.level, b.package)):
        flag = "" if b.verified else "  (sin verificar)"
        print(f"  [{LEVEL_NAMES[b.level]:8}] {b.package:55} {b.description}{flag}")
    if not res.present:
        print("  (nada)")
    if res.already_removed:
        print("\nYa eliminado/desactivado:")
        for b in res.already_removed:
            print(f"  {b.package}")
    if res.unknown_vendor:
        print("\nPaquetes del fabricante no catalogados (revísalos; puedes añadirlos con --include):")
        for p in res.unknown_vendor:
            print(f"  {p}")


def cmd_clean(args):
    adb, props, profile = _device(args)
    items = core.plan(adb, profile, LEVELS[args.level], args.include, args.exclude, args.replace_launcher)
    if not items:
        print("Nada que limpiar en este nivel.")
        return
    print(f"Plan (nivel {args.level}):")
    for b in items:
        print(f"  - {b.package:55} [{b.method}] {b.description}")
    if not args.apply:
        print("\nSimulación. Añade --apply para ejecutarlo. Todo es reversible con `cleanmytv restore`.")
        return
    print()
    identity = backup.identify(adb, props)
    path = backup.locate(args.backup_dir, identity, adb.serial)
    ok, fail = core.clean(adb, items, path, props, identity)
    print(f"\nHecho: {ok} eliminados, {fail} errores. Reinicia la TV (`adb reboot`) para notar el cambio.")


def cmd_restore(args):
    adb, props, _ = _device(args)
    path = backup.locate(args.backup_dir, backup.identify(adb, props), adb.serial, explicit=args.backup_file)
    ok, fail = core.restore(adb, path, args.packages or None)
    print(f"\nRestaurados {ok}, errores {fail}.")


def cmd_tweak(args):
    adb, _, profile = _device(args)
    if args.list or not args.names:
        for t in profile.tweaks:
            print(f"  {t.name:12} {t.description}")
        return
    core.run_tweaks(adb, profile, args.names, revert=args.revert)


def cmd_launcher(args):
    adb, _, profile = _device(args)
    if args.action == "status":
        _print_launcher_status(core.launcher_status(adb, profile))
    elif args.action == "list":
        for h in adb.home_activities():
            mark = "  (no es un launcher)" if profile.is_fake_home(h.split("/")[0]) else ""
            print(f"  {h}{mark}")
    elif args.action == "install":
        print("Launcher por defecto:", core.install_launcher(adb, args.value, profile))
    elif args.action == "set":
        print("Launcher por defecto:", core.set_home(adb, args.value, profile))


def _print_launcher_status(st) -> None:
    taken = [s.split("/")[0] for s in st.overrides]
    note = f"  (pero {taken[0]} se queda con el botón Home)" if taken else ""
    print(f"Pantalla de inicio por defecto del sistema: {st.default or '(no se ha podido leer)'}{note}")
    print("Pantallas que responden al botón Home:")
    for h in st.real:
        print(f"  {h}")
    for h in st.fake:
        print(f"  {h}  (no es un launcher)")
    if st.overrides:
        print("Launchers que se quedan con el botón Home (accesibilidad):")
        for s in st.overrides:
            print(f"  {s}")
        if len(st.overrides) > 1:
            print("  Aviso: hay más de uno activo y el botón Home puede fallar; deja solo uno.")
    print()
    if st.step == "install":
        r = st.recommended
        print("Siguiente paso: instala una pantalla de inicio ligera desde Google Play en la propia TV.")
        if r:
            print(f"  Recomendada: {r.name} ({r.reason})")
            print(f'  Búscala en Google Play como "{r.name}" o abre {r.play_url}')
        print("  Después vuelve a ejecutar `cleanmytv launcher status`.")
    elif st.step == "set":
        pkg = st.third_party[0].split("/")[0]
        print(f"Siguiente paso: ponla por defecto con `cleanmytv launcher set {pkg}`.")
        print("  Si después el botón Home sigue abriendo la pantalla de Google, activa en la TV la opción")
        print("  del launcher para quedarse con el botón Home (te pedirá el permiso de accesibilidad).")
    else:
        print("Listo: el botón Home abre tu pantalla de inicio ligera.")
        if taken:
            print("  Para volver a la de serie: desactiva en la TV su servicio de accesibilidad")
            print("  (Ajustes > Sistema > Accesibilidad) o su opción de reemplazar el launcher.")
        else:
            print("  Para volver a la de serie: `cleanmytv launcher set <paquete del launcher de serie>`.")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="cleanmytv", description="Limpia el bloatware de tu Smart TV Android.")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--host", help="IP de la TV (se conecta por ADB en red, puerto 5555 por defecto)")
    common.add_argument("-s", "--serial", help="Serial adb del dispositivo, si hay varios")
    common.add_argument("--profile", help="Forzar perfil (generic, xiaomi, ...)")
    common.add_argument("--backup-dir", default="backups", help="Carpeta donde se guarda lo eliminado")

    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("connect", help="Conectar a la TV por red")
    s.add_argument("target", help="IP o IP:puerto")
    s.set_defaults(func=cmd_connect)

    s = sub.add_parser("scan", parents=[common], help="Ver qué bloatware tiene la TV")
    s.set_defaults(func=cmd_scan)

    s = sub.add_parser("clean", parents=[common], help="Eliminar bloatware (simulación salvo --apply)")
    s.add_argument("--level", choices=LEVELS, default="safe")
    s.add_argument("--include", nargs="*", default=[], metavar="PKG")
    s.add_argument("--exclude", nargs="*", default=[], metavar="PKG")
    s.add_argument("--replace-launcher", action="store_true",
                   help="Permite desactivar el launcher de stock (requiere otro launcher instalado)")
    s.add_argument("--apply", action="store_true", help="Ejecutar de verdad")
    s.set_defaults(func=cmd_clean)

    s = sub.add_parser("restore", parents=[common], help="Deshacer la limpieza")
    s.add_argument("packages", nargs="*", help="Paquetes concretos (por defecto, todo lo eliminado)")
    s.add_argument("--backup-file", help="Usar este archivo de backup en lugar de buscarlo")
    s.set_defaults(func=cmd_restore)

    s = sub.add_parser("tweak", parents=[common], help="Ajustes de rendimiento")
    s.add_argument("names", nargs="*")
    s.add_argument("--list", action="store_true")
    s.add_argument("--revert", action="store_true")
    s.set_defaults(func=cmd_tweak)

    s = sub.add_parser("launcher", parents=[common], help="Instalar/elegir un launcher limpio")
    s.add_argument("action", choices=["status", "list", "install", "set"])
    s.add_argument("value", nargs="?", help="Ruta al APK (install) o paquete (set)")
    s.set_defaults(func=cmd_launcher)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if getattr(args, "action", None) in ("install", "set") and not args.value:
        print("Falta el APK o el paquete.", file=sys.stderr)
        return 2
    try:
        args.func(args)
    except (AdbError, backup.BackupError, core.PlanError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
