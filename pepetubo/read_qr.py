"""read_qr — la cajita en modo air gap. Lee QR(s) y descifra EN LOCAL.
Sin red, sin cable: lo único que cruza es la luz de la pantalla a la cámara.
"""
import argparse
import os
import sys
import time

from .crypto import descifrar
from .qr import qr_a_cifrado


def main(argv=None):
    ap = argparse.ArgumentParser(description="Lee QR(s) y descifra en la cajita")
    ap.add_argument("--key", default="device_key.b64", help="clave privada (solo en la cajita)")
    ap.add_argument("--qr", required=True, help="carpeta con los PNG de QR, o un PNG suelto")
    ap.add_argument("--guardar-en", metavar="DIR", help="guarda el mensaje descifrado como fichero")
    args = ap.parse_args(argv)

    privada = open(args.key).read().strip()
    sobre = qr_a_cifrado(args.qr)
    claro = descifrar(privada, sobre)  # se descifra SOLO aquí

    if args.guardar_en:
        os.makedirs(args.guardar_en, exist_ok=True)
        ruta = os.path.join(args.guardar_en, f"mensaje_{int(time.time())}.bin")
        open(ruta, "wb").write(claro)
        print(f"Guardado en {ruta} ({len(claro)} bytes)", file=sys.stderr)
    else:
        try:
            print(claro.decode())
        except UnicodeDecodeError:
            print(f"[{len(claro)} bytes binarios; usa --guardar-en]", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
