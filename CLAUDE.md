# Kometa Estudio — instrucciones para Claude

- Reglas de producción generales: `PIPELINE.md`.
- **Canal de historias de terror por partes (formato inspirado en @paralisisaldormir):** biblia y Serie 1 en `series/archivo-oscuro-biblia.md`. Copiamos la FÓRMULA, nunca tramas, personajes ni diseños de la cuenta de referencia.
- **vidIQ / Higgsfield / cualquier herramienta de pago: preguntar SIEMPRE antes de gastar créditos** (decir cuánto cuesta).
- **Excepción (19 dic 2026): ElevenLabs conectado (MCP) → usarlo SIN preguntar para efectos de sonido, ambientes, voces secundarias y recursos que suban la calidad.** El usuario NO quiere que se gasten esos créditos en guiones largos del narrador (eso lo genera él aparte).
- Prueba de estilo de LA CIRCULAR: `projects/ao-circular-test` (motor 3D propio, 0 créditos).
- **Idioma de los guiones: español neutro latino** (celular, muchacho, ustedes; nada de «vosotros», «móvil» o «chaval»). La voz se entrega en UN solo archivo (`GUION_VOZ.txt`): el usuario genera un MP3 por parte con una sola voz y Claude separa y monta las frases.
- **Antes de cada video: leer `series/APRENDIZAJE.md`** (lecciones del usuario + método) y `series/investigacion/`. Cada corrección del usuario se anota en APRENDIZAJE.md en el mismo turno.
- **Antes de entregar: `python3 tools/revisar.py <video> --project projects/<p>`** (pasada de imagen + pasada de audio: guion entendible ≥95 %, −14 LUFS). Los sustos van DESPUÉS de la palabra, nunca encima.
- Videos ya entregados y subidos NO se vuelven a renderizar salvo que el usuario lo pida: las mejoras se aplican a las siguientes partes.
