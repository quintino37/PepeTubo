"""send_qr — emisor en modo air gap. Cifra y saca QR(s).
El móvil solo ENSEÑA estos QR en su pantalla; la cajita los lee con la cámara.
"""
import argparse
import sys

from .crypto import cifrar
from .qr import cifrado_a_qr


def main(argv=None):
    ap = argparse.ArgumentParser(description="Cifra y genera QR(s) para el air gap")
    ap.add_argument("--pub", required=True, help="clave pública (base64) de la cajita")
    ap.add_argument("--carpeta", default="qr_salida", help="dónde guardar los PNG de QR")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--texto")
    src.add_argument("--fichero")
    args = ap.parse_args(argv)

    datos = args.texto.encode() if args.texto is not None else open(args.fichero, "rb").read()
    sobre = cifrar(args.pub, datos)
    rutas = cifrado_a_qr(sobre, args.carpeta)
    print(f"{len(rutas)} QR generados en {args.carpeta}/ ({len(sobre)} bytes cifrados)", file=sys.stderr)
    for r in rutas:
        print(r)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
