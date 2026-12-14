# Endurecer PepeTubo — modelo de amenaza y defensas

**Idea madre: trata el móvil (el tubo) como un enemigo.** Todo lo que entra por
él es veneno hasta que la criptografía demuestre lo contrario.

## 1. Superficie de ataque mínima
La cajita hace una sola cosa: recibir un bloque, intentar descifrarlo, mostrarlo.
Sin navegador, sin abrir adjuntos solos, sin render rico. `device.py` son ~100
líneas a propósito: menos código tocando bytes hostiles = menos bugs que explotar.

## 2. El cifrado es el portero (ya implementado)
`SealedBox` (libsodium) **autentica**: el sobre lleva un MAC (poly1305). Si el
tubo altera o inyecta algo que no esté cifrado con tu clave pública, el descifrado
**falla y se descarta**. Un móvil infectado no puede colar bytes arbitrarios en la
ruta del texto claro: solo pasa lo que de verdad va cifrado para la cajita.

## 3. Lo descifrado es DATO, nunca orden (ya implementado)
La cajita imprime o guarda el mensaje. Nunca lo ejecuta, nunca lo pasa a una shell,
nunca abre ficheros automáticamente. Ahí mueren la mayoría de los ataques.

## 4. Air gap: quita el cable (modo QR, ya implementado)
El modo más fuerte y barato. El móvil solo **enseña** el sobre cifrado como QR en su
pantalla; la cajita lo **lee con su cámara**. No hay red ni cable entre ambos, así que
el móvil no puede atacar a la cajita por un canal que no existe.

```bash
# emisor (en el móvil): genera los QR
python3 -m pepetubo.send_qr --pub <PÚBLICA> --texto "hola" --carpeta qr_salida
# cajita: lee los QR (desde cámara o desde las imágenes) y descifra en local
python3 -m pepetubo.read_qr --key device_key.b64 --qr qr_salida
```
Probado fiable para mensajes de texto (1 QR) y textos de varios QR. Para ficheros
grandes, usa una tarjeta SD (copiar el .bin) o el tubo por red; el QR es para lo corto.

## 5. Cajita apagada del mundo
Sin internet, sin actualizarse desde el móvil, sin emparejarse con nada raro.
Se actualiza solo desde medios tuyos de confianza.

## 6. Defensas de sistema (anti-cuelgue y aislamiento)
- Sockets con timeout (ya implementado): un móvil infectado no deja colgada la cajita.
- Límite de tamaño por mensaje (`MAX_FRAME`, ya implementado): evita abusos de memoria.
- Ejecuta la cajita como usuario sin privilegios y con la unidad systemd endurecida de
  abajo. Si el receptor cae, no alcanza ni la clave ni el sistema.

### Unidad systemd endurecida (ejemplo para la cajita)
```ini
[Unit]
Description=PepeTubo cajita
After=network.target

[Service]
ExecStart=/usr/bin/python3 -m pepetubo.device --escucha 127.0.0.1:9702 --guardar-en /var/lib/pepetubo/in
WorkingDirectory=/opt/pepetubo
User=pepetubo
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
PrivateDevices=yes
ReadWritePaths=/var/lib/pepetubo/in
CapabilityBoundingSet=
RestrictAddressFamilies=AF_INET
MemoryMax=128M
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

## Lo que NINGUNA medida quita
- **Secuestro físico de la cajita:** ahí está el texto claro.
- **El problema del extremo:** alguien lee con sus ojos en algún sitio físico.
- **Metadatos:** quién habla con quién y cuándo sigue siendo visible en la red
  (el modo QR también oculta esto, porque no hay red entre móvil y cajita).
