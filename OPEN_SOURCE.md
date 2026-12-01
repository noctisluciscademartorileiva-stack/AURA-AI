# Apertura del código de AURA AI

## Licencia del código propio

El código propio de este repositorio se ofrece bajo la licencia MIT; consulta el archivo `LICENSE`. Se permite usar, estudiar, modificar, combinar y redistribuir ese código, sujeto a conservar el aviso de copyright y el texto de licencia.

La licencia MIT solo se aplica a los materiales que AURA AI tenga derecho a licenciar. No reemplaza ni modifica las licencias de dependencias, motores, modelos, pesos, datasets, documentación o recursos de terceros. Antes de redistribuir una compilación, revisa sus avisos y obligaciones correspondientes.

## Principios Open Source y Open Weights

AURA AI prioriza:
- Herramientas y bibliotecas Open Source con licencias reconocidas y compatibles.
- Modelos con pesos disponibles (Open Weights), favoreciendo además licencias abiertas y permisos claros.
- Motores intercambiables y ejecución local cuando sea técnicamente viable.
- Transparencia sobre procedencia, licencia, restricciones, requisitos y telemetría.
- Posibilidad de que el usuario elija, descargue, cambie o retire motores y modelos compatibles.

**Open Weights no significa automáticamente Open Source.** La disponibilidad de los pesos no garantiza que el código de entrenamiento, los datos, la receta de entrenamiento o todos los derechos de uso sean abiertos. Cada componente se clasifica por separado.

## Alcance de la política

La preferencia por tecnologías abiertas se aplica a las áreas de AURA:
- Chat y asistentes.
- Modelos locales GGUF y motores como llama.cpp.
- Generación de imágenes.
- Generación de vídeo.
- Búsqueda, recuperación de información y herramientas.
- Creación y compilación de aplicaciones.
- Integraciones para Windows y Android.

La disponibilidad real depende de compatibilidad, memoria, rendimiento, licencias y recursos de cada dispositivo. No se afirmará que una función o modelo está integrado hasta que exista implementación y pruebas.

## Registro obligatorio por componente

Antes de incorporar o distribuir una tecnología, registrar cuando corresponda:
1. Nombre, versión y proveedor/proyecto original.
2. Tipo: código, modelo, pesos, dataset, plugin, binario o servicio.
3. URL oficial y fecha de revisión.
4. Licencia exacta y enlace a su texto.
5. Uso comercial permitido o no, redistribución, atribución y obligaciones.
6. Restricciones de uso, territoriales o de campo de uso.
7. Requisitos técnicos, formatos y hashes de los artefactos descargados.
8. Si requiere conexión, cuenta, clave API o envía datos fuera del dispositivo.

No incorporar artefactos sin licencia identificable a las descargas o distribuciones oficiales. Cuando una licencia sea ambigua o incompatible, mantener el componente opcional y no redistribuirlo hasta resolverlo.

## Libertad, seguridad y privacidad

AURA debe evitar bloqueos artificiales y ofrecer configuración, extensibilidad y control al usuario. Esto no elimina las medidas necesarias para proteger datos, dispositivos y terceros, ni los requisitos legales, de consentimiento o de seguridad. La ejecución de código generado debe permanecer aislada y requerir controles explícitos.

## Estado actual

La selección de MIT ya está declarada en el paquete de escritorio y en `LICENSE`. Esta declaración no demuestra por sí sola que todos los archivos históricos, recursos o dependencias tengan titularidad y permisos compatibles; esos elementos deben auditarse antes de afirmar que cada componente de la distribución completa está cubierto por MIT.
