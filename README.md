# AURA AI — una plataforma para Windows y Android

AURA AI comparte una identidad y una experiencia de conversación entre PC y móvil, con motores intercambiables, memoria controlable y prioridad por tecnologías abiertas cuando sus licencias y requisitos lo permiten.

## Licencia y apertura

- **Código propio:** MIT. Consulta `LICENSE`.
- **Open Source y Open Weights:** se priorizan bibliotecas, motores y modelos con código o pesos disponibles y licencias verificables.
- **Importante:** Open Weights no equivale automáticamente a Open Source. Los pesos, el código, los datasets y las dependencias pueden tener condiciones distintas. Consulta `OPEN_SOURCE.md` y `OPEN_WEIGHTS_POLICY.md`.

La licencia MIT solo cubre los materiales que el proyecto tiene derecho a licenciar; los componentes de terceros mantienen sus licencias originales.

## AURA Base y AURA Python Engine

El núcleo incluye `AURA Base` (`aura-base-0.1`), un perfil de modelo portable que mantiene la identidad y las instrucciones de AURA, y `AURA Python Engine`, una capa de inferencia intercambiable. El motor se conecta a Ollama o a cualquier servidor compatible con la API de chat de OpenAI; un servidor llama.cpp configurado con su API compatible también puede usarse como backend.

- Estado del motor: `GET /v1/engine/status`.
- Descubrimiento unificado para PC y Android: `GET /v1/models/available` devuelve catálogo, GGUF locales validados y estado del motor en un único contrato (`AURA_CORE/MODEL_DISCOVERY_API.md`). Los candidatos del catálogo no se consideran instalados y no se descargan modelos sin acción explícita.
- El chat normal usa el motor AURA Base automáticamente.
- La inferencia progresiva usa el mismo motor y backend.
- El perfil AURA Base es código MIT; **no incluye pesos neuronales propios ni es un nuevo LLM entrenado**. Los pesos deben descargarse/configurarse por separado y conservar su licencia.
- No existe inteligencia, memoria de contexto ni generación literalmente ilimitadas: el motor evita imponer un techo adicional de contexto en esta capa, pero los límites reales dependen del backend, modelo, RAM/VRAM y configuración.

## Funciones principales

- **Buscador:** consulta DuckDuckGo desde AURA y sintetiza los fragmentos obtenidos con el motor de IA conectado, tanto en Windows como en Android. Las respuestas incluyen referencias numeradas a los resultados; AURA no afirma haber leído páginas completas si solo recibió sus fragmentos.
- **Companion:** chat con motores locales compatibles y contexto de memoria local.
- **Creador de apps:** genera proyectos estructurados. En Windows puede guardar archivos y realizar una compilación experimental aislada de proyectos Node.js compatibles con npm y Docker.
- **Agente Python:** puede ejecutar tareas Python, instalar paquetes en su entorno de trabajo, guardar recuerdos y crear/probar extensiones. El código del agente se ejecuta con los permisos del usuario; no es un sandbox de seguridad fuerte.
- **Motores locales:** Android incluye selección de modelos GGUF e integración nativa con llama.cpp. La compatibilidad real depende del modelo, memoria disponible y arquitectura del dispositivo.
- **Streaming:** el chat puede mostrar respuestas progresivamente con proveedores HTTP compatibles; no todas las rutas nativas locales transmiten tokens progresivamente.

## Creador de apps en Android

- El modo Crear apps genera un proyecto estructurado como JSON y valida las rutas y tamaños de los archivos.
- Permite exportar hasta 25 archivos fuente en un ZIP mediante el selector de documentos de Android.
- Añade archivos de información, instrucciones y pruebas cuando el modelo los proporciona.
- La exportación entrega código fuente: **no significa que el proyecto haya sido compilado, probado ni convertido automáticamente en APK/EXE**.
- La compilación de AURA para Android se realiza en CI. La compilación de proyectos arbitrarios Android/Gradle, Python o nativos desde el propio teléfono todavía no está implementada.

## Sincronización PC–Android

- La sincronización de conversación y recuerdos funciona por LAN.
- Requiere que ambos dispositivos estén en la misma red, que AURA esté abierta en ambos y una configuración inicial de dirección y código.
- Después de esa configuración, AURA intenta sincronizar automáticamente cada 15 segundos y vuelve a intentar cuando pierde la conexión.
- No es una nube permanente: no sincroniza cuando las aplicaciones están cerradas ni garantiza sincronización fuera de la red local.

## Windows

El proyecto de escritorio está en `03_WINDOWS_DESKTOP/`.

Para compilar en Windows:

```bash
npm install
npm run check:desktop
npm run build:win
```

La compilación aislada del Creador en Windows es experimental y requiere Docker Desktop instalado y abierto. Solo admite proyectos Node.js con `package-lock.json` y un script `build`; instala con `npm ci --ignore-scripts` y ejecuta build/pruebas sin red y con límites de recursos. Guardar archivos no ejecuta ni compila el código generado.

## Android (APK ARM64 + x86_64)

El proyecto Android está en `02_ANDROID_SOURCE/`. El flujo `Build Android APK` usa Android SDK 35, NDK 27.2.12479018, CMake 3.22.1 y llama.cpp fijado a `v1.1.0`; compila para `arm64-v8a` y `x86_64`.

## Pruebas Python

AURA incluye pruebas del núcleo Python y una herramienta de auditoría estática para proyectos exportados:

```bash
python -m unittest discover -s AURA_PYTHON/tests -v
python tools/aura_project_audit.py proyecto.json
```

La auditoría no ejecuta el código del proyecto generado.

## Documentación

- `AURA_CORE/`: identidad, formatos de conversación/memoria y contrato multiplataforma.
- `OPEN_SOURCE.md`: alcance de MIT y componentes de terceros.
- `OPEN_WEIGHTS_POLICY.md`: criterios para modelos y motores abiertos.
- `CONTRIBUTING.md`: pautas para contribuir.
