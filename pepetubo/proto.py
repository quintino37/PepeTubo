"""Protocolo de trama de PepeTubo.

Un marco = 4 bytes big-endian con la longitud + esos bytes.
Nada de esto sabe descifrar: solo mueve bloques de bytes opacos.
"""
import struct

MAX_FRAME = 16 * 1024 * 1024  # 16 MB por mensaje, suficiente y evita abusos


def send_frame(sock, blob: bytes) -> None:
    if len(blob) > MAX_FRAME:
        raise ValueError(f"marco demasiado grande: {len(blob)} > {MAX_FRAME}")
    sock.sendall(struct.pack(">I", len(blob)) + blob)


def _recv_exact(sock, n: int) -> bytes:
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("conexión cerrada antes de tiempo")
        buf.extend(chunk)
    return bytes(buf)


def recv_frame(sock) -> bytes:
    (length,) = struct.unpack(">I", _recv_exact(sock, 4))
    if length > MAX_FRAME:
        raise ValueError(f"marco demasiado grande anunciado: {length}")
    return _recv_exact(sock, length)
