# PepeTubo 🧃🔌

**El móvil como tubo tonto: cifras para otro dispositivo, y el texto claro solo existe allí.**

PepeTubo es una demo de privacidad de extremo a extremo con un giro: el móvil
**nunca** descifra nada. Solo hace de **tubo** que reenvía bytes cifrados hasta
un segundo dispositivo (la *cajita*), que es el único sitio donde vive la clave
privada y el único sitio donde el mensaje se descifra y se lee.

Si alguien interviene el móvil, solo encuentra ruido cifrado.

> Esto es una herramienta educativa de **privacidad** (periodistas, abogados,
> empresas con secretos, gente que quiere que su móvil no sea el punto débil).
> No es un producto "a prueba de policía": lee abajo lo que **no** protege.

## La idea en 3 piezas

```
  emisor  ──sobre cifrado──▶  TUBO (el móvil)  ──lo reenvía igual──▶  CAJITA
  (solo tiene                 (NO tiene clave,                        (tiene la clave privada,
   la clave pública)           NO sabe leer)                           descifra en SU pantalla)
```

- **El emisor** solo necesita la **clave pública** de la cajita. El sobre es
  anónimo (no revela quién lo mandó). Cifrado: `SealedBox` de libsodium
  (curve25519 + xsalsa20-poly1305, vía PyNaCl).
- **El tubo** (lo que corre en el móvil) no tiene ninguna clave y no puede
  descifrar. Solo mueve bloques de bytes opacos. Con `--inspect` vuelca a un
  fichero exactamente lo que ve, para que compruebes tú mismo que es ruido.
- **La cajita** tiene la clave privada (nunca sale de ahí), descifra y muestra
  el texto claro **solo en su propia salida**. El texto descifrado nunca vuelve
  a la red ni pasa por el móvil.

## Probarlo en 1 comando

```bash
pip install -r requirements.txt
./demo.sh
```

Arranca las 3 piezas en loopback, manda un secreto y te enseña:
1. Que **el tubo solo vio ruido cifrado** (no el texto).
2. Que **la cajita descifró** el mensaje original.

## Uso manual (3 terminales / 3 máquinas)

```bash
# En la CAJITA (una sola vez): crear claves
python3 -m pepetubo.keygen            # imprime la clave PÚBLICA, guarda la privada en device_key.b64

# En la CAJITA: ponerse a escuchar
python3 -m pepetubo.device --escucha 127.0.0.1:9702

# En el MÓVIL (el tubo): reenviar al dispositivo
python3 -m pepetubo.pipe --escucha 0.0.0.0:9701 --destino IP_DE_LA_CAJITA:9702 --inspect visto.bin

# En el EMISOR: cifrar y mandar (solo con la clave pública)
python3 -m pepetubo.send --pub <CLAVE_PUBLICA> --tubo IP_DEL_MOVIL:9701 --texto "hola"
```

## Qué protege ✅ y qué NO ❌

**Protege:**
- Que te **pinchen el móvil a distancia**: solo verían bytes cifrados.
- Que el mensaje **se quede guardado en el móvil**: el móvil solo es un tubo.

**NO protege (seamos honestos):**
- **El secuestro físico de la cajita.** Si te quitan el dispositivo de destino,
  ahí está el texto claro. El cifrado del camino no evita que entren por el aparato.
- **La cajita necesita su propia pantalla y teclado.** Si la cajita te devuelve
  el texto claro al móvil para leerlo, ese texto vuelve a tocar el móvil y se
  acabó la protección. Por eso la cajita muestra el mensaje en SU salida.
- **El problema del extremo.** Alguien tiene que leer el mensaje con sus ojos en
  algún sitio físico. PepeTubo mueve ese extremo fuera del móvil; no lo elimina.
- **Metadatos.** Quién habla con quién y cuándo sigue siendo visible en la red.

## Modo air gap (QR, sin cable) — el más seguro

El móvil enseña el sobre cifrado como QR; la cajita lo lee con su cámara. No hay
red ni cable entre ambos, así que nada que atacar por ahí. Ver [HARDENING.md](HARDENING.md).

```bash
python3 -m pepetubo.send_qr --pub <PÚBLICA> --texto "hola" --carpeta qr_salida
python3 -m pepetubo.read_qr --key device_key.b64 --qr qr_salida
```

## Endurecer

Modelo de amenaza y defensas (superficie mínima, el cifrado como portero, air gap,
unidad systemd endurecida) en **[HARDENING.md](HARDENING.md)**.

## Estado

MVP funcional. Transporte TCP con marcos de longitud (ver `pepetubo/proto.py`).
En un móvil real, `pipe.py` corre p. ej. en Termux; la cajita puede ser una
Raspberry Pi o un portátil aislado.

## Licencia

MIT. Ver [LICENSE](LICENSE).
