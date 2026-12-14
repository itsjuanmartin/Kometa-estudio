# Notas para Claude

## Material de estudio de GTL (Gabinete Técnico Legal, asesoría energética)

El usuario acaba de incorporarse a GTL y usa estos artefactos de forma habitual para comprobar que entiende la empresa. Mantenlos al día y amplíalos cuando aporte material nuevo (más páginas del manual, notas, procesos, nombres de personas, etc.).

| Artefacto | Archivo en el repo | Enlace |
|---|---|---|
| Guía de GTL (organigrama interactivo, recorrido del cliente, calendario, glosario, mini test) | `gtl-guia/index.html` | https://claude.ai/artifact/Tin3jXubQrfJrt7BTYsAYn (slug `d862dc6a-ffae-42bc-86c3-7680aa3a6ef7`) |
| Examen de GTL (test de opción única con nivel Básico y Difícil, corrección inmediata, repaso de fallos) | `gtl-examen/index.html` | https://claude.ai/artifact/CeZ7uXGseAARWsg8BNAaeQ (slug `5e52d6bd-365a-4e6b-98a7-af2e1f709155`) |

Cómo trabajar con ellos:

- Edita el archivo del repo y republícalo con `publish_files` sobre el mismo slug (pide antes la versión con `get_artifact`). No crees artefactos nuevos para el mismo fin.
- Las preguntas del examen están en los arrays `BANK` (nivel básico) y `HARD` (nivel difícil) de `gtl-examen/index.html`: `[sección, pregunta, opciones, índice correcto, explicación]`. Añade preguntas nuevas ahí, basadas solo en lo que diga el material del usuario.
- Fuente actual: las 11 páginas del "Manual de Organización Interna" fotografiadas por el usuario. Tiene correcciones a mano que prevalecen sobre el texto impreso: el Informe Periódico de Gestión es cada "dos meses o mes y medio" (no mensual), los Resúmenes Energéticos son anuales y MAES = Medidas de Ahorro Energético.
- Escribe en español.
