# AURA AI Python Core

Núcleo Python modular de AURA AI. Es una primera implementación funcional y extensible, no un modelo fundacional entrenado desde cero.

## Qué incluye
- API HTTP local compatible con mensajes tipo OpenAI: `POST /v1/chat/completions`.
- Adaptadores para Ollama y servidores OpenAI-compatible (por ejemplo llama.cpp server).
- Catálogo declarativo de modelos con licencia, formato, procedencia y estado.
- Búsqueda web extensible: DuckDuckGo HTML y SearXNG configurable, paginación y agregación. Los topes impuestos por AURA son configurables y, por defecto, no limitan páginas, resultados por página, tamaño de respuesta, cuerpo HTTP ni tokens; cada proveedor, modelo y dispositivo conserva sus propios límites reales.
- API de estado, modelos y búsqueda.
- Solo biblioteca estándar de Python; no requiere dependencias para arrancar.

## Ejecutar

### Interfaz gráfica de escritorio (Windows / PC)

Desde `AURA_PYTHON`, instala el núcleo y ejecuta `python -m aura_ai.desktop` (o `aura-ai-desktop`). La interfaz Tkinter inicia el núcleo local, consulta `GET /v1/models/available` y permite chatear con el proveedor configurado o con un GGUF local validado. Los modelos que solo aparecen como candidatos se muestran como información, no como modelos instalados. La interfaz usa la misma API y la misma identidad que Android.

```bash
python -m aura_ai --host 127.0.0.1 --port 8765
```
Abre `http://127.0.0.1:8765/health`.

Configura un motor:
- Ollama: `AURA_OLLAMA_URL=http://127.0.0.1:11434`, `AURA_OLLAMA_MODEL=qwen2.5:1.5b`
- API compatible: `AURA_OPENAI_BASE_URL=http://127.0.0.1:8080/v1`, `AURA_OPENAI_MODEL=local-model`
- Búsqueda SearXNG: `AURA_SEARXNG_URL=https://tu-instancia.example`

Ejemplo de chat:
```bash
curl -X POST http://127.0.0.1:8765/v1/chat/completions -H "Content-Type: application/json" -d "{\"model\":\"auto\",\"messages\":[{\"role\":\"user\",\"content\":\"Hola AURA\"}]}"
```
Búsqueda:
```bash
curl -X POST http://127.0.0.1:8765/v1/search -H "Content-Type: application/json" -d "{\"query\":\"modelos GGUF abiertos\",\"pages\":2}"
```

## Modelos y licencias
El catálogo es un índice de candidatos, no descarga pesos ni implica que estén integrados. Revisa licencia y ficha exacta antes de descargar o redistribuir. Open Weights no significa automáticamente Open Source. Los pesos grandes deben descargarse por separado desde sus fuentes oficiales.

## Seguridad y privacidad
El servidor enlaza a localhost por defecto. No lo publiques directamente en Internet. Los proveedores remotos reciben las consultas enviadas a ellos; usa motores locales si no quieres transmitir prompts. Protege cualquier acceso remoto con autenticación y una red de confianza.

## Límites y rendimiento

Por defecto, AURA no impone un máximo propio a páginas de búsqueda, resultados por página, bytes de respuesta, tamaño del cuerpo HTTP ni tokens de salida. El Modo de búsqueda ilimitado puede activarse por chat; quita solo los topes propios de búsqueda y conserva los límites de tokens del chat. La app solicita 0 tokens máximos por defecto (sin un techo adicional impuesto por AURA) y permite establecer un máximo positivo por solicitud. En Ollama se envía num_predict=-1; en servidores OpenAI-compatible se omite max_tokens cuando no se especifica. El servidor/modelo puede aplicar sus propios valores predeterminados o límites. En Windows y Android puedes elegir páginas, resultados por página y tokens solicitados.

