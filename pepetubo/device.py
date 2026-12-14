"""device — LA CAJITA. El dispositivo de destino con su PROPIA pantalla.

Tiene la clave privada. Recibe el sobre que le reenvía el tubo (el móvil),
lo descifra AQUÍ, y muestra el texto claro SOLO en su propia salida.
El texto descifrado NUNCA vuelve a salir por la red ni pasa por el móvil.
"""
import argparse
import os
import socket
import sys
import time

from .crypto import descifrar
from .proto import recv_frame


def main(argv=None):
    ap = argparse.ArgumentParser(description="La cajita: descifra en local y muestra en su pantalla")
    ap.add_argument("--key", default="device_key.b64", help="fichero con la clave privada")
    ap.add_argument("--escucha", default="127.0.0.1:9702",
                    help="host:puerto donde la cajita recibe del tubo")
    ap.add_argument("--guardar-en", metavar="DIR",
                    help="si se indica, guarda cada mensaje descifrado como fichero en DIR")
    args = ap.parse_args(argv)

    with open(args.key) as f:
        privada = f.read().strip()

    host, port = args.escucha.rsplit(":", 1)
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((host, int(port)))
    srv.listen(8)
    print(f"[cajita] escuchando en {args.escucha}. La clave privada no sale de aquí.",
          file=sys.stderr)

    n = 0
    while True:
        cli, _ = srv.accept()
        cli.settimeout(15)  # un móvil infectado no puede dejar colgada la cajita
        with cli:
            try:
                sobre = recv_frame(cli)
                claro = descifrar(privada, sobre)  # se descifra SOLO aquí
            except Exception as e:
                print(f"[cajita] no se pudo descifrar: {e}", file=sys.stderr)
                continue

        n += 1
        if args.guardar_en:
            os.makedirs(args.guardar_en, exist_ok=True)
            ruta = os.path.join(args.guardar_en, f"mensaje_{int(time.time())}_{n}.bin")
            with open(ruta, "wb") as f:
                f.write(claro)
            print(f"[cajita] mensaje #{n} guardado en {ruta} ({len(claro)} bytes)", file=sys.stderr)
        else:
            try:
                print(f"[cajita] mensaje #{n}:\n{claro.decode()}")
            except UnicodeDecodeError:
                print(f"[cajita] mensaje #{n}: {len(claro)} bytes binarios "
                      f"(usa --guardar-en para ficheros)")


if __name__ == "__main__":
    raise SystemExit(main())
