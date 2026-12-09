# Estudio IA gratis (open-higgsfield-skills + Google Colab)

Las 37 skills están en `.claude/skills/`. Este directorio tiene una primera prueba lista para Google Colab **gratis** (GPU T4).

## Qué hay

| Archivo | Qué es |
|---|---|
| `kometa-prueba.manifest.json` | Manifiesto del corto de prueba (30 s, 4 planos, nivel borrador, narración en español) |
| `colab/kometa-prueba-google-colab/kometa-prueba.ipynb` | El cuaderno: instala ComfyUI, descarga los modelos y renderiza todo |
| `colab/kometa-prueba-google-colab.zip` | El mismo paquete en un zip |

## Cómo lanzarlo (gratis)

1. Crea una cuenta en https://huggingface.co y un token de lectura (Settings → Access Tokens).
2. Acepta la licencia en la página de cada modelo con candado (FLUX 3 Klein, LTX-2.5, Gemma…). Sin aceptarlas, esas descargas fallan.
3. Abre https://colab.research.google.com → Subir → `kometa-prueba.ipynb`.
4. Entorno de ejecución → Cambiar tipo → **GPU T4** (es la gratuita).
5. En la llave 🔑 (Secretos) añade `HF_TOKEN` con tu token y dale acceso al cuaderno.
6. En la celda 1 deja `MODE = "package"` y `OUTPUT = "drive"`.
7. Entorno de ejecución → **Ejecutar todo**. Al acabar, los resultados quedan en tu Google Drive.

## Límites del Colab gratis (léelo)

- **Descargas enormes:** los modelos del nivel borrador suman unos **120 GB**. El disco del Colab gratis ronda los 80–110 GB, así que puede no caber todo.
- **El vídeo LTX probablemente no entre:** su codificador de texto Gemma pesa 26 GB y el T4 tiene 16 GB de VRAM y unos 12 GB de RAM.
- **Las imágenes (FLUX Klein) sí son realistas** en un T4.
- **La sesión gratis se corta** (unas horas como máximo, o antes si no usas el cuaderno). Si vuelves a ejecutar, retoma lo pendiente, pero repite las descargas.
- **Nada de esto se ha probado en un Colab real:** el repo solo lo probó contra un ComfyUI simulado.
- `t5-base.safetensors` (efectos de sonido) no tiene enlace de descarga: ese trabajo fallará.

Si algo falla, copia el error de la celda (o `/content/comfyui.log`) y pégaselo a Claude.

## Con un PC con gráfica NVIDIA de 16 GB o más

Es la vía más fiable y sin límites:

1. Instala ComfyUI y arráncalo en `http://127.0.0.1:8188`.
2. Clona este repo, `export COMFY_URL=http://127.0.0.1:8188` y abre Claude Code dentro.
3. Pide «ejecuta comfyui-preflight para el nivel borrador» y después «usa video-director para…».
