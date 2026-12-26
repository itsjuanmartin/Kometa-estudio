#!/bin/bash
# render.sh DIR — cola de bloques en 4 procesos; al relanzar retoma donde quedó
cd "$(dirname "$0")"; mkdir -p "$1"; export D=$1
{ for ((f=144;f<312;f+=21)); do echo $f $((f+21)); done; for ((f=0;f<144;f+=24)) ; do echo $f $((f+24)); done; for ((f=312;f<456;f+=24)); do echo $f $((f+24)); done; } |
 xargs -P4 -L1 bash -c 'python3 escena.py --out "$D" --range $0 $1 --threads 1 --scale .8 --spp $(( $0>=144 && $0<312 ? 10 : 12 )) > "$D/log_$0.txt" 2>&1'
echo "fotogramas: $(ls $D/f*.jpg | wc -l) / 456"
