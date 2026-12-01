# AURA AI MASTER 0.5.7

Repositorio del proyecto AURA AI. La fuente corregida se ha preparado como archivo ZIP descargable, pero la importación completa de sus archivos al repositorio todavía está pendiente.

## Fuente corregida
El ZIP de esta entrega contiene el proyecto editable Windows y Android, scripts, pruebas y workflow:
`AURA_AI_MASTER_0.5.7_SOURCE.zip`

## Cambios de esta revisión
- Sincronizada la versión `package.json` con `VERSION`: ambas indican 0.5.7.
- Actualizadas las referencias de versión en el README, el instalador Windows, el script de compilación y la guía de Windows.
- Corregida la prueba de empaquetado para validar 0.5.7 en vez de 0.5.6.
- Actualizado el estado de desarrollo y el changelog 0.5.7.

## Comprobaciones realizadas
- `npm run check:desktop`: correcto.
- Prueba de empaquetado de escritorio: 8/8 comprobaciones.
- Las pruebas shell de enrutamiento, Creator, preflight, política, workspace, GGUF, integración nativa y extracción de búsqueda mostraron resultados correctos.
- No se ha ejecutado una compilación real de Windows ni una compilación Android; no hay EXE ni APK verificados en esta entrega.

## Próximo paso
Importar la totalidad de los archivos fuente al repositorio y ejecutar GitHub Actions para generar y verificar el instalador NSIS y el EXE portable.
