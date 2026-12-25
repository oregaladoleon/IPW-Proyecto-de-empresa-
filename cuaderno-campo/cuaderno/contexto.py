"""Variables disponibles en todas las plantillas."""
from . import datos


def perfil_activo(request):
    perfil = request.session.get("perfil")
    if not perfil:
        return {}
    return {
        "perfil": perfil,
        "explotacion": datos.explotacion(request.session.get("explotacion", 1)),
    }
