#!/bin/bash
# cola.sh v1 plano plano ...  (render en serie; registro en build/cola_v1.log)
V=$1; shift; cd $(dirname $0); mkdir -p build
for p in "$@"; do echo "== $p $(date +%H:%M:%S)" >> build/cola_$V.log; RH=720 python3 render.py $V $p 2>&1 | grep -v WARN | tail -2 >> build/cola_$V.log; done
echo "FIN $(date +%H:%M:%S)" >> build/cola_$V.log
