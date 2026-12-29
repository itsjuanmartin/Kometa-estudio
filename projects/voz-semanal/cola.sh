#!/bin/bash
# cola: espera la Luna, renderiza Júpiter y Distancias, codifica los tres
cd "$(dirname "$0")"
enc() { # dir nombre frames
  ffmpeg -v error -y -framerate 30 -i $1/build/f/%05d.jpg -i $1/build/audio.wav -frames:v $3 -c:v libx264 -preset slow -crf 20 -maxrate 6M -bufsize 12M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest entrega/$2.mp4 && echo "ENC $2 $(du -m entrega/$2.mp4 | cut -f1) MB $(date +%T)"; }
rend() { # dir script frames
  for r in 0 1 2; do (cd $1 && nice -n 8 python3 $2 render 0 $3 3 $r > build/r$r.log 2>&1) & done; wait; echo "REN $1 $(ls $1/build/f | wc -l) $(date +%T)"; }
while pgrep -f "luna.py render" >/dev/null; do sleep 30; done
(cd 01-luna && bash build/render.sh >/dev/null 2>&1)   # completa lo que falte
enc 01-luna Luna_LaCicatriz 5322 &
rend 02-jupiter jupiter.py 3666; enc 02-jupiter Jupiter_EstrellaFallida 3666 &
rend 03-distancias distancias.py 4065; enc 03-distancias QueTanLejos 4065
wait; echo FIN
