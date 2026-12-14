"""send — el emisor. Cifra un mensaje o fichero para la clave pública de la cajita
y lo entrega al TUBO (el móvil), que solo lo reenviará sin poder leerlo.

El emisor NO necesita ninguna clave privada, solo la pública del destino.
"""
import argparse
import socket
import sys

from .crypto import cifrar
from .proto import send_frame


def main(argv=None):
    ap = argparse.ArgumentParser(description="Cifra y envía un mensaje al tubo")
    ap.add_argument("--pub", required=True, help="clave pública (base64) de la cajita destino")
    ap.add_argument("--tubo", default="127.0.0.1:9701",
                    help="host:puerto del tubo (el móvil) que reenvía al dispositivo")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--texto", help="mensaje de texto a enviar")
    src.add_argument("--fichero", help="ruta de un fichero a enviar")
    args = ap.parse_args(argv)

    if args.texto is not None:
        datos = args.texto.encode()
    else:
        with open(args.fichero, "rb") as f:
            datos = f.read()

    sobre = cifrar(args.pub, datos)  # a partir de aquí ya nadie sin la privada lo lee

    host, port = args.tubo.rsplit(":", 1)
    with socket.create_connection((host, int(port)), timeout=10) as s:
        send_frame(s, sobre)
    print(f"Enviado al tubo {args.tubo}: {len(sobre)} bytes cifrados.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
