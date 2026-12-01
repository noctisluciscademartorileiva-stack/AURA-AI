# AURA AI MASTER 0.5.7

Repositorio de trabajo de AURA AI. La rama `main` contiene la fuente de escritorio Windows 0.5.7 y el workflow de compilación de Windows.

## Windows PC

La aplicación utiliza Electron 35 y electron-builder. La interfaz se encuentra en `03_WINDOWS_DESKTOP/`; el proceso principal seguro está en `desktop-main.cjs`.

### Crear instalador y versión portable
1. Descarga Node.js 20 o superior desde https://nodejs.org/.
2. En Windows 10/11, descarga este repositorio como ZIP y descomprímelo.
3. Ejecuta `INSTALAR_Y_CREAR_EXE.bat`.
4. Los archivos EXE se generan en `dist-pc/`.

La primera compilación necesita Internet para descargar dependencias npm.

### Compilación automática
El workflow `.github/workflows/build-windows.yml` ejecuta la compilación en GitHub Actions y publica un artefacto con instalador NSIS y EXE portable. Abre la pestaña **Actions**, selecciona **Build AURA AI for Windows** y consulta el último resultado. Los artefactos tienen retención de 14 días.

## Funciones incluidas en esta versión de escritorio

- Interfaz con inicio, Companion, Buscar, Crear apps, Memoria y Modelos locales.
- Companion usa un servidor local compatible con la API OpenAI.
- Perfiles AURA, Nova y Luna.
- Buscar abre DuckDuckGo en el navegador; no verifica fuentes automáticamente.
- Creator genera propuestas y código en texto; no crea ni compila proyectos automáticamente.
- Memoria local en el perfil de escritorio; no está cifrada ni sincronizada con Android.
- Conexión configurable a llama.cpp/llama-server con API compatible con OpenAI. AURA no incluye modelos GGUF.

## Alcance y estado honesto

- La fuente de escritorio Windows 0.5.7 está en este repositorio.
- El proyecto Android, JNI/CMake, las pruebas y la documentación ampliada siguen conservados en el ZIP fuente original entregado en esta conversación; todavía no se han importado todos esos archivos a este repositorio.
- La sintaxis JavaScript y las pruebas estáticas del ZIP fuente pasaron, pero una prueba de encabezado GGUF excedió el tiempo disponible.
- No se declara un EXE ni APK terminado hasta que GitHub Actions o una compilación real confirme los artefactos.

Para futuras mejoras, modifica la fuente del repositorio y vuelve a ejecutar la compilación. No desarrolles sobre el EXE instalado.
