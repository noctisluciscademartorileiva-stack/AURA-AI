# AURA AI — una plataforma para Windows y Android

AURA AI busca mantener una identidad y experiencia comunes en PC y móvil, con motores intercambiables, memoria controlable y soporte para tecnologías abiertas cuando sean compatibles.

## Licencia y apertura

- **Código propio:** MIT. Consulta `LICENSE`.
- **Open Source y Open Weights:** AURA prioriza bibliotecas, motores y modelos con código o pesos disponibles y licencias verificables.
- **Importante:** Open Weights no equivale automáticamente a Open Source. Los pesos, código, datasets y dependencias pueden tener condiciones distintas. Consulta `OPEN_SOURCE.md` y `OPEN_WEIGHTS_POLICY.md`.

La licencia MIT se aplica solo a los materiales que el proyecto tiene derecho a licenciar; los componentes de terceros mantienen sus licencias originales.

## Estado de Windows 0.5.11

- App Creator genera proyectos estructurados como JSON con archivos completos.
- Permite guardar hasta 25 archivos fuente en `Documentos/AURA AI Projects/<proyecto>`.\n- Incluye auditoría estática de rutas, tamaños y posibles secretos.\n- Añade compilación experimental para proyectos Node.js con `package-lock.json` y `scripts.build`, usando Docker Desktop. La instalación usa `npm ci --ignore-scripts`; build y pruebas se ejecutan sin red, con límites de recursos y sin capacidades adicionales. Requiere Docker instalado y abierto.
- Valida rutas, tamaño y bloquea ejecutables y scripts de instalación.
- Guardar archivos no ejecuta ni compila el código generado.

## Catálogo de modelos\n\nEl catálogo de candidatos está en `03_WINDOWS_DESKTOP/models-catalog.json` y se muestra en la sección Motores. Incluye enlaces a las fichas oficiales y licencia declarada; no descarga ni activa modelos automáticamente. Verifica siempre la revisión exacta y sus condiciones.\n\n## Estado actual

- Buscador abre DuckDuckGo; todavía no sintetiza fuentes dentro de AURA.
- Companion usa motores locales compatibles y contexto de memoria local.
- App Creator genera y guarda código fuente. La compilación aislada inicial solo admite proyectos Node.js compatibles con npm y Docker; Android/Gradle, Python y proyectos nativos todavía no se compilan automáticamente.
- Android incluye selección de GGUF e integración nativa llama.cpp en el código; hay que validar cada versión en CI y en dispositivos reales.
- Sincronización PC–Android por LAN requiere configuración inicial, misma red y aplicaciones abiertas.

## Compilar Windows

`npm install`, `npm run check:desktop` y `npm run build:win`.

## Android (APK ARM64 + x86_64)

El proyecto Android está en `02_ANDROID_SOURCE/`. El flujo `Build Android APK` usa Android SDK 35, NDK 27.2.12479018, CMake 3.22.1 y llama.cpp fijado a `v1.1.0`; compila para `arm64-v8a` y `x86_64`.

## Herramienta Python de auditoría del creador

AURA incluye `tools/aura_project_audit.py`, un análisis estático para revisar proyectos exportados. No ejecuta código generado. Ejecuta sus pruebas con:

```bash
python -m unittest discover -s tests -v
```

Auditar un proyecto:

```bash
python tools/aura_project_audit.py proyecto.json
```

## Documentación

- `OPEN_SOURCE.md`: alcance de MIT, apertura y componentes de terceros.
- `OPEN_WEIGHTS_POLICY.md`: criterios para modelos y motores abiertos.
- `CONTRIBUTING.md`: pautas de contribución.
