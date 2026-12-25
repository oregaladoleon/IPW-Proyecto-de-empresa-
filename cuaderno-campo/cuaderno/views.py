import csv
from datetime import date, timedelta
from functools import wraps

from django.contrib import messages
from django.http import Http404, HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from . import datos
from .forms import TratamientoForm


def con_perfil(vista):
    """Exige haber elegido un perfil de demostración (haría de @login_required)."""
    @wraps(vista)
    def envoltorio(request, *args, **kwargs):
        if not request.session.get("perfil"):
            return redirect("cuaderno:acceso")
        return vista(request, *args, **kwargs)
    return envoltorio


def explotacion_id(request):
    return request.session.get("explotacion", 1)


def mis_tratamientos(request):
    return datos.tratamientos(request.session, explotacion_id(request))


def buscar_tratamiento(request, id_):
    for tratamiento in mis_tratamientos(request):
        if tratamiento.id == id_:
            return tratamiento
    raise Http404


# ---------- Parte pública ----------

def inicio(request):
    # Ficha de ejemplo de la portada: el tratamiento de la papa.
    ejemplo = next(t for t in datos.tratamientos({}) if t.id == 2)
    return render(request, "publico/inicio.html", {"ejemplo": ejemplo})


def planes(request):
    return render(request, "publico/planes.html", {"planes": datos.PLANES})


def equipo(request):
    return render(request, "publico/equipo.html", {"equipo": datos.EQUIPO})


def acceso(request):
    if request.method == "POST":
        perfil = "tecnico" if request.POST.get("perfil") == "tecnico" else "agricultor"
        request.session["perfil"] = perfil
        request.session["explotacion"] = 1
        return redirect("cuaderno:explotaciones" if perfil == "tecnico" else "cuaderno:panel")
    return render(request, "publico/acceso.html")


@require_POST
def salir(request):
    request.session.flush()
    return redirect("cuaderno:inicio")


# ---------- Cuaderno ----------

@con_perfil
def panel(request):
    registros = mis_tratamientos(request)
    completos = sum(t.completo for t in registros)
    return render(request, "app/panel.html", {
        "en_plazo": sorted((t for t in registros if t.en_plazo), key=lambda t: t.fin_plazo),
        "incompletos": [t for t in registros if not t.completo],
        "ultimos": registros[:5],
        "total": len(registros),
        "porcentaje": round(100 * completos / len(registros)) if registros else 0,
        "productos_aviso": [p for p in datos.PRODUCTOS if p.queda_poco or p.caduca_pronto],
    })


@con_perfil
def lista_tratamientos(request):
    registros = mis_tratamientos(request)
    fincas = datos.fincas_de(explotacion_id(request))
    texto = request.GET.get("q", "").strip()
    finca = request.GET.get("finca", "")
    estado = request.GET.get("estado", "")

    filtrados = registros
    if texto:
        filtrados = [t for t in filtrados if texto.lower() in
                     f"{t.producto.nombre} {t.plaga} {t.parcela.cultivo} {t.parcela.nombre}".lower()]
    if finca:
        filtrados = [t for t in filtrados if str(t.finca.id) == finca]
    if estado == "plazo":
        filtrados = [t for t in filtrados if t.en_plazo]
    elif estado == "cumplido":
        filtrados = [t for t in filtrados if not t.en_plazo]
    elif estado == "incompleto":
        filtrados = [t for t in filtrados if not t.completo]

    return render(request, "app/tratamientos.html", {
        "tratamientos": filtrados, "fincas": fincas, "total": len(registros),
        "q": texto, "finca_sel": finca, "estado": estado,
        "filtrando": bool(texto or finca or estado),
    })


@con_perfil
def detalle_tratamiento(request, id_):
    return render(request, "app/tratamiento.html", {"t": buscar_tratamiento(request, id_)})


@con_perfil
def formulario_tratamiento(request, id_=None):
    """Crea un registro o, si llega un id, edita el existente."""
    tratamiento = buscar_tratamiento(request, id_) if id_ else None
    if tratamiento:
        inicial = {
            "fecha": tratamiento.fecha, "parcela": tratamiento.parcela.id,
            "superficie": tratamiento.superficie, "plaga": tratamiento.plaga,
            "producto": tratamiento.producto.id, "dosis": tratamiento.dosis,
            "aplicador": tratamiento.aplicador, "ropo": tratamiento.ropo,
            "equipo": tratamiento.equipo, "eficacia": tratamiento.eficacia,
            "observaciones": tratamiento.observaciones,
        }
    else:
        titular = datos.explotacion(explotacion_id(request))
        inicial = {"fecha": datos.hoy(), "aplicador": titular.titular, "ropo": titular.ropo,
                   "parcela": request.GET.get("parcela", "")}

    formulario = TratamientoForm(request.POST or None, initial=inicial,
                                 explotacion_id=explotacion_id(request))
    if request.method == "POST" and formulario.is_valid():
        nuevo_id = datos.guardar(request.session, formulario.cleaned_data, id_)
        messages.success(request, "Cambios guardados." if id_ else "Tratamiento guardado.")
        return redirect("cuaderno:tratamiento", id_=nuevo_id)

    # Datos que usa el JS para calcular la cantidad y el plazo mientras se escribe.
    ayuda_js = {
        "parcelas": {p.id: {"superficie": float(p.superficie), "cultivo": p.cultivo}
                     for f in datos.fincas_de(explotacion_id(request)) for p in f.parcelas},
        "productos": {p.id: {"nombre": p.nombre, "unidad": p.unidad, "plazo": p.plazo,
                             "dosis": float(p.dosis_max), "cultivos": p.cultivos}
                      for p in datos.PRODUCTOS},
    }
    return render(request, "app/formulario.html", {
        "form": formulario, "t": tratamiento, "plagas": datos.PLAGAS, "ayuda_js": ayuda_js})


