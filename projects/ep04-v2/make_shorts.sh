#!/bin/bash
# EP04 Sudamérica: 5 reels cortados del largo (bloques completos del guion, ver guiones/ep04-sudamerica/produccion.md).
cd "$(dirname "$0")/../.."; P=projects/ep04-v2; A=assets/cierres_shorts/audio
V=${1:-$P/out/YSiTeTocara_EP04_Sudamerica_v3.mp4}
mk() { python3 tools/make_short.py --brand ytt --project $P --video "$V" --endvoice 0:1 --nocaps "$@" || exit 1; }
mkdir -p $P/out/shorts
mk --name 1_mas_grande_que_rusia --endaudio $A/cierre_siguiente_parte.mp3 --ranges 48.0:140.4  --title "SUDAMÉRICA UNIDA|SERÍA UN GIGANTE" --end "¿TE MUDARÍAS|A ESTE PAÍS?"
mk --name 2_la_capital           --endaudio $A/cierre_comenta.mp3         --ranges 145.4:233.2 --title "¿DÓNDE PONDRÍAS|LA CAPITAL?" --end "¿QUÉ CIUDAD|ELIGES TÚ?"
mk --name 3_una_moneda           --endaudio $A/cierre_guarda.mp3          --ranges 251.3:317.8 --title "¿UNA SOLA MONEDA|PARA SUDAMÉRICA?" --end "¿LA ACEPTARÍAS|O NO?"
mk --name 4_una_seleccion        --endaudio $A/cierre_comenta.mp3         --ranges 324.7:382.1 --title "SI SUDAMÉRICA TUVIERA|UNA SOLA SELECCIÓN" --end "¿QUIÉN ES TU|TITULAR FIJO?"
mk --name 5_bolivar              --endaudio $A/cierre_youtube_ystt.mp3    --ranges 392.5:465.4 --title "LA FRASE MÁS TRISTE|DE BOLÍVAR" --end "¿VOLVERÍAS A|INTENTARLO?"
# Cierre «serie»: Parte N de 5 + CONTINUARÁ… + SEGUIR; el último: FIN + historia completa en el perfil
r() { python3 tools/reend_short.py --brand ytt "$@" || exit 1; }
S=$P/out/shorts; Z=$P/out/shorts_serie; mkdir -p $Z
r --in $S/short_1_mas_grande_que_rusia.mp4 --out $Z/short_1_mas_grande_que_rusia.mp4 --part 1 --next "¿DÓNDE PONDRÍAS|LA CAPITAL?" --audio $A/cierre_siguiente_parte.mp3
r --in $S/short_2_la_capital.mp4 --out $Z/short_2_la_capital.mp4 --part 2 --next "¿UNA SOLA MONEDA|PARA SUDAMÉRICA?" --audio $A/cierre_siguiente_parte.mp3
r --in $S/short_3_una_moneda.mp4 --out $Z/short_3_una_moneda.mp4 --part 3 --next "UNA SOLA|SELECCIÓN" --audio $A/cierre_siguiente_parte.mp3
r --in $S/short_4_una_seleccion.mp4 --out $Z/short_4_una_seleccion.mp4 --part 4 --next "LA FRASE MÁS TRISTE|DE BOLÍVAR" --audio $A/cierre_siguiente_parte.mp3
r --in $S/short_5_bolivar.mp4 --out $Z/short_5_bolivar.mp4 --part 5 --audio $A/cierre_youtube_ystt.mp3
find $Z -name "*_tmp" -type d -prune -exec rm -r {} +
ls -la $Z
