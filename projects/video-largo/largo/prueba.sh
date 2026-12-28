#!/bin/bash
# prueba.sh v1 plano plano ...  -> hoja de contacto en scratchpad/hoja.jpg (3 fotogramas por plano, RH=360)
V=$1; shift; D=/tmp/claude-0/s/074450258894/scratchpad/prueba; mkdir -p $D
for p in "$@"; do rm -rf $D/$p; PRUEBA=$D RH=${RH:-360} python3 $(dirname $0)/render.py $V $p 2>&1 | grep -v WARN | grep -iv "^$p " | tail -3; done
python3 - "$D" "$@" <<'PY'
import sys,cv2,numpy as np,glob
d=sys.argv[1]; rows=[]
for p in sys.argv[2:]:
    fs=sorted(glob.glob(f'{d}/{p}/*.jpg'))[:3]; im=[cv2.resize(cv2.imread(f),(426,240)) for f in fs]
    while len(im)<3: im.append(np.zeros((240,426,3),np.uint8))
    r=np.hstack(im); cv2.putText(r,p,(8,22),0,.6,(0,255,255),2); rows.append(r)
cv2.imwrite('/tmp/claude-0/s/074450258894/scratchpad/hoja.jpg',np.vstack(rows))
PY
