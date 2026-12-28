# Kometa · videos de venta suave (@kometasym)
- `Kometa_Loop`: 15 s exactos, empalme continuo (imagen y sonido), sin música.
- `Kometa_Curiosidad_Urano`: 36,6 s. 24 s de curiosidad y luego el giro: «Un huevo podrido te tuvo aquí 25 segundos → eso se llama gancho → Kometa».
- El reel que sale en el celular es una salida REAL de Kometa (`m/agujero.mp4` de `gh-pages`). Urano y el sistema solar son del estudio: no decir que los hizo Kometa.
- El precio no sale en el video (cambia el 6 de enero): va solo en la web.

Rehacer (numpy, scipy, opencv-python-headless, playwright):
1. `mkdir -p build/ag build/gal`; extraer fotogramas a 30 fps `%04d.jpg` de `m/agujero.mp4` (→ `ag`) y los primeros 14 s de `m/galaxia.mp4` (→ `gal`), rama `gh-pages`.
2. `g++ -O3 -march=native -ffast-math -fopenmp -shared -fPIC urano.cpp -o build/urano.so` · `python3 urano.py render 0 727`
3. `node capas.mjs loop render` · `node capas.mjs urano render` (solo hace los fotogramas que faltan)
4. `python3 sonido.py loop build/loop.wav` · `python3 sonido.py urano build/urano.wav` · unir con ffmpeg (crf 17, aac 256k).

## Historias con voz (torpedo y veinte)
- `Kometa_Historia_Torpedo` 48,3 s y `Kometa_ArchivoOscuro_20min` 43,8 s: voz ya grabada de ep01 y ao-001 recortada (sin voz nueva), escenas en vertical en `historias/*.js`. La venta entra al final, sin voz.
- La página de Kometa lleva de todo un poco de los otros canales, siempre hacia el sistema. Solo Instagram por ahora.
- El reel del celular es salida real de Kometa: `agujero` en torpedo y `ahorro` (→ `build/ah`, 30 fps, 1080x1920) en veinte.
Rehacer: `python3 historias/prepara.py` → `node ../../render.mjs --project build/p_X --workers 4 --format jpeg --out build/X.f.mp4` → fotogramas a `build/X_f/%04d.jpg` → `node capas.mjs X render` → `python3 historias/sonido.py X build/X.wav` (música: `tools/music_lib.py fetch`; `MUSICA=` para otra carpeta) → ffmpeg con loudnorm a −14. Portada: `node capas.mjs X prueba -1`.
