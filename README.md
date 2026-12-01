# AURA AI — producto multiplataforma

**Una sola AURA, disponible en Windows y Android.** Consulta AURA_CORE/PLATFORM_CONTRACT.md para las reglas de identidad y compatibilidad.

# Estado de Windows 0.5.11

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

## AURA 0.5.10
- La exportación del creador valida todas las rutas antes de escribir.
- Rechaza rutas duplicadas, nombres reservados de Windows, archivos ejecutables y scripts de instalación.
- Escribe primero en una carpeta temporal y publica el proyecto al finalizar; no sobrescribe carpetas existentes.
- El código generado sigue sin ejecutarse ni compilarse automáticamente.

## AURA 0.5.11
- Supervisa el motor local cada 15 segundos y vuelve a detectar/reconectar si deja de responder.
- Si no hay motor conectado, reintenta la detección automáticamente.


## Android (primer objetivo: APK ARM64)
El proyecto Android está en `02_ANDROID_SOURCE/`. El flujo `Build Android APK` compila un APK de depuración para `arm64-v8a` y `x86_64`, usando Android SDK 35, NDK 27.2.12479018, CMake 3.22.1 y llama.cpp fijado a `v1.1.0`.

La primera entrega Android proporciona interfaz de chat, detección de servidores locales compatibles con la API OpenAI, selección y validación de cabecera GGUF y compila las bibliotecas nativas de llama.cpp. **La generación local directamente desde el GGUF seleccionado aún no está conectada a la interfaz**; el chat requiere un servidor compatible ya iniciado. No se presenta esta versión como inferencia GGUF autónoma en el teléfono.
