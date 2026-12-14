"""keygen — se ejecuta UNA vez en la cajita (el dispositivo de destino).

Crea el par de claves. La privada se guarda SOLO aquí, con permisos 600.
La pública se imprime para que se la des a quien te vaya a escribir.
"""
import argparse
import os
import stat
import sys

from .crypto import generar_par


def main(argv=None):
    ap = argparse.ArgumentParser(description="Genera el par de claves de la cajita")
    ap.add_argument("--out", default="device_key.b64",
                    help="fichero donde guardar la clave privada (solo en la cajita)")
    ap.add_argument("--force", action="store_true", help="sobrescribir si ya existe")
    args = ap.parse_args(argv)

    if os.path.exists(args.out) and not args.force:
        print(f"ERROR: {args.out} ya existe. Usa --force para sobrescribir.", file=sys.stderr)
        return 1

    privada, publica = generar_par()
    with open(args.out, "w") as f:
        f.write(privada)
    os.chmod(args.out, stat.S_IRUSR | stat.S_IWUSR)  # 600: solo el dueño

    print("Par de claves creado.")
    print(f"  Clave privada guardada en: {args.out}  (NO la copies fuera de la cajita)")
    print()
    print("  Clave PÚBLICA (dásela a quien te vaya a escribir):")
    print(f"  {publica}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