Para ahorrar recursos, define variables de entorno antes de iniciar el núcleo: `AURA_MAX_SEARCH_PAGES`, `AURA_MAX_RESULTS_PER_PAGE`, `AURA_MAX_RESPONSE_BYTES`, `AURA_MAX_HTTP_BODY_BYTES`, `AURA_MAX_TOKENS` y `AURA_MAX_QUERY_CHARS`. Un valor `0` o variable ausente significa que AURA no impone ese tope. El endpoint local `/v1/config` también acepta un objeto `limits` con esos nombres para configurar límites durante la sesión.

Esto no elimina restricciones reales del buscador o API, el contexto máximo del modelo, sus políticas, cuotas del proveedor, tiempos de espera, conexión, RAM/VRAM, CPU, almacenamiento ni condiciones de licencia. “Sin tope de AURA” no significa capacidad físicamente infinita. Si un motor rechaza una cantidad, AURA debe mostrar el error y permitir reducirla. Un dispositivo con poca memoria puede necesitar límites explícitos.


### Cambiar límites hablando con AURA

En el chat de AURA (Windows o Android) puedes enviar instrucciones como:

- «Busca en 50 páginas y trae 100 resultados por página».
- «Aumenta la salida a 16.000 tokens».
- «Activa el modo ahorro de memoria».
- «Quita los límites propios de AURA».\n- «Activa el modo de búsqueda ilimitado».\n- «Desactiva el modo de búsqueda ilimitado».
- «Restablece los límites predeterminados».
- «Muéstrame los límites actuales».

Los cambios se guardan localmente para el núcleo de cada instalación. En Android se guardan en el almacenamiento privado de la app. En Windows se guardan en la carpeta de configuración del usuario. El chat confirma los cambios reconocidos; no se ejecutan instrucciones ambiguas. Los cambios hechos en un dispositivo no se sincronizan automáticamente con el otro en esta versión.

## Licencia
Código propio de este núcleo bajo MIT, sujeto al archivo LICENSE de la raíz. Las dependencias, modelos, pesos y servicios externos mantienen sus propias licencias.


## Agente autónomo Python (experimental)

AURA incluye ahora un agente orientado a objetivos, no solo un chat. El modelo configurado propone acciones estructuradas y el núcleo Python las ejecuta y devuelve un registro verificable:

- Explorar el espacio de trabajo (list_files).
- Leer archivos (read_file).
- Crear y modificar archivos (write_file), conservando una copia .aura-backup antes de sobrescribir.
- Ejecutar scripts Python escritos por el agente dentro del espacio de trabajo (run_python), con tiempo máximo configurable por ejecución.\n- Instalar paquetes Python con pip dentro del espacio de trabajo (install_package), sin modificar el entorno global de la aplicación.\n- Ejecutar la suite fija de pruebas Python (run_python_tests).
- Iterar entre planificación, herramientas y revisión hasta terminar o alcanzar el máximo de pasos de esa ejecución.
- Memoria local persistente entre ejecuciones: puede guardar notas y recuperar recuerdos relevantes; también registra resúmenes de objetivos completados.

### API del agente

- GET /v1/agent/status: muestra disponibilidad, espacio de trabajo y herramientas.
- La memoria se guarda en `.aura/agent_memory.json` dentro del espacio de trabajo y no se envía a la nube salvo que el proveedor del modelo reciba el contexto recuperado durante una ejecución.
- POST /v1/agent/run: recibe {"goal":"...","max_steps":6} y ejecuta el ciclo autónomo.

El espacio de trabajo predeterminado es ~/.aura-ai/workspace; se puede cambiar con AURA_AGENT_WORKSPACE. La API solo escucha en localhost de forma predeterminada. Se necesita configurar un modelo compatible (Ollama o API OpenAI-compatible) para que el agente pueda razonar.

### Alcance real y seguridad

Esta es una primera versión funcional del agente, no una AGI ni una IA que se entrena o aprende por sí sola sin supervisión. Puede planificar y ejecutar herramientas locales limitadas, pero no tiene acceso irrestricto al sistema, credenciales ni a todos los archivos del dispositivo. Puede ejecutar código Python propuesto por el modelo y descargar paquetes mediante pip al directorio local del agente; esto permite ejecutar código con los permisos del usuario y debe usarse solo en un equipo y proyecto de confianza. No dispone de una terminal general arbitraria. Estas barreras evitan que un error o una instrucción maliciosa borre datos o comprometa el equipo. El usuario puede ampliar el catálogo de herramientas deliberadamente.

