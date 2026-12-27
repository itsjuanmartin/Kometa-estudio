#!/bin/bash
# render.sh DIR [ALTO] — 100 s en bloques de 48 fotogramas, 4 procesos; retoma si se corta
cd "$(dirname "$0")"; mkdir -p "$1"; seq 0 48 2399 | xargs -P4 -I{} bash -c "python3 escena.py --out $1 --h ${2:-1280} --threads 1 --range {} \$(({}+48)) > $1/log_{}.txt 2>&1"
echo "fotogramas: $(ls $1/f*.jpg | wc -l)"
