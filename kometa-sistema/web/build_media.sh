#!/bin/bash
# Videos ligeros para la página: 720x1280, H.264 CRF 30, AAC 96k, faststart · pósters JPG 540x960
set -e; cd "$(dirname "$0")"; M=media; R=/home/user/Kometa-estudio
enc(){ ffmpeg -y -loglevel error $3 -i "$1" $4 -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -crf 30 -profile:v high -pix_fmt yuv420p -c:a aac -b:a 96k -ac 2 -movflags +faststart "$M/$2.mp4"; }
post(){ ffmpeg -y -loglevel error -ss $3 -i "$1" -frames:v 1 -vf scale=540:960 -q:v 4 "$M/p_$2.jpg"; }
for k in historia negocios finanzas administracion curiosidades; do enc $R/kometa-sistema/demos/out/$k.mp4 $k; post $M/$k.mp4 $k 2.5; done
enc $R/entregas/guardia_parte1.mp4 guardia "" "-t 30"; post $M/guardia.mp4 guardia 4
enc $R/entregas/LA_CIRCULAR_P1.mp4 circular "" "-t 30"; post $M/circular.mp4 circular 21
enc $R/entregas/LA_CIRCULAR_P1.mp4 hero "" "-t 16"; post $M/hero.mp4 hero 0.8
ls -la $M; du -sh $M
