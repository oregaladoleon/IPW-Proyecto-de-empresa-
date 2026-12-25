import re

from django import forms

from . import datos


class TratamientoForm(forms.Form):
    """Formulario guiado: avisa de los errores antes de guardar el registro."""

    fecha = forms.DateField(
        label="Fecha del tratamiento",
        widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"))
    parcela = forms.ChoiceField(label="Finca y parcela")
    superficie = forms.DecimalField(
        label="Superficie tratada (ha)", min_value=0.01, max_digits=6, decimal_places=2,
        help_text="Al elegir la parcela se propone su superficie completa.")
    plaga = forms.CharField(
        label="Plaga o motivo", max_length=60,
        widget=forms.TextInput(attrs={"list": "plagas", "autocomplete": "off"}))
    producto = forms.ChoiceField(label="Producto")
    dosis = forms.DecimalField(
        label="Dosis por hectárea", min_value=0.01, max_digits=6, decimal_places=2,
        help_text="En l/ha o kg/ha, según el producto.")
    aplicador = forms.CharField(label="Persona que aplica", max_length=80)
    ropo = forms.CharField(
        label="Nº ROPO", max_length=30, help_text="El número de su carné de aplicador.")
    equipo = forms.ChoiceField(label="Equipo de aplicación")
    eficacia = forms.ChoiceField(
        label="Eficacia (opcional)", required=False,
        help_text="Puedes valorarla más adelante.")
    observaciones = forms.CharField(
        label="Observaciones (opcional)", required=False, max_length=300,
        widget=forms.Textarea(attrs={"rows": 3}))

    def __init__(self, *args, explotacion_id, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["parcela"].choices = [("", "Elige una parcela")] + [
            (f"{f.nombre} ({f.municipio})",
             [(str(p.id), f"{p.nombre}: {p.cultivo}, {p.superficie} ha".replace(".", ","))
              for p in f.parcelas])
            for f in datos.fincas_de(explotacion_id)]
        self.fields["producto"].choices = [("", "Elige un producto")] + [
            (str(p.id), f"{p.nombre} ({p.sustancia})") for p in datos.PRODUCTOS]
        self.fields["equipo"].choices = [("", "Elige un equipo")] + [
            (e, e) for e in datos.EQUIPOS]
        self.fields["eficacia"].choices = [("", "Aún sin valorar")] + [
            (e, e) for e in datos.EFICACIAS]
        self.fields["fecha"].widget.attrs["max"] = datos.hoy().isoformat()

    def clean_fecha(self):
        fecha = self.cleaned_data["fecha"]
        if fecha > datos.hoy():
            raise forms.ValidationError("La fecha no puede ser posterior a hoy.")
        return fecha

    def clean(self):
        limpio = super().clean()
        parcela = producto = None
        if limpio.get("parcela"):
            parcela, _ = datos.parcela_y_finca(int(limpio["parcela"]))
        if limpio.get("producto"):
            producto = datos.producto(int(limpio["producto"]))

        superficie, dosis = limpio.get("superficie"), limpio.get("dosis")
        if parcela and superficie and superficie > parcela.superficie:
            self.add_error("superficie", self._es(
                f"La parcela mide {parcela.superficie} ha. Revisa la superficie."))
        if parcela and producto and parcela.cultivo not in producto.cultivos:
            self.add_error("producto", (
                f"{producto.nombre} no está autorizado en {parcela.cultivo.lower()}. "
                "Elige otro producto."))
        if producto and dosis and dosis > producto.dosis_max:
            self.add_error("dosis", self._es(
                f"La dosis máxima de {producto.nombre} es "
                f"{producto.dosis_max} {producto.unidad}/ha."))
        return limpio

    @staticmethod
    def _es(texto):
        """Coma decimal en los números del mensaje («0.35 ha» pasa a «0,35 ha»)."""
        return re.sub(r"(\d)\.(\d)", r"\1,\2", texto)
