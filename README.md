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


## Android (APK ARM64 + x86_64)

El proyecto Android está en `02_ANDROID_SOURCE/`. El flujo `Build Android APK` usa Android SDK 35, NDK 27.2.12479018, CMake 3.22.1 y llama.cpp fijado a `v1.1.0`; compila para `arm64-v8a` y `x86_64`.

### Funciones implementadas en el código Android
- Chat Companion con historial local.
- Conexión con servidores compatibles con la API OpenAI (`/v1/chat/completions`) y detección de puertos locales habituales.
- Selección de archivos GGUF, validación de cabecera y carga mediante JNI/llama.cpp; generación local configurada para CPU.
- Modos Companion, Buscador (abre una búsqueda en el navegador) y Creador de apps (orienta la conversación a diseño y generación de código).
- Importación/exportación de conversaciones y memoria local.
- Sincronización periódica con AURA Windows por Wi-Fi, usando dirección y token de emparejamiento.

### Límites y estado de validación
- El motor GGUF está conectado al flujo de chat en el código, pero su compilación de la versión más reciente está pendiente de CI y su funcionamiento debe probarse en un teléfono real. La generación usa CPU; compatibilidad, velocidad y RAM dependen del modelo y del dispositivo.
- El modo Buscador abre DuckDuckGo; todavía no resume fuentes ni integra resultados dentro de AURA.
- El modo Creador produce respuestas y código en el chat; todavía no crea, compila ni instala APK/EXE autónomamente desde Android.
- La sincronización PC–Android requiere que ambos equipos estén en la misma red y que las dos aplicaciones permanezcan abiertas. No es sincronización por Internet ni garantiza emparejamiento automático sin configuración inicial.
- La sincronización LAN usa HTTP local: no expongas el puerto a Internet ni la uses en redes Wi-Fi no confiables.
- Un APK de depuración generado por CI no equivale a una versión firmada para distribución.


## Herramienta Python de auditoría del creador

AURA incluye `tools/aura_project_audit.py`, una herramienta de análisis estático para revisar el JSON de proyectos que genera App Creator antes de exportarlos. Comprueba rutas relativas, traversal, nombres reservados, extensiones ejecutables, duplicados, límites de tamaño y patrones comunes de secretos. **No ejecuta el código generado** y sus avisos de secretos son heurísticos, no una garantía de detección.

Ejecutar las pruebas desde la raíz del repositorio:

```bash
python -m unittest discover -s tests -v
```

Auditar un proyecto exportado:

```bash
python tools/aura_project_audit.py proyecto.json
```

## Transparencia y apertura del proyecto

El código fuente puede revisarse y las contribuciones pueden prepararse siguiendo el historial público de cambios. La licencia de distribución aún debe ser elegida por el titular del proyecto: hasta que se incorpore una licencia reconocida, no debe asumirse que terceros tienen permiso legal para redistribuir o publicar versiones modificadas. La apertura del código no elimina los requisitos de privacidad, seguridad, licencias de modelos ni leyes aplicables.
