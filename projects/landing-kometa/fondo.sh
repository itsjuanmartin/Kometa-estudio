#!/bin/bash
# fondo.sh SALIDA : saca el fondo de la página de los fotogramas del Sol (../espacio-sol/build/f, 900 PNG)
O=$1; F=$(dirname "$0")/../espacio-sol/build/f; V=hqdn3d=1.2:1:3:3,format=yuv420p; mkdir -p $O/g
ffmpeg -y -v error -framerate 30 -i $F/%04d.png -vf $V -c:v libx264 -preset slow -crf 25 -maxrate 3400k -bufsize 7M -g 60 -movflags +faststart $O/galaxia.mp4
ffmpeg -y -v error -framerate 30 -i $F/%04d.png -vf $V -c:v libx265 -x265-params log-level=error:vbv-maxrate=2600:vbv-bufsize=5200:keyint=60 -crf 25 -tag:v hvc1 -movflags +faststart $O/galaxia-h.mp4
ffmpeg -y -v error -framerate 30 -start_number 545 -i $F/%04d.png -filter_complex "[0]trim=end_frame=165,split[a][b];[a]trim=start_frame=30,setpts=PTS-STARTPTS[m];[b]trim=end_frame=30,setpts=PTS-STARTPTS[i];[m][i]xfade=duration=1:offset=3.5,$V" -c:v libx264 -preset slow -crf 26 -movflags +faststart $O/giro.mp4
python3 -c "
from PIL import Image
for k in range(225): Image.open(f'$F/{k*4:04d}.png').convert('RGB').resize((540,960),1).save(f'$O/g/{k:03d}.webp',quality=50)
Image.open('$F/0000.png').save('$O/galaxia.webp',quality=80); Image.open('$F/0575.png').save('$O/giro.webp',quality=76)"
