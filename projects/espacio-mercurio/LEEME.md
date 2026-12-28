# Mercurio: ¿te quemas o te congelas? (reel de 100 s)
Motor propio de suelo sin aire (cráteres, rocas, hielo, Sol). Sirve también para la Luna, Plutón o Europa cambiando mapa, relieve y luz.
1. `build/mapa.jpg`: mapa PIA17386 de la NASA. `python3 relieve.py` crea el relieve. `bash compila.sh RUTA_ISPC` compila el motor. Necesita `../espacio-jupiter/build/tex.npz`.
2. `bash render.sh DIR 1440` (retoma si se corta) · `python3 sonido.py a.wav` · `python3 montaje.py DIR a.wav out/mercurio_reel.mp4`
3. Guion y tiempos en `tiempo.py`; tomas en `escena.py`; rótulos y gráficas en `montaje.py`.
