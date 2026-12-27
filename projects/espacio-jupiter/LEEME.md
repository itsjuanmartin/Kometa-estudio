# Caída a Júpiter (reel de 100 s, 9:16, sin voz, ASMR)
1. `mkdir -p build && curl -L -o build/jupiter.jpg https://images-assets.nasa.gov/image/PIA07782/PIA07782~orig.jpg` (mapa Cassini, NASA/JPL/Space Science Institute).
2. Compilador ISPC 1.25.3 (github.com/ispc/ispc/releases) → `bash compila.sh RUTA/bin/ispc`. Python: numpy, scipy, opencv-python-headless, pillow.
3. `bash render.sh FRAMES 1440` · `python3 sonido.py a.wav` · `python3 montaje.py FRAMES a.wav out/jupiter_reel.mp4`
- `motor.ispc`: nubes volumétricas, planeta, fluido, metal líquido, sonda. `escena.py`: cámara, tramos, rayos, casco. `tiempo.py`: guion de paradas, respiraciones y relámpagos. `RESP` = respiraciones (mueven a la vez vaho y sonido).
