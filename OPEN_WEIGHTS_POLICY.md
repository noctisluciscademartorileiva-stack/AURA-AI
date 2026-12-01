# Política de Open Source y Open Weights de AURA AI

**Objetivo:** priorizar tecnologías abiertas y verificables para que AURA pueda funcionar con motores locales o remotos intercambiables, en Windows y Android, cuando el hardware y las licencias lo permitan.

## Dos categorías distintas

- **Open Source:** código fuente distribuido bajo una licencia que concede derechos de uso, estudio, modificación y redistribución.
- **Open Weights:** pesos entrenados disponibles para descarga o uso. Esto no implica necesariamente que el modelo sea Open Source ni que su licencia permita cualquier uso.

Para modelos de IA, registrar por separado licencia de pesos, código de inferencia, código de entrenamiento, datos y documentación. No etiquetar un modelo como Open Source basándose únicamente en que sus pesos se pueden descargar.

## Áreas prioritarias

| Área | Prioridad técnica |
|---|---|
| Chat y razonamiento | Modelos locales y APIs compatibles; GGUF cuando proceda |
| Inferencia local | llama.cpp y runtimes abiertos compatibles |
| Imágenes | Modelos y pipelines con pesos y licencias verificables |
| Vídeo | Modelos/pipelines abiertos cuando el hardware y las licencias lo permitan |
| Voz | STT/TTS abiertos y ejecutables localmente cuando sea viable |
| Búsqueda y RAG | Herramientas abiertas, fuentes citadas y caché controlable |
| Desarrollo de apps | Toolchains, compiladores y bibliotecas abiertas |
| Windows/Android | Dependencias y SDK documentados, con avisos de terceros |

## Ficha mínima de aprobación

Cada motor o modelo candidato debe tener una ficha con:

- Nombre y versión exacta.
- Tipo de artefacto y formato.
- Repositorio o página oficial.
- Licencia de código y licencia de pesos por separado.
- Licencia/estado de datasets, si está disponible.
- Permiso de uso comercial, redistribución y modificación.
- Restricciones y atribuciones obligatorias.
- Tamaño, RAM/VRAM, CPU/GPU, arquitectura y sistemas compatibles.
- Requisitos de red, telemetría y tratamiento de datos.
- Hash SHA-256 del archivo distribuido, cuando corresponda.
- Estado: evaluado, compatible, probado, opcional o no aprobado.

## Reglas de integración

1. Preferir componentes con licencias claras, permisivas y compatibles con el producto.
2. No descargar ni redistribuir automáticamente modelos sin verificar sus condiciones.
3. Mantener los motores como componentes intercambiables; permitir que el usuario configure o desinstale cada uno.
4. No enviar conversaciones, archivos o prompts a servicios externos sin informar al usuario y permitir la configuración correspondiente.
5. No afirmar soporte solo porque exista un formato o repositorio: realizar pruebas reales en Windows y Android.
6. Mantener un inventario de terceros y sus avisos de licencia.
7. Si un modelo tiene restricciones de uso, mostrarlas antes de activarlo y no describirlo como libre de restricciones.
8. Separar los paquetes opcionales de los instaladores base cuando sus licencias o tamaños lo requieran.

## Estado de implementación

Esta política define los criterios del proyecto. No significa que todas las áreas ya tengan motores integrados ni que todos los modelos estén probados. La integración se hará por etapas, con pruebas de rendimiento, compatibilidad, privacidad y licencia.
