"""Datos de ejemplo del MVP (sustituyen a la base de datos).

Todo es ficticio: personas, fincas, productos, dosis y plazos. Las clases están
pensadas para convertirse casi directamente en modelos de Django más adelante.
Las fechas se calculan respecto a hoy, así la demo siempre parece reciente.
"""
from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal

from django.utils import timezone


@dataclass(frozen=True)
class Explotacion:
    id: int
    nombre: str
    titular: str
    ropo: str
    municipio: str


@dataclass(frozen=True)
class Parcela:
    id: int
    nombre: str
    cultivo: str
    variedad: str
    superficie: Decimal  # hectáreas


@dataclass(frozen=True)
class Finca:
    id: int
    explotacion_id: int
    nombre: str
    municipio: str
    altitud: int
    parcelas: tuple = field(default_factory=tuple)

    @property
    def superficie(self):
        return sum(p.superficie for p in self.parcelas)

    @property
    def cultivos(self):
        return ", ".join(dict.fromkeys(p.cultivo for p in self.parcelas))


@dataclass(frozen=True)
class Producto:
    id: int
    nombre: str
    sustancia: str
    registro: str
    tipo: str
    cultivos: tuple
    dosis_max: Decimal
    unidad: str  # "l" o "kg"; la dosis se expresa por hectárea
    plazo: int  # plazo de seguridad en días
    existencias: Decimal
    minimo: Decimal
    caduca_en: int  # días desde hoy

    @property
    def queda_poco(self):
        return self.existencias <= self.minimo

    @property
    def caducidad(self):
        return hoy() + timedelta(days=self.caduca_en)

    @property
    def caduca_pronto(self):
        return self.caduca_en <= 60


@dataclass
class Tratamiento:
    id: int
    fecha: date
    parcela: Parcela
    finca: Finca
    producto: Producto
    plaga: str
    dosis: Decimal
    superficie: Decimal
    aplicador: str
    ropo: str
    equipo: str
    eficacia: str = ""
    observaciones: str = ""

    @property
    def cantidad(self):
        """Cantidad total de producto: dosis por hectárea x superficie."""
        return (self.dosis * self.superficie).quantize(Decimal("0.01"))

    @property
    def fin_plazo(self):
        """Primer día en que ya se puede cosechar."""
        return self.fecha + timedelta(days=self.producto.plazo)

    @property
    def dias_restantes(self):
        return max((self.fin_plazo - hoy()).days, 0)

    @property
    def en_plazo(self):
        return self.dias_restantes > 0

    @property
    def casillas(self):
        """Un valor por día de plazo: True si ese día ya ha pasado."""
        pasados = self.producto.plazo - self.dias_restantes
        return [dia < pasados for dia in range(self.producto.plazo)]

    @property
    def faltan(self):
        """Nombres de los campos obligatorios que están sin rellenar."""
        obligatorios = {
            "nº ROPO del aplicador": self.ropo,
            "equipo de aplicación": self.equipo,
            "plaga o motivo": self.plaga,
        }
        return [nombre for nombre, valor in obligatorios.items() if not valor]

    @property
    def completo(self):
        return not self.faltan


def hoy():
    return timezone.localdate()


D = Decimal

EXPLOTACIONES = [
    Explotacion(1, "Explotación Delgado", "Carmen Delgado Luis", "DEMO-38-0001", "La Orotava"),
    Explotacion(2, "Bodega La Quinta", "Andrés Hernández Mesa", "DEMO-38-0002", "Tacoronte"),
    Explotacion(3, "Huerta El Lance", "Nieves González Díaz", "DEMO-38-0003", "Los Realejos"),
    Explotacion(4, "Plataneras de la Costa", "Domingo Acosta Rivero", "DEMO-38-0004", "Garachico"),
]

