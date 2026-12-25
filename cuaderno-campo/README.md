# Cuaderno de campo digital (MVP)

Prototipo navegable de SolucionesNorte para acompañar el plan de empresa: registro de
tratamientos fitosanitarios en fincas del norte de Tenerife.

Hecho con Django, HTML y CSS. JavaScript solo se usa para detalles visuales. **No hay base de
datos**: los datos de ejemplo están en `cuaderno/datos.py` y lo que se anota se guarda en la sesión.

## Ponerlo en marcha

Hace falta Python 3.10 o superior.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Linux o macOS
pip install -r requirements.txt
python manage.py runserver
```

Abre <http://127.0.0.1:8000>. No hay que ejecutar `migrate`.

## Recorrido para la presentación

1. **Inicio** (`/`): propuesta de valor, y de ahí a **Planes** y **Equipo**.
2. **Entrar como agricultora**: avisos de plazo de seguridad y tareas por revisar.
3. **Anotar**: elige «La era: Papa» y el producto «Azufre Teno» con dosis 9. Al guardar, el
   formulario avisa de los errores. Cambia a «Neem Alisio» con dosis 2 y completa el resto.
4. **Tratamientos**: el registro nuevo sale el primero. Prueba los filtros.
5. **Informes**: imprime o guarda en PDF, o descarga el CSV.
6. **Salir** y **entrar como asesor técnico**: cuatro explotaciones y su porcentaje de registros completos.

En **Ayuda** hay un botón para restablecer los datos de ejemplo.

## Organización

| Ruta | Contenido |
| --- | --- |
| `config/` | Ajustes y URLs del proyecto |
| `cuaderno/datos.py` | Datos de ejemplo (harían de modelos) |
| `cuaderno/forms.py` | Formulario y comprobaciones |
| `cuaderno/views.py`, `urls.py` | Vistas y rutas |
| `cuaderno/templates/` | `publico/`, `app/` y piezas comunes en `parciales/` |
| `cuaderno/static/cuaderno/` | CSS, JS, iconos y tipografía |
| `cuaderno/tests.py` | Pruebas: `python manage.py test` |

## Límites del prototipo

- Personas, fincas, productos, números de registro, dosis y plazos son **ficticios**.
- El acceso es simulado: se elige un perfil, sin usuario ni contraseña. Tampoco hay pagos.
- La configuración es solo para uso en local (`DEBUG = True`).

Tipografía: Atkinson Hyperlegible Next, licencia SIL OFL (incluida en `static/cuaderno/fonts/`).
