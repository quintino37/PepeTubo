#!/usr/bin/env python3
"""Monta el vídeo explicativo de PepeTubo: frames narrados con datos REALES."""
import os, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 1280, 720
BG = (8, 12, 24)
PANEL = (16, 22, 36)
FG = (214, 224, 240)
DIM = (120, 140, 168)
YEL = (255, 211, 77)
RED = (255, 107, 107)
GRN = (124, 255, 176)
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# datos reales (capturados de una ejecución)
PUB = "pKHEd6hYbWTy+d5on+UUo0FR9WDbNl0Il6YAwxvB4k8="
HEX = "e9d8 d58d bd68 e986 d432 46e2 154c 19af 291d d39d 658d ed19"
MSG = "Hola Francis, esto solo se lee en la cajita."

def f(path, size): return ImageFont.truetype(path, size)

def frame(n, draw_fn):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    # cabecera
    d.text((48, 34), "PepeTubo", font=f(SANSB, 34), fill=YEL)
    d.text((W-260, 44), "el móvil = tubo", font=f(SANS, 20), fill=DIM)
    d.line((48, 90, W-48, 90), fill=(40, 52, 76), width=2)
    draw_fn(d)
    p = os.path.join(OUT, f"frame_{n:02d}.png")
    img.save(p)
    return p

def panel(d, x, y, w, h, color=PANEL, border=(44,58,84)):
    d.rounded_rectangle((x, y, x+w, y+h), radius=14, fill=color, outline=border, width=2)

def big(d, lines, color=FG, y0=180, size=40, lh=60):
    ft = f(SANSB, size)
    for i, ln in enumerate(lines):
        w = d.textlength(ln, font=ft)
        d.text(((W-w)/2, y0+i*lh), ln, font=ft, fill=color)

# ---- escenas ----
def s1(d):
    big(d, ["El móvil como tubo tonto"], YEL, 240, 46, 64)
    big(d, ["Te lo enseño funcionando, de verdad, en pantalla."], DIM, 340, 26, 40)

def s2(d):
    big(d, ["El problema de hoy"], RED, 170, 40)
    big(d, ["Si alguien entra en tu móvil,", "lee tus mensajes."], FG, 270, 34, 52)
    big(d, ["El móvil es el punto débil."], DIM, 420, 26, 40)

def s3(d):
    big(d, ["La idea: 3 piezas"], YEL, 150, 40)
    # tres cajas
    boxes = [("EMISOR", "cifra con la\nclave pública", GRN),
             ("MÓVIL = TUBO", "reenvía, sin clave\nno sabe leer", RED),
             ("LA CAJITA", "única que\ndescifra", GRN)]
    bw, gap = 320, 40
    total = bw*3 + gap*2
    x = (W-total)//2
    for title, sub, col in boxes:
        panel(d, x, 280, bw, 180)
        tw = d.textlength(title, font=f(SANSB, 24))
        d.text((x+(bw-tw)/2, 305), title, font=f(SANSB, 24), fill=col)
        for j, ln in enumerate(sub.split("\n")):
            lw = d.textlength(ln, font=f(SANS, 20))
            d.text((x+(bw-lw)/2, 360+j*30), ln, font=f(SANS, 20), fill=DIM)
        if x < W-bw-gap:
            d.text((x+bw+8, 350), "→", font=f(SANSB, 40), fill=FG)
        x += bw+gap

def s4(d):
    big(d, ["Paso 1 · La cajita crea sus claves"], YEL, 130, 32)
    panel(d, 120, 210, W-240, 280, color=(10,16,28))
    d.text((150, 240), "$ python3 -m pepetubo.keygen", font=f(MONO, 24), fill=GRN)
    d.text((150, 300), "Clave PÚBLICA (se comparte):", font=f(MONO, 20), fill=DIM)
    d.text((150, 335), PUB, font=f(MONO, 22), fill=FG)
    d.text((150, 400), "Clave privada → device_key.b64", font=f(MONO, 20), fill=DIM)
    d.text((150, 435), "NO sale nunca de la cajita.", font=f(MONO, 20), fill=RED)

def s5(d):
    big(d, ["Paso 2 · El emisor cifra y envía"], YEL, 130, 32)
    panel(d, 120, 210, W-240, 260, color=(10,16,28))
    d.text((150, 245), "$ pepetubo.send --pub <pública> \\", font=f(MONO, 22), fill=GRN)
    d.text((150, 280), "      --texto 'Hola Francis...'", font=f(MONO, 22), fill=GRN)
    d.text((150, 345), "→ Enviado al tubo: 92 bytes cifrados.", font=f(MONO, 22), fill=FG)
    d.text((150, 405), "El emisor solo tiene la clave pública.", font=f(MONO, 20), fill=DIM)

