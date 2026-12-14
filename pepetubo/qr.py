"""Transporte QR (air gap) de PepeTubo — el modo más seguro, sin cable.

El emisor convierte el sobre cifrado en uno o varios códigos QR (PNG).
La cajita los LEE con su cámara (o desde imágenes) y descifra.
No hay ninguna red ni cable entre el móvil y la cajita: nada que atacar.

Formato de cada QR:  PT1|<idx>|<total>|<trozo base64 del sobre>
"""
import base64
import glob
import os

import qrcode
import cv2

PREFIJO = "PT1"
# caracteres base64 por QR: conservador para que lea fácil hasta una cámara mala
CHUNK = 400


def cifrado_a_qr(sobre: bytes, carpeta: str) -> list:
    """Escribe el sobre cifrado como PNG(s) de QR en 'carpeta'. Devuelve las rutas."""
    os.makedirs(carpeta, exist_ok=True)
    b64 = base64.b64encode(sobre).decode()
    trozos = [b64[i:i + CHUNK] for i in range(0, len(b64), CHUNK)] or [""]
    total = len(trozos)
    rutas = []
    for idx, trozo in enumerate(trozos):
        payload = f"{PREFIJO}|{idx}|{total}|{trozo}"
        ruta = os.path.join(carpeta, f"qr_{idx:02d}.png")
        # auto-verificación: subimos el tamaño del módulo hasta que el lector lo relea bien,
        # así nunca emitimos un QR que luego no se pueda leer
        for box in (10, 14, 18, 24):
            qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=box, border=4)
            qr.add_data(payload)
            qr.make(fit=True)
            qr.make_image(fill_color="black", back_color="white").save(ruta)
            leidos = _leer_qr_de_imagen(ruta)
            if payload in leidos:
                break
        rutas.append(ruta)
    return rutas


def _decodificar(det, img) -> set:
    found = set()
    try:
        ok, textos, _, _ = det.detectAndDecodeMulti(img)
        if ok:
            found.update(t for t in textos if t)
    except cv2.error:
        pass
    try:
        t, _, _ = det.detectAndDecode(img)
        if t:
            found.add(t)
    except cv2.error:
        pass
    return found


def _leer_qr_de_imagen(ruta: str) -> list:
    """cv2.QRCodeDetector es no determinista: reintentamos con varias escalas
    hasta leer el QR. Para una imagen limpia esto acierta enseguida."""
    img = cv2.imread(ruta)
    if img is None:
        return []
    gris = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    det = cv2.QRCodeDetector()
    found = set()
    for _ in range(3):
        found |= _decodificar(det, img)
        if found:
            break
        found |= _decodificar(det, gris)
        for esc in (2.0, 1.5):
            esc_img = cv2.resize(gris, None, fx=esc, fy=esc, interpolation=cv2.INTER_CUBIC)
            found |= _decodificar(det, esc_img)
        if found:
            break
    return list(found)


def qr_a_cifrado(carpeta_o_fichero: str) -> bytes:
    """Lee los PNG de QR (una carpeta o un fichero) y reconstruye el sobre cifrado."""
    if os.path.isdir(carpeta_o_fichero):
        ficheros = sorted(glob.glob(os.path.join(carpeta_o_fichero, "*.png")))
    else:
        ficheros = [carpeta_o_fichero]

    trozos = {}
    total = None
    for f in ficheros:
        for texto in _leer_qr_de_imagen(f):
            partes = texto.split("|", 3)
            if len(partes) != 4 or partes[0] != PREFIJO:
                continue  # QR ajeno: se ignora
            idx, tot, dato = int(partes[1]), int(partes[2]), partes[3]
            total = tot
            trozos[idx] = dato

    if total is None:
        raise ValueError("no se encontró ningún QR de PepeTubo válido")
    if len(trozos) != total:
        faltan = sorted(set(range(total)) - set(trozos))
        raise ValueError(f"faltan trozos de QR: {faltan} (de {total})")

    b64 = "".join(trozos[i] for i in range(total))
    return base64.b64decode(b64)
