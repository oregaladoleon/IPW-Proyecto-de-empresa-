/* JS solo para cuestiones visuales. Sin él la web funciona igual:
   las comprobaciones de verdad las hace Django en forms.py. */
(function () {
  "use strict";

  // Letra más grande (se recuerda en este navegador)
  var raiz = document.documentElement;
  var botones = document.querySelectorAll("[data-tamano]");
  function tamano(grande) {
    raiz.classList.toggle("letra-grande", grande);
    botones.forEach(function (b) {
      b.hidden = false;
      b.setAttribute("aria-pressed", grande);
    });
    try { localStorage.setItem("letra-grande", grande ? "1" : ""); } catch (e) { /* sin almacenamiento */ }
  }
  var guardado = "";
  try { guardado = localStorage.getItem("letra-grande"); } catch (e) { /* sin almacenamiento */ }
  tamano(guardado === "1");
  botones.forEach(function (b) {
    b.addEventListener("click", function () { tamano(!raiz.classList.contains("letra-grande")); });
  });

  // Imprimir el informe
  document.querySelectorAll("[data-imprimir]").forEach(function (b) {
    b.hidden = false;
    b.addEventListener("click", function () { window.print(); });
  });

  // Resumen en vivo del formulario de tratamiento
  var form = document.querySelector("[data-tratamiento]");
  if (!form) return;
  var datos = JSON.parse(document.getElementById("ayuda-js").textContent);
  var resumen = form.querySelector("[data-resumen]");
  resumen.hidden = false;

  function poner(clave, texto) { resumen.querySelector('[data-r="' + clave + '"]').textContent = texto; }
  function num(n) { return n.toLocaleString("es-ES", { maximumFractionDigits: 2 }); }

  function actualizar() {
    var parcela = datos.parcelas[form.parcela.value];
    var producto = datos.productos[form.producto.value];
    var dosis = parseFloat(form.dosis.value);
    var superficie = parseFloat(form.superficie.value);

    poner("cultivo", parcela ? parcela.cultivo + ", " + num(parcela.superficie) + " ha" : "Elige una parcela");
    poner("maxima", producto ? num(producto.dosis) + " " + producto.unidad + "/ha" : "Elige un producto");
    poner("cantidad", !producto ? "Elige un producto" : !(dosis > 0) ? "Falta la dosis" : !(superficie > 0) ? "Falta la superficie"
      : num(dosis * superficie) + " " + producto.unidad);

    var cosecha = "Elige un producto";
    if (producto && form.fecha.value) {
      var p = form.fecha.value.split("-");
      var fin = new Date(+p[0], +p[1] - 1, +p[2] + producto.plazo);
      cosecha = fin.toLocaleDateString("es-ES", { day: "numeric", month: "long", year: "numeric" });
    } else if (producto) { cosecha = "Falta la fecha"; }
    poner("cosecha", cosecha);

    var aviso = "";
    if (producto && parcela && producto.cultivos.indexOf(parcela.cultivo) < 0) {
      aviso = producto.nombre + " no está autorizado en " + parcela.cultivo.toLowerCase() + ".";
    } else if (producto && dosis > producto.dosis) {
      aviso = "La dosis supera el máximo de " + num(producto.dosis) + " " + producto.unidad + "/ha.";
    } else if (parcela && superficie > parcela.superficie) {
      aviso = "La superficie es mayor que la parcela.";
    }
    var caja = resumen.querySelector('[data-r="aviso"]');
    caja.textContent = aviso;
    caja.hidden = !aviso;
  }

  function proponerSuperficie() {
    var parcela = datos.parcelas[form.parcela.value];
    if (parcela) form.superficie.value = parcela.superficie;
  }
  form.parcela.addEventListener("change", proponerSuperficie);
  if (!form.superficie.value) proponerSuperficie();
  form.addEventListener("input", actualizar);
  form.addEventListener("change", actualizar);
  actualizar();

  // Tras un error, llevar el foco al primer campo que hay que corregir
  var malo = form.querySelector(".campo-error input, .campo-error select, .campo-error textarea");
  if (malo) malo.focus();
})();
