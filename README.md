# AURA AI 0.5.8 — Windows

## Cambios de esta versión
- Enrutador desde Inicio: detecta solicitudes de búsqueda, creación de aplicaciones o conversación y las envía al modo correspondiente.
- Companion con contexto de memoria local: incorpora hasta 12 recuerdos recientes en el contexto del asistente.
- La conexión automática de motores existentes se mantiene.

## Estado honesto de funciones
- Buscador: abre DuckDuckGo en el navegador; todavía no es un motor de investigación con síntesis/verificación dentro de AURA.
- Companion: conversa mediante un servidor local compatible con OpenAI API; usa recuerdos locales como contexto.
- Creador: genera una especificación y código en texto; todavía no crea, instala dependencias ni compila proyectos autónomamente.
- Memoria: almacenamiento local del perfil de escritorio; no está cifrada ni sincronizada.
- Motores: detecta servidores locales compatibles; para usarlos deben estar instalados, activos y tener un modelo disponible.

## Compilar en Windows
Requiere Node.js 20+ y npm 10+.
```powershell
npm install
npm run check:desktop
npm run build:win
```

La integración nativa de llama.cpp/GGUF y el APK Android siguen en desarrollo. No se declara compatibilidad Android terminada en esta versión.
