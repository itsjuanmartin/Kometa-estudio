#!/bin/bash
# Reels v5 (PARTE N grande + cierre «MIRA LA PARTE N+1»): gancho al inicio + cierre animado «Seguir» (tools/short_follow.py) sobre los cortes de make_shorts.sh.
cd "$(dirname "$0")/../.."; P=projects/ep04-v2; A=assets/cierres_shorts/audio; S=$P/out/shorts; Z=$P/out/shorts_v5; G=$(ls $P/build/grid/g*.jpg)
f() { python3 tools/short_follow.py --grid $G "$@" || exit 1; }
f --in $S/short_1_mas_grande_que_rusia.mp4 --out $Z/short_1_mas_grande_que_rusia.mp4 --part 1 --next "¿DÓNDE PONDRÍAS|LA CAPITAL?" --hook "MÁS GRANDE|QUE RUSIA" --audio $A/cierre_siguiente_parte.mp3
f --in $S/short_2_la_capital.mp4 --out $Z/short_2_la_capital.mp4 --part 2 --next "¿UNA SOLA MONEDA?" --hook "ELIGE LA|CAPITAL" --audio $A/cierre_siguiente_parte.mp3
f --in $S/short_3_una_moneda.mp4 --out $Z/short_3_una_moneda.mp4 --part 3 --next "UNA SOLA SELECCIÓN" --hook "UNA MONEDA|PARA 12 PAÍSES" --audio $A/cierre_siguiente_parte.mp3
f --in $S/short_4_una_seleccion.mp4 --out $Z/short_4_una_seleccion.mp4 --part 4 --next "LA FRASE DE BOLÍVAR" --hook "LA SELECCIÓN|IMBATIBLE" --audio $A/cierre_siguiente_parte.mp3
f --in $S/short_5_bolivar.mp4 --out $Z/short_5_bolivar.mp4 --part 5 --hook "BOLÍVAR LO|INTENTÓ" --audio $A/cierre_youtube_ystt.mp3
find $Z -name "*_tmp" -type d -prune -exec rm -r {} +; ls -la $Z