El número de pasos por ejecución se puede solicitar entre 1 y 12; el límite protege contra bucles infinitos y consumo accidental. La memoria, el hardware, el proveedor y el modelo siguen imponiendo límites reales.

#### Extensiones persistentes y reconstrucción de instaladores

El agente dispone de las herramientas `create_extension`, `list_extensions` y `run_extension`. Las extensiones se guardan como archivos Python en `extensions/` dentro del espacio de trabajo persistente de AURA, se pueden enumerar y volver a cargar en ejecuciones posteriores. Antes de sobrescribir una extensión se conserva una copia de respaldo. Ejecutarlas equivale a ejecutar código local con los permisos del usuario: instala y usa solo extensiones de confianza.

También existe la herramienta explícita `build_app{target}` para reconstruir desde un checkout local completo del repositorio. Configura `AURA_PROJECT_ROOT` con la ruta absoluta a la raíz del repositorio AURA:
- `build_app` con target `android`: ejecuta `assembleDebug` y comprueba que exista el APK debug.
- target `windows`: ejecuta el script `npm run build:win` y genera los paquetes Windows definidos en `package.json`.
- target `both`: intenta ambos builds disponibles en el equipo.

El build Windows requiere Windows, Node.js/npm y las dependencias del proyecto. El build Android requiere JDK 17, Android SDK, Android SDK Build Tools y Gradle o un Gradle Wrapper configurado. Si faltan herramientas o el proyecto fuente no está presente, AURA devuelve un error en lugar de fingir que compiló. Esta función no instala automáticamente el APK/EXE ni sustituye una versión ya instalada. La compilación en Android no puede producir un EXE Windows, y la compilación Windows necesita el toolchain Android para generar APK.

Ejemplos desde el chat:
- «AURA ejecuta: guarda una extensión Python llamada conversor que convierta unidades y añade pruebas».
- «AURA ejecuta: enumera mis extensiones y ejecuta conversor.convertir con estos argumentos».
- «AURA ejecuta: reconstruye el APK de Android».
- «AURA ejecuta: reconstruye el EXE de Windows».
- «AURA ejecuta: reconstruye APK y EXE».

El modo de autodesarrollo puede crear y probar extensiones, pero no debe modificar silenciosamente el código fuente central ni publicar instaladores. Revisa los cambios y los resultados de build antes de distribuirlos.

## Licencias

El repositorio mantiene MIT, tal como se había confirmado anteriormente. MIT permite usar, modificar, distribuir y vender el código, conservando el aviso de copyright y licencia. No existe una forma legítima de borrar las licencias de bibliotecas, modelos o pesos de terceros: cada componente conserva sus propios términos. AURA no descarga ni incorpora pesos automáticamente.


Desde el chat de Windows o Android puedes invocarlo escribiendo `AURA ejecuta: <objetivo>`. Por ejemplo: `AURA ejecuta: revisa mi proyecto, encuentra errores y crea un informe`. El comando delega el objetivo al agente Python local y muestra las acciones ejecutadas. No se ejecuta en mensajes normales; requiere el prefijo explícito.


## Una sola mente: AURA AI

Windows y Android usan el mismo núcleo Python, el mismo proveedor/modelo configurado por cada instalación y una identidad central definida en `aura_ai/identity.py`. El chat, Companion, el agente autónomo y el modo creador comparten esa identidad. El agente recibe también las notas de memoria activas que la interfaz le comparte, además de su memoria local persistente.

En Android, los comandos explícitos del agente (`AURA ejecuta:` y las peticiones de autodesarrollo) se reconocen incluso cuando está seleccionado el modo Buscador. En Windows, el chat envía las memorias activas al agente. Las memorias de la interfaz siguen sincronizándose entre PC y teléfono mediante la función de sincronización existente cuando ambos dispositivos están conectados y configurados; no significa que los archivos de extensiones locales se copien automáticamente entre dispositivos ni que exista una nube siempre activa.

