from django.urls import path

from . import views

app_name = "cuaderno"

urlpatterns = [
    # Parte pública
    path("", views.inicio, name="inicio"),
    path("planes/", views.planes, name="planes"),
    path("equipo/", views.equipo, name="equipo"),
    path("acceso/", views.acceso, name="acceso"),
    path("salir/", views.salir, name="salir"),
    # Cuaderno
    path("panel/", views.panel, name="panel"),
    path("tratamientos/", views.lista_tratamientos, name="tratamientos"),
    path("tratamientos/nuevo/", views.formulario_tratamiento, name="nuevo"),
    path("tratamientos/<int:id_>/", views.detalle_tratamiento, name="tratamiento"),
    path("tratamientos/<int:id_>/editar/", views.formulario_tratamiento, name="editar"),
    path("fincas/", views.lista_fincas, name="fincas"),
    path("fincas/<int:id_>/", views.detalle_finca, name="finca"),
    path("productos/", views.lista_productos, name="productos"),
    path("informes/", views.informes, name="informes"),
    path("informes/csv/", views.exportar_csv, name="csv"),
    path("ayuda/", views.ayuda, name="ayuda"),
    path("restablecer/", views.restablecer, name="restablecer"),
    # Solo perfil técnico
    path("explotaciones/", views.explotaciones, name="explotaciones"),
]
