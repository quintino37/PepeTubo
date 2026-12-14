"""pipe — EL TUBO. Esto es lo que corre en el MÓVIL.

Recibe el sobre cifrado del emisor y lo reenvía tal cual al dispositivo (la cajita).
NO tiene ninguna clave. NO sabe descifrar. Solo mueve bytes opacos.

Con --inspect vuelca a un fichero exactamente lo que ve el móvil, para que
compruebes con tus propios ojos que solo es ruido cifrado, nunca texto claro.
"""
import argparse
import socket
import sys

from .proto import recv_frame, send_frame


def main(argv=None):
    ap = argparse.ArgumentParser(description="Tubo: reenvía bytes cifrados sin leerlos")
    ap.add_argument("--escucha", default="0.0.0.0:9701",
                    help="host:puerto donde el tubo recibe del emisor")
    ap.add_argument("--destino", default="127.0.0.1:9702",
                    help="host:puerto de la cajita a la que reenvía")
    ap.add_argument("--inspect", metavar="FICHERO",
                    help="vuelca lo que ve el tubo (para auditar que es solo cifrado)")
    args = ap.parse_args(argv)

    lhost, lport = args.escucha.rsplit(":", 1)
    dhost, dport = args.destino.rsplit(":", 1)

    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((lhost, int(lport)))
    srv.listen(8)
    print(f"[tubo] escuchando en {args.escucha}, reenvío a {args.destino}", file=sys.stderr)

    while True:
        cli, addr = srv.accept()
        cli.settimeout(15)
        with cli:
            try:
                sobre = recv_frame(cli)  # <- el tubo solo ve ESTO: el sobre cifrado
            except Exception as e:
                print(f"[tubo] descartado de {addr}: {e}", file=sys.stderr)
                continue

            if args.inspect:
                with open(args.inspect, "ab") as f:
                    f.write(sobre)
                print(f"[tubo] visto de {addr}: {len(sobre)} bytes (volcados a {args.inspect})",
                      file=sys.stderr)

            try:
                with socket.create_connection((dhost, int(dport)), timeout=10) as d:
                    send_frame(d, sobre)  # reenvía sin tocar nada
                print(f"[tubo] reenviado a la cajita: {len(sobre)} bytes", file=sys.stderr)
            except Exception as e:
                print(f"[tubo] la cajita no está disponible: {e}", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
