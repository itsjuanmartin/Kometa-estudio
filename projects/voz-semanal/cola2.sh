#!/bin/bash
# tras la Luna: vuelve a renderizar Distancias y Júpiter con el encuadre de borde suave
cd "$(dirname "$0")"
while pgrep -f cola_luna.sh >/dev/null; do sleep 30; done
enc() { ffmpeg -v error -y -framerate 30 -i $1/build/f/%05d.jpg -i $1/build/audio.wav -frames:v $3 -c:v libx264 -preset slow -crf 20 -maxrate 6M -bufsize 12M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest entrega/$2.mp4 && echo "ENC $2 $(du -m entrega/$2.mp4 | cut -f1) MB $(date +%T)"; }
rend() { rm -rf $1/build/f; mkdir -p $1/build/f; for r in 0 1 2 3; do (cd $1 && nice -n 8 python3 $2 render 0 $3 4 $r > build/r$r.log 2>&1) & done; wait; echo "REN $1 $(ls $1/build/f | wc -l) $(date +%T)"; }
rend 03-distancias distancias.py 4065; enc 03-distancias QueTanLejos 4065 &
rend 02-jupiter jupiter.py 3666; enc 02-jupiter Jupiter_EstrellaFallida 3666
wait; echo FIN2