FINCAS = [
    Finca(1, 1, "Los Dragos", "La Orotava", 420, (
        Parcela(1, "Bancal alto", "Viña", "listán negro", D("0.60")),
        Parcela(2, "Bancal bajo", "Aguacate", "Hass", D("0.45")),
    )),
    Finca(2, 1, "El Rincón", "Buenavista del Norte", 60, (
        Parcela(3, "Norte", "Platanera", "pequeña enana", D("0.80")),
        Parcela(4, "Sur", "Platanera", "gran enana", D("0.70")),
    )),
    Finca(3, 1, "Las Rosas", "San Juan de la Rambla", 610, (
        Parcela(5, "La era", "Papa", "bonita", D("0.35")),
    )),
    Finca(4, 2, "La Quinta", "Tacoronte", 380, (
        Parcela(6, "Espaldera", "Viña", "listán negro", D("1.20")),
        Parcela(7, "Parral", "Viña", "negramoll", D("0.50")),
    )),
    Finca(5, 3, "El Lance", "Los Realejos", 350, (
        Parcela(8, "Huerta grande", "Papa", "negra", D("0.40")),
        Parcela(9, "Linde", "Aguacate", "fuerte", D("0.25")),
    )),
    Finca(6, 4, "La Costa", "Garachico", 40, (
        Parcela(10, "Invernadero", "Platanera", "gran enana", D("1.50")),
    )),
]

PRODUCTOS = [
    Producto(1, "Azufre Teno", "Azufre", "DEMO-0101", "Fungicida",
             ("Viña", "Aguacate"), D("4.00"), "kg", 5, D("18"), D("5"), 410),
    Producto(2, "Cobre Anaga", "Hidróxido cúprico", "DEMO-0102", "Fungicida",
             ("Viña", "Papa", "Aguacate"), D("2.50"), "kg", 15, D("2"), D("3"), 300),
    Producto(3, "Bacilo Norte", "Bacillus thuringiensis", "DEMO-0103", "Insecticida biológico",
             ("Viña", "Papa", "Platanera"), D("1.00"), "kg", 0, D("4"), D("1"), 45),
    Producto(4, "Aceite Orotava", "Aceite de parafina", "DEMO-0104", "Insecticida y acaricida",
             ("Platanera", "Aguacate"), D("12.00"), "l", 7, D("40"), D("10"), 520),
    Producto(5, "Neem Alisio", "Azadiractina", "DEMO-0105", "Insecticida",
             ("Papa", "Platanera", "Aguacate"), D("3.00"), "l", 3, D("6"), D("2"), 190),
]

EQUIPOS = ["Mochila manual", "Mochila de motor", "Carretilla con manguera", "Atomizador"]
EFICACIAS = ["Buena", "Regular", "Mala"]
PLAGAS = [
    "Oídio", "Mildiu", "Polilla del racimo", "Araña roja", "Cochinilla",
    "Mosca blanca", "Lagarta", "Polilla guatemalteca de la papa", "Araña cristalina", "Pulgón",
]

# (id, días atrás, parcela, producto, plaga, dosis, superficie, equipo, eficacia, observaciones)
_REGISTROS = [
    (1, 1, 3, 5, "Mosca blanca", "2.50", "0.80", "Mochila de motor", "", "Focos en el lado del camino."),
    (2, 6, 5, 2, "Mildiu", "2.00", "0.35", "Mochila manual", "", "Aplicado a primera hora, sin viento."),
    (3, 12, 4, 4, "Cochinilla", "10.00", "0.70", "Carretilla con manguera", "Buena", ""),
    (4, 19, 2, 4, "Araña cristalina", "9.00", "0.45", "", "Regular", "Anotado desde el móvil, falta revisar."),
    (5, 34, 5, 3, "Polilla guatemalteca de la papa", "0.80", "0.35", "Mochila manual", "Buena", ""),
    (6, 58, 3, 4, "Araña roja", "11.00", "0.80", "Carretilla con manguera", "Buena", ""),
    (7, 97, 2, 1, "Oídio", "3.00", "0.45", "Mochila de motor", "Buena", ""),
    (8, 171, 1, 1, "Oídio", "3.50", "0.60", "Atomizador", "Buena", "Segundo pase de la temporada."),
    (9, 192, 1, 2, "Mildiu", "2.20", "0.60", "Atomizador", "Regular", "Lluvia dos días después."),
    (10, 4, 6, 2, "Mildiu", "2.00", "1.20", "Atomizador", "", ""),
    (11, 160, 6, 1, "Oídio", "3.80", "1.20", "Atomizador", "Buena", ""),
    (12, 163, 7, 1, "Oídio", "3.50", "0.50", "Mochila de motor", "Buena", ""),
    (13, 9, 8, 5, "Pulgón", "2.00", "0.40", "", "Regular", ""),
    (14, 40, 8, 2, "Mildiu", "2.10", "0.40", "", "Buena", ""),
    (15, 75, 9, 4, "Araña cristalina", "8.00", "0.25", "Mochila manual", "Buena", ""),
    (16, 3, 10, 4, "Araña roja", "12.00", "1.50", "Carretilla con manguera", "", ""),
    (17, 48, 10, 5, "Mosca blanca", "2.80", "1.50", "Carretilla con manguera", "Buena", ""),
]


