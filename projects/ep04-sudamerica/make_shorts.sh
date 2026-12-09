#!/bin/bash
# EP04 Sudamérica: 5 reels cortados del largo (bloques completos del guion, ver guiones/ep04-sudamerica/produccion.md).
cd "$(dirname "$0")/../.."; P=projects/ep04-sudamerica; A=assets/cierres_shorts/audio
V=${1:-$P/out/YSiTeTocara_EP04_Sudamerica.mp4}
mk() { python3 tools/make_short.py --brand ytt --project $P --video "$V" --endvoice 0:1 "$@" || exit 1; }
mkdir -p $P/out/shorts
mk --name 1_mas_grande_que_rusia --endaudio $A/cierre_siguiente_parte.mp3 --ranges 56.2:162.7  --title "SUDAMÉRICA UNIDA|SERÍA UN GIGANTE" --end "¿TE MUDARÍAS|A ESTE PAÍS?"
mk --name 2_la_capital           --endaudio $A/cierre_comenta.mp3         --ranges 168.9:270.2 --title "¿DÓNDE PONDRÍAS|LA CAPITAL?" --end "¿QUÉ CIUDAD|ELIGES TÚ?"
mk --name 3_una_moneda           --endaudio $A/cierre_guarda.mp3          --ranges 291.2:367.7 --title "¿UNA SOLA MONEDA|PARA SUDAMÉRICA?" --end "¿LA ACEPTARÍAS|O NO?"
mk --name 4_una_seleccion        --endaudio $A/cierre_comenta.mp3         --ranges 375.5:443.0 --title "SI SUDAMÉRICA TUVIERA|UNA SOLA SELECCIÓN" --end "¿QUIÉN ES TU|TITULAR FIJO?"
mk --name 5_bolivar              --endaudio $A/cierre_youtube_ystt.mp3    --ranges 455.4:539.1 --title "LA FRASE MÁS TRISTE|DE BOLÍVAR" --end "¿VOLVERÍAS A|INTENTARLO?"
ls -la $P/out/shorts
