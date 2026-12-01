# AURA AI 0.5.9 — Windows

## Mejoras
- App Creator genera proyectos estructurados como JSON con archivos completos.
- Permite guardar hasta 25 archivos fuente en `Documentos/AURA AI Projects/<proyecto>`.
- Valida rutas, tamaño y bloquea ejecutables y scripts de instalación.
- Guardar archivos no ejecuta ni compila el código generado.

## Estado
- Buscador abre DuckDuckGo; no sintetiza fuentes dentro de AURA.
- Companion usa motores locales compatibles y contexto de memoria local.
- App Creator genera y guarda código fuente, pero no instala dependencias ni compila proyectos autónomamente.
- llama.cpp/GGUF nativo y Android siguen pendientes.

## Compilar
`npm install` y `npm run check:desktop`, luego `npm run build:win`.
