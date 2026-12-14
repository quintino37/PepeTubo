"""Cifrado de PepeTubo = SealedBox de libsodium (curve25519 + xsalsa20-poly1305).

El emisor solo necesita la CLAVE PÚBLICA del dispositivo de destino.
Solo la CLAVE PRIVADA (que vive únicamente en la cajita) puede descifrar.
El emisor es anónimo: el sobre no revela quién lo mandó.
"""
from nacl.public import PrivateKey, PublicKey, SealedBox
from nacl.encoding import Base64Encoder


def generar_par():
    """Devuelve (privada_b64, publica_b64). La privada no sale de la cajita."""
    sk = PrivateKey.generate()
    return (
        sk.encode(Base64Encoder).decode(),
        sk.public_key.encode(Base64Encoder).decode(),
    )


def cifrar(publica_b64: str, datos: bytes) -> bytes:
    pk = PublicKey(publica_b64.encode(), encoder=Base64Encoder)
    return SealedBox(pk).encrypt(datos)


def descifrar(privada_b64: str, sobre: bytes) -> bytes:
    sk = PrivateKey(privada_b64.encode(), encoder=Base64Encoder)
    return SealedBox(sk).decrypt(sobre)
