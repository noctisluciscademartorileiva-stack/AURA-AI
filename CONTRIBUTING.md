# Contribuir a AURA AI

Gracias por ayudar a mejorar AURA.

## Flujo de contribución
1. Trabaja en una rama separada y describe el problema o mejora.
2. Mantén los cambios pequeños y explica sus efectos.
3. No incluyas claves API, tokens, datos personales ni modelos/pesos sin revisar sus licencias.
4. No ejecutes automáticamente código generado por AURA ni scripts de terceros sin consentimiento explícito.
5. Antes de proponer un cambio, ejecuta:
   - `npm run check:desktop`
   - `python -m unittest discover -s tests -v`
6. Para cambios Android, ejecuta también la compilación Android en CI y documenta qué dispositivo real se probó.

## Calidad y seguridad
- Valida entradas en el límite de confianza.
- No afirmes que una función está probada si solo pasó análisis estático o compilación.
- Describe las limitaciones conocidas y añade pruebas para los errores corregidos.
- Revisa por separado la licencia del código, de los pesos de modelos y de los artefactos descargables.

## Licencia
La licencia de contribución y redistribución queda pendiente de la decisión expresa del mantenedor del proyecto. No presupongas una licencia permisiva mientras el repositorio no contenga un archivo LICENSE.
