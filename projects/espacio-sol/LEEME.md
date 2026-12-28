# ¿Hacia dónde va el Sol? (short de «¿Y si te tocará a ti?»)
Bucle perfecto de 30 s, 1080x1920, sin voz.
- `texturas.py` → texturas; `escena.py render 0 900 n k` → `build/f/` (motor en `motor.cpp`); `sonido.py` → `build/audio.wav`; `montaje.py build/mudo.mp4` → textos; ffmpeg (crf 19, maxrate 26M, AAC 256k) → `out/YSTT_Sol.mp4`; `portada.py` → `out/portada_sol.jpg`.
- `hoja.sh` borra vistas previas y recompila el motor: no usarlo durante un render.
- Crédito obligatorio en la descripción: Texturas: Solar System Scope, CC BY 4.0. Tierra: NASA Blue Marble.
- `web.py`: los mismos planos sin textos para la página de Kometa.
