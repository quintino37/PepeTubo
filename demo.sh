#!/usr/bin/env bash
# Prueba completa: emisor -> tubo(móvil) -> cajita. En loopback, 3 procesos.
set -e
cd "$(dirname "$0")"
rm -f device_key.b64 tubo_visto.bin
echo "== 1) la cajita crea sus claves =="
PUB=$(python3 -m pepetubo.keygen --force | awk '/^  [A-Za-z0-9+/]{40,}/{print $1}')
echo "pública = $PUB"
echo "== 2) arranca la cajita y el tubo =="
python3 -m pepetubo.device --escucha 127.0.0.1:9702 --guardar-en recibidos &
DEV=$!
python3 -m pepetubo.pipe --escucha 127.0.0.1:9701 --destino 127.0.0.1:9702 --inspect tubo_visto.bin &
PIPE=$!
sleep 1
echo "== 3) el emisor manda un secreto =="
SECRETO="Hola Francis, esto solo se lee en la cajita. $(date)"
python3 -m pepetubo.send --pub "$PUB" --tubo 127.0.0.1:9701 --texto "$SECRETO"
sleep 1
kill $DEV $PIPE 2>/dev/null || true
wait 2>/dev/null || true
echo
echo "== 4) ¿qué vio el TUBO (el móvil)? =="
echo "secreto original: $SECRETO"
echo -n "¿el tubo vio el texto claro? "
if grep -qaF "esto solo se lee en la cajita" tubo_visto.bin; then echo "SÍ (FALLO)"; else echo "NO -> solo ruido cifrado (OK)"; fi
echo "primeros bytes que vio el tubo (hex):"
xxd tubo_visto.bin | head -2
echo
echo "== 5) ¿qué descifró la CAJITA? =="
cat recibidos/*.bin; echo
