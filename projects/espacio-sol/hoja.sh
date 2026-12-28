#!/bin/bash
# hoja.sh t…  : previsualiza instantes en paralelo
cd "$(dirname "$0")"; rm -f build/p_*; export OMP_NUM_THREADS=1
g++ -O3 -march=native -ffast-math -fopenmp -shared -fPIC motor.cpp -o build/motor.so || exit 1
[ -f build/mapa.bin ] || OMP_NUM_THREADS=4 python3 -c "import escena; escena.init()"
printf '%s\n' "$@" | awk '{a[NR%4]=a[NR%4]" "$1} END{for(i in a)print a[i]}' | xargs -P4 -I{} sh -c 'python3 escena.py {}' 2>&1
python3 -c "
import cv2,glob,numpy as np
F=sorted(glob.glob('build/p_*.jpg')); I=[cv2.resize(cv2.imread(x),(360,640),interpolation=cv2.INTER_AREA) for x in F]; I+=[I[0]*0]*(-len(I)%6); cv2.imwrite('build/hoja.jpg',np.vstack([np.hstack(I[i:i+6]) for i in range(0,len(I),6)]))"