Los modos son capacidades de una misma AURA, no inteligencias independientes. El proveedor de modelo y los recursos disponibles pueden diferir entre PC y Android según el hardware y la configuración de cada dispositivo.

## Respuestas en tiempo real y autodesarrollo

- El endpoint POST /v1/chat/completions acepta stream=true y devuelve fragmentos progresivos mediante Server-Sent Events para proveedores Ollama y OpenAI compatibles que admitan streaming.
- El endpoint POST /v1/agent/self-develop activa explícitamente el modo de autodesarrollo del agente Python. También se puede usar /v1/agent/run con self_develop=true.
- En ese modo, AURA revisa su espacio de trabajo, crea capacidades Python reutilizables en extensions/, puede cargarlas y ejecutarlas mediante run_extension, instalar paquetes, escribir pruebas, ejecutarlas y corregir errores dentro del espacio de trabajo. Se permiten hasta 30 pasos por ejecución.
- Este mecanismo crea y mejora extensiones del espacio de trabajo; no modifica automáticamente el código empaquetado de Windows/Android ni actualiza la aplicación instalada. Para incorporar cambios al núcleo, deben revisarse e integrarse en el repositorio y generar una nueva compilación.
- Los scripts Python se ejecutan con los permisos del usuario que ejecuta AURA. Las extensiones se ejecutan con los mismos permisos del proceso. No existe aislamiento fuerte: usa únicamente proyectos y paquetes de confianza, no expongas credenciales y conserva copias de seguridad.
- En Windows y Android también puedes escribir directamente en el chat: «AURA AI, desarróllate por ti misma» o «AURA ejecuta: crea una extensión Python para ...». El cliente envía la solicitud al agente Python.\n\nEjemplo: enviar a /v1/agent/self-develop el objetivo «AURA AI, desarróllate por ti misma: analiza tus extensiones, crea una herramienta Python útil, añade pruebas y verifica que funcione», con max_steps=20.


## Aprendizaje continuo y entrenamiento

Consulta [LEARNING_SYSTEM.md](LEARNING_SYSTEM.md) para ver los módulos de aprendizaje, entrenamiento neuronal y LoRA, aprendizaje supervisado/no supervisado y por refuerzo, RAG con grafo de conocimiento, adaptadores multimodales, dependencias opcionales y endpoints de la API.


## Acceso sin cuotas internas al motor y modelos

AURA no aplica cuotas por número de mensajes ni por número de sesiones. Si `max_tokens` se omite o se envía como `0`, el núcleo no impone un máximo de salida: para Ollama solicita `num_predict=-1` y para APIs OpenAI-compatible omite el campo `max_tokens`, dejando que el servidor/modelo aplique su propia configuración. Se puede seguir indicando un máximo explícito por solicitud. Un valor positivo en `AURA_MAX_TOKENS` activa voluntariamente un tope local.

El entrenamiento Python ya no recorta por código el número de épocas, pasos de RL, tamaño de lote ni longitud de secuencia solicitados; siguen siendo necesarios valores positivos y la memoria, VRAM, almacenamiento, tiempo, arquitectura y runtime disponible pueden detener o hacer inviable el trabajo. La ejecución del agente conserva límites de seguridad contra ciclos y acciones destructivas. No se eluden cuotas de servicios de pago, autenticación, licencias ni límites de proveedores.


## Chat adulto (+18) y generación multimodal

El endpoint `POST /v1/chat/completions` admite `adult_mode: true` y `age_confirmed: true`. El modo es opt-in por solicitud y requiere que el usuario declare tener 18 años o más; esta declaración no constituye verificación legal de edad. Permite un tono maduro y conversaciones no gráficas sobre relaciones, sexualidad y salud sexual. No es un modo sin reglas ni permite contenido sexual explícito, explotación, coerción o sexualización de menores.

Ejemplo:
```json
{"model":"auto","adult_mode":true,"age_confirmed":true,"messages":[{"role":"user","content":"Hablemos de relaciones adultas con naturalidad."}]}
```