def s6(d):
    big(d, ["El ataque"], RED, 120, 40)
    big(d, ["Alguien entra en tu móvil y mira lo que pasa."], FG, 190, 26, 40)
    panel(d, 120, 250, W-240, 240, color=(28,10,10), border=(90,40,40))
    d.text((150, 275), "lo que ve el TUBO (el móvil):", font=f(MONO, 22), fill=RED)
    d.text((150, 320), HEX, font=f(MONO, 22), fill=(170,120,120))
    d.text((150, 360), HEX, font=f(MONO, 22), fill=(130,90,90))
    d.text((150, 420), "Ni una palabra. Solo ruido cifrado.", font=f(SANSB, 26), fill=YEL)

def s7(d):
    big(d, ["Paso 3 · Solo la cajita lo lee"], GRN, 120, 32)
    panel(d, 120, 200, W-240, 290, color=(4,34,22), border=(20,110,70))
    d.text((150, 230), "[cajita] mensaje #1:", font=f(MONO, 24), fill=GRN)
    d.text((150, 290), MSG, font=f(MONO, 26), fill=(214,255,230))
    d.text((150, 360), "Descifrado AQUÍ, en su propia pantalla.", font=f(SANS, 22), fill=FG)
    d.text((150, 400), "Fuera del móvil. El texto claro no vuelve al móvil.", font=f(SANS, 20), fill=DIM)

def s8(d):
    big(d, ["El móvil deja de ser el punto débil"], YEL, 150, 34)
    big(d, ["El extremo (donde se lee) sale fuera del móvil:"], FG, 250, 26, 40)
    big(d, ["un aparato sin SIM y sin tu nombre."], GRN, 320, 28, 42)

def s9(d):
    big(d, ["Lo honesto"], RED, 140, 38)
    big(d, ["Esto no es magia.", "Si te quitan la cajita a la fuerza,", "ahí está el mensaje."], FG, 230, 30, 46)
    big(d, ["El extremo no desaparece: se mueve."], DIM, 400, 24, 36)
    big(d, ["PepeTubo"], YEL, 470, 40)

SCENES = [
    (s1, "PepeTubo. El móvil como tubo tonto. Te enseño cómo funciona, de verdad, en pantalla."),
    (s2, "El problema de hoy: si alguien entra en tu móvil, lee tus mensajes. El móvil es el punto débil."),
    (s3, "La idea de PepeTubo son tres piezas. Un emisor, el móvil que solo hace de tubo, y una cajita aparte que es la única que descifra."),
    (s4, "Paso uno. La cajita crea sus claves. La pública se comparte. La privada no sale nunca de la cajita."),
    (s5, "Paso dos. El emisor cifra el mensaje con la clave pública y lo manda al móvil. Solo necesita la clave pública."),
    (s6, "Ahora el ataque. Alguien entra en tu móvil con un programa ajeno y mira lo que pasa por él. Esto es todo lo que ve: ruido cifrado. Ni una sola palabra."),
    (s7, "Paso tres. El mensaje llega a la cajita, y solo ahí se descifra y se lee, en su propia pantalla, fuera del móvil."),
    (s8, "Así el móvil deja de ser el punto débil. El extremo, el sitio donde se lee, sale fuera del móvil, a un aparato sin tarjeta SIM y sin tu nombre."),
    (s9, "Y lo honesto: esto no es magia. Si te quitan la cajita a la fuerza, ahí está el mensaje. El extremo no desaparece, se mueve. Esto es PepeTubo."),
]

def dur(path):
    out = subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration",
                                   "-of","default=nw=1:nk=1", path]).decode().strip()
    return float(out)

from gtts import gTTS
clips = []
for i, (fn, text) in enumerate(SCENES, 1):
    img = frame(i, fn)
    mp3 = os.path.join(OUT, f"nar_{i:02d}.mp3")
    gTTS(text, lang="es").save(mp3)
    d = dur(mp3) + 0.6  # colchón al final
    mp4 = os.path.join(OUT, f"clip_{i:02d}.mp4")
    subprocess.run(["ffmpeg","-y","-loop","1","-i",img,"-i",mp3,
        "-c:v","libx264","-tune","stillimage","-pix_fmt","yuv420p",
        "-c:a","aac","-b:a","128k","-t",f"{d:.2f}",
        "-vf","scale=1280:720","-r","25","-shortest",mp4],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    clips.append(mp4)
    print(f"escena {i}: {d:.1f}s")

lst = os.path.join(OUT, "clips.txt")
with open(lst,"w") as f_:
    for c in clips: f_.write(f"file '{c}'\n")
final = os.path.join(OUT, "pepetubo_demo.mp4")
subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",lst,"-c","copy",final],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("OK ->", final, f"{dur(final):.1f}s")