def explotacion(id_):
    return next(e for e in EXPLOTACIONES if e.id == id_)


def fincas_de(explotacion_id):
    return [f for f in FINCAS if f.explotacion_id == explotacion_id]


def producto(id_):
    return next(p for p in PRODUCTOS if p.id == id_)


def parcela_y_finca(parcela_id):
    return next((p, f) for f in FINCAS for p in f.parcelas if p.id == parcela_id)


def _crear(id_, fecha, parcela_id, producto_id, dosis, superficie, **resto):
    parcela, finca = parcela_y_finca(int(parcela_id))
    return Tratamiento(id=id_, fecha=fecha, parcela=parcela, finca=finca,
                       producto=producto(int(producto_id)), dosis=D(dosis),
                       superficie=D(superficie), **resto)


def tratamientos(sesion, explotacion_id=None):
    """Registros de ejemplo más los anotados en la demo, del más reciente al más antiguo."""
    registros = {}
    for id_, dias, parcela_id, producto_id, plaga, dosis, sup, equipo, eficacia, obs in _REGISTROS:
        _, finca = parcela_y_finca(parcela_id)
        titular = explotacion(finca.explotacion_id)
        registros[id_] = _crear(
            id_, hoy() - timedelta(days=dias), parcela_id, producto_id, dosis, sup,
            plaga=plaga, equipo=equipo, eficacia=eficacia, observaciones=obs,
            aplicador=titular.titular, ropo=titular.ropo)
    for clave, valores in sesion.get("registros", {}).items():
        valores = dict(valores)
        registros[int(clave)] = _crear(
            int(clave), date.fromisoformat(valores.pop("fecha")),
            valores.pop("parcela"), valores.pop("producto"),
            valores.pop("dosis"), valores.pop("superficie"), **valores)
    lista = [t for t in registros.values()
             if explotacion_id is None or t.finca.explotacion_id == explotacion_id]
    return sorted(lista, key=lambda t: (t.fecha, t.id), reverse=True)


def guardar(sesion, datos, id_=None):
    """Guarda un registro en la sesión (aquí iría el .save() del modelo)."""
    registros = sesion.get("registros", {})
    if id_ is None:
        id_ = max([r[0] for r in _REGISTROS] + [int(c) for c in registros]) + 1
    registros[str(id_)] = {clave: str(valor) for clave, valor in datos.items()}
    sesion["registros"] = registros
    return id_


# ---------- Contenido de la parte pública (apartados 1, 2, 6 y 12 del plan) ----------

PLANES = [
    {"nombre": "Básico", "publico": "Pequeños agricultores con una explotación",
     "mes": "9,90", "anio": "99,00",
     "incluye": ["Registro de tratamientos fitosanitarios", "Consulta del historial",
                 "Informes estándar en PDF"]},
    {"nombre": "Profesional", "publico": "Explotaciones medianas o con varios cultivos",
     "mes": "19,90", "anio": "199,00",
     "incluye": ["Todo lo del plan Básico", "Avisos de plazos de seguridad",
                 "Inventario de productos", "Soporte prioritario"]},
    {"nombre": "Entidades", "publico": "Cooperativas, asesorías técnicas y asociaciones",
     "mes": "49,90", "anio": "499,00",
     "incluye": ["Hasta 25 fincas", "Panel de control para técnicos",
                 "Exportación masiva", "Formación inicial incluida"]},
]

EQUIPO = [
    ("Óscar Regalado León", "Presidente ejecutivo"),
    ("Óscar Pérez Fuentes", "Vicepresidente ejecutivo"),
    ("Óscar Oramas Falcón", "Responsable de recursos humanos"),
    ("Pablo Abad Gil", "Responsable de marketing"),
]