Generación local de imágenes:
- `POST /v1/images/generations` con `model`, `prompt`, `output_name` opcional y `local_files_only` (por defecto true).
- Usa Diffusers/PyTorch y guarda PNG en `~/.aura-ai/media` (o `AURA_MEDIA_DIR`).

Generación local de vídeos:
- `POST /v1/videos/generations` con `model`, `prompt`, `output_name` opcional, `fps` y `local_files_only`.
- Usa una pipeline compatible de Diffusers y exporta MP4 con imageio-ffmpeg.

Estas rutas requieren modelos locales compatibles y dependencias opcionales instaladas. El servidor devuelve la ruta local del archivo; no incluye pesos ni garantiza que cualquier modelo funcione con cualquier pipeline. Los resultados deben ser no explícitos. El tamaño/velocidad dependen de RAM/VRAM, GPU, duración y modelo. No se descargan pesos automáticamente salvo que el usuario cambie explícitamente `local_files_only` a false.


## Persistencia de proveedor

El núcleo guarda localmente el modo, la URL y el nombre del modelo activo en `provider.json` para restaurarlos al reiniciar. Las claves API no se guardan en ese archivo: configúralas mediante `AURA_OPENAI_API_KEY` o vuelve a introducirlas tras reiniciar. Las variables de entorno del proveedor tienen prioridad sobre la configuración guardada.


### Selección de modelo por solicitud

Con Ollama y servidores OpenAI-compatible, el campo `model` de una solicitud de chat puede seleccionar un modelo distinto al predeterminado. El valor `auto` utiliza el modelo configurado. El runtime debe tener descargado y disponible el modelo solicitado.


### Puente Android

El puente Android usa la misma configuración persistente del núcleo. Puede seleccionar Ollama explícitamente o utilizar un endpoint OpenAI-compatible; guarda únicamente URL y nombre del modelo. Las claves API permanecen en memoria durante la sesión y deben volver a proporcionarse después de reiniciar.

Al iniciar el puente con `start(config_dir=...)` sin pasar un endpoint, AURA restaura el proveedor guardado en ese directorio en lugar de reemplazarlo por una URL predeterminada. Para cambiar el proveedor durante el arranque, pasa `endpoint` explícitamente. Las claves API no se restauran desde disco y deben volver a introducirse.

## Local GGUF model discovery

AURA exposes `GET /v1/models/local` to scan local GGUF files. Set
`AURA_MODEL_DIRS` to one or more model directories separated by the platform
path separator, or place models in `~/.aura-ai/models`. The endpoint validates
the GGUF magic bytes and basic version/header counts, then reports file paths,
sizes, and whether `llama-cpp-python` is importable.

This is discovery and header validation only: it does not load model weights or
prove that a model fits available RAM/VRAM. Actual inference still requires a
compatible llama.cpp runtime, a supported build for the target platform, and
hardware with enough memory. Model weights and their licenses must be checked
at the exact upstream revision.


### Local GGUF inference (optional runtime)

Install the optional CPU/runtime package from the `AURA_PYTHON` directory with
`python -m pip install -e ".[gguf]"`. On some systems, building
`llama-cpp-python` requires a compiler and platform-specific CMake settings;
GPU acceleration is not assumed.

Place a validated `.gguf` file under `~/.aura-ai/models` or configure
`AURA_MODEL_DIRS` with one or more model directories. Query
`GET /v1/models/local`, then send the returned model `path` as the
`model` value in `POST /v1/chat/completions`. AURA routes that explicit
GGUF selection to the local llama.cpp runtime for both normal and streaming
chat. Other requests using `model: "auto"` continue to use the configured
Ollama or OpenAI-compatible provider.

The GGUF file must be a complete compatible model with a supported chat
template. Header validation is not a guarantee that the model loads: memory,
context size, architecture support, tokenizer/template and the installed
llama.cpp build determine whether inference succeeds. AURA caches only the
most recently loaded GGUF model in process memory. Set
`AURA_GGUF_CONTEXT` and `AURA_GGUF_THREADS` to tune the local runtime.
