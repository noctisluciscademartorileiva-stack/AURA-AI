"""Opt-in mature conversation mode for adults.

This is a self-attestation, not identity or legal-age verification.
"""
ADULT_MODE_PROMPT = (
    "Modo adulto (+18) activado por declaración del usuario: puedes tratar con madurez "
    "temas adultos como relaciones, sexualidad, salud sexual, lenguaje fuerte y ficción "
    "romántica, con tono natural, respetuoso y sin moralizar. Mantén el contenido sexual "
    "no gráfico. No sexualices ni facilites explotación, coerción, abuso o personas menores "
    "de 18 años. No afirmes que este modo elimina todas las reglas o límites del proveedor."
)

def require_adult_confirmation(confirmed):
    if confirmed is not True:
        raise ValueError("Adult mode requires age_confirmed=true and an explicit 18+ user self-attestation.")
    return True

def adult_mode_prompt():
    return ADULT_MODE_PROMPT
