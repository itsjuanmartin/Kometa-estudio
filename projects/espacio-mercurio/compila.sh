#!/bin/bash
# compila.sh RUTA_ISPC → build/motor.so
cd "$(dirname "$0")"; "$1" -O3 --target=avx2-i32x8 --math-lib=fast --opt=fast-math --pic motor.ispc -o build/motor.o 2>&1 | grep -A3 Error; gcc -shared -o build/motor.so build/motor.o -lm