@con_perfil
def lista_fincas(request):
    registros = mis_tratamientos(request)
    fincas = [{"finca": f, "registros": sum(t.finca.id == f.id for t in registros),
               "en_plazo": sum(t.finca.id == f.id and t.en_plazo for t in registros)}
              for f in datos.fincas_de(explotacion_id(request))]
    return render(request, "app/fincas.html", {"fincas": fincas})


@con_perfil
def detalle_finca(request, id_):
    finca = next((f for f in datos.fincas_de(explotacion_id(request)) if f.id == id_), None)
    if finca is None:
        raise Http404
    registros = [t for t in mis_tratamientos(request) if t.finca.id == id_]
    parcelas = []
    for parcela in finca.parcelas:
        suyos = [t for t in registros if t.parcela.id == parcela.id]
        activos = [t for t in suyos if t.en_plazo]
        parcelas.append({
            "parcela": parcela, "registros": len(suyos),
            "bloqueo": max(activos, key=lambda t: t.fin_plazo) if activos else None})
    return render(request, "app/finca.html", {
        "finca": finca, "parcelas": parcelas, "tratamientos": registros})


@con_perfil
def lista_productos(request):
    return render(request, "app/productos.html", {"productos": datos.PRODUCTOS})


def filtrar_informe(request):
    """Aplica finca y fechas. Se comparte entre la vista previa y el CSV."""
    def leer(nombre, defecto):
        try:
            return date.fromisoformat(request.GET.get(nombre, ""))
        except ValueError:
            return defecto

    desde = leer("desde", datos.hoy() - timedelta(days=365))
    hasta = leer("hasta", datos.hoy())
    finca = request.GET.get("finca", "")
    registros = [t for t in mis_tratamientos(request)
                 if desde <= t.fecha <= hasta and (not finca or str(t.finca.id) == finca)]
    return registros, desde, hasta, finca


@con_perfil
def informes(request):
    registros, desde, hasta, finca = filtrar_informe(request)
    return render(request, "app/informes.html", {
        "tratamientos": registros, "desde": desde, "hasta": hasta, "finca_sel": finca,
        "fincas": datos.fincas_de(explotacion_id(request)), "hoy": datos.hoy(),
        "incompletos": sum(not t.completo for t in registros)})


@con_perfil
def exportar_csv(request):
    """Descarga en CSV. El técnico puede exportar todas las explotaciones a la vez."""
    todas = request.GET.get("todas") and request.session["perfil"] == "tecnico"
    registros = datos.tratamientos(request.session) if todas else filtrar_informe(request)[0]

    respuesta = HttpResponse(content_type="text/csv; charset=utf-8")
    respuesta["Content-Disposition"] = 'attachment; filename="tratamientos.csv"'
    respuesta.write("\ufeff")  # para que Excel reconozca las tildes
    escritor = csv.writer(respuesta, delimiter=";")
    escritor.writerow(["Fecha", "Explotación", "Finca", "Parcela", "Cultivo", "Superficie (ha)",
                       "Plaga", "Producto", "Nº registro", "Dosis", "Unidad", "Cantidad",
                       "Plazo (días)", "Cosecha desde", "Aplicador", "Nº ROPO", "Equipo", "Eficacia"])

    def texto(valor):
        # Evita que Excel interprete como fórmula lo que escribe el usuario.
        return "'" + valor if valor[:1] in ("=", "+", "-", "@") else valor

    def numero(valor):
        return str(valor).replace(".", ",")

    for t in registros:
        escritor.writerow([
            t.fecha.strftime("%d/%m/%Y"), datos.explotacion(t.finca.explotacion_id).nombre,
            t.finca.nombre, t.parcela.nombre, t.parcela.cultivo, numero(t.superficie),
            texto(t.plaga), t.producto.nombre, t.producto.registro, numero(t.dosis),
            f"{t.producto.unidad}/ha", numero(t.cantidad), t.producto.plazo,
            t.fin_plazo.strftime("%d/%m/%Y"), texto(t.aplicador), texto(t.ropo),
            t.equipo, t.eficacia])
    return respuesta


@con_perfil
def explotaciones(request):
    """Panel del perfil técnico: todas las explotaciones que lleva."""
    if request.session["perfil"] != "tecnico":
        return redirect("cuaderno:panel")
    if request.method == "POST":
        elegida = request.POST.get("explotacion", "")
        if elegida not in {str(e.id) for e in datos.EXPLOTACIONES}:
            raise Http404
        request.session["explotacion"] = int(elegida)
        return redirect("cuaderno:panel")

    filas = []
    for e in datos.EXPLOTACIONES:
        registros = datos.tratamientos(request.session, e.id)
        completos = sum(t.completo for t in registros)
        filas.append({
            "explotacion": e, "registros": len(registros),
            "fincas": len(datos.fincas_de(e.id)),
            "pendientes": len(registros) - completos,
            "porcentaje": round(100 * completos / len(registros)) if registros else 0,
            "en_plazo": sum(t.en_plazo for t in registros),
            "ultimo": registros[0].fecha if registros else None})
    return render(request, "app/explotaciones.html", {
        "filas": filas, "verificables": sum(f["porcentaje"] == 100 for f in filas),
        "fincas_total": len(datos.FINCAS)})


@con_perfil
def ayuda(request):
    return render(request, "app/ayuda.html")


@require_POST
@con_perfil
def restablecer(request):
    request.session.pop("registros", None)
    messages.success(request, "Se han restablecido los datos de ejemplo.")
    return redirect("cuaderno:panel")
