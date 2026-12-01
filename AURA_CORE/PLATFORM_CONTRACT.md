# AURA AI — contrato de producto multiplataforma

## Una sola AURA
AURA AI es un solo producto con una sola identidad persistente: **AURA**. Windows y Android son clientes/plataformas del mismo producto, no asistentes independientes ni personalidades distintas.

## Reglas obligatorias
1. La identidad, el nombre y las instrucciones base de AURA deben ser coherentes en todas las plataformas.
2. Las funciones Companion, búsqueda/investigación, creador de aplicaciones, memoria y gestión de motores pertenecen al producto común. Una plataforma puede tener una función pendiente, pero no debe inventar una IA diferente.
3. Los motores son proveedores intercambiables. Cambiar de Ollama, llama.cpp, LM Studio u otro proveedor no cambia la identidad AURA.
4. La memoria y las conversaciones deben usar formatos versionados comunes (aura-memory-v1, aura-conversation-v1) para permitir exportación, importación y futura sincronización.
5. La sincronización automática entre PC y móvil solo se declarará disponible cuando exista un backend/canal seguro y se haya probado. Hasta entonces, exportar/importar es transferencia manual, no sincronización.
6. Priorizar modelos y herramientas abiertos/locales cuando sean técnicamente viables; comprobar por separado licencias de código, pesos y artefactos.
7. No afirmar que una función está integrada o probada hasta que el código y la compilación lo demuestren.

## Arquitectura objetivo
- AURA_CORE/: identidad, contratos, formatos de datos, instrucciones compartidas y pruebas del núcleo.
- 03_WINDOWS_DESKTOP/: cliente Windows.
- 02_ANDROID_SOURCE/: cliente Android.
- Ambos clientes consumen el mismo contrato de identidad y datos. La lógica de producto común debe migrarse gradualmente al núcleo compartido, evitando duplicar reglas.

## Estado real actual
Windows y Android siguen teniendo implementaciones separadas de interfaz y parte de la lógica. Este contrato fija la arquitectura y evita divergencias de identidad; **todavía no constituye sincronización remota ni un núcleo ejecutable compartido**.

## Local network conversation sync

The Windows client hosts a small authenticated conversation endpoint on TCP port 47832. The pairing token is generated once and stored in the app's user-data directory so Android remains paired across Windows restarts. Android polls every 15 seconds while its activity is open; Windows polls every 5 seconds. Both clients exchange the `aura-conversation-v1` envelope using last-write-wins timestamps. This first sync transport uses plain HTTP on the local network: pair only on a trusted private Wi-Fi, do not expose port 47832 to the internet, and allow the Windows app through the Private-network firewall prompt only. It is not cloud sync and does not work across different networks.
