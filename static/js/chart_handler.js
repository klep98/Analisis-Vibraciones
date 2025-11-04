let acelerometroChart = null;
let giroscopioChart = null;

document.addEventListener("DOMContentLoaded", () => {
  // Cargar por defecto "Reposo"
  cargarEstado("Reposo");

  // Clicks del dropdown
  document.querySelectorAll(".js-estado").forEach(a => {
    a.addEventListener("click", (e) => {
      e.preventDefault();
      const estado = a.getAttribute("data-estado");
      cargarEstado(estado);
    });
  });
});

function cargarEstado(estado) {
  fetch("/get_data", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({ estado })
  })
  .then(r => r.json())
  .then(data => {
    if (!data.ok) throw new Error(data.error || "Error desconocido");
    actualizarGraficas(data);
  })
  .catch(err => {
    console.error("Error al obtener datos:", err);
    alert("No se pudieron cargar los datos de " + estado + ":\n" + err.message);
  });
}

function crearGrafica(ctx, titulo, series) {
  return new Chart(ctx, {
    type: "line",
    data: {
      // Usamos índices como eje X
      labels: series.x.map((_, i) => i),
      datasets: [
        { label: "Eje X", data: series.x, borderColor: "red",   fill: false },
        { label: "Eje Y", data: series.y, borderColor: "green", fill: false },
        { label: "Eje Z", data: series.z, borderColor: "blue",  fill: false },
      ],
    },
    options: {
      responsive: true,
      animation: false,
      plugins: { legend: { position: "bottom" }, title: { display: false, text: titulo } },
      scales: {
        x: { title: { display: true, text: "Muestras" }, ticks: { maxTicksLimit: 10 } },
        y: { title: { display: true, text: titulo } }
      }
    }
  });
}

function actualizarGraficas(data) {
  // Destruir instancias anteriores para evitar fugas de memoria
  if (acelerometroChart) acelerometroChart.destroy();
  if (giroscopioChart) giroscopioChart.destroy();

  const accCtx  = document.getElementById("acelerometroChart").getContext("2d");
  const giroCtx = document.getElementById("giroscopioChart").getContext("2d");

  acelerometroChart = crearGrafica(accCtx,  "Acelerómetro (mg)", data.acelerometro);
  giroscopioChart   = crearGrafica(giroCtx, "Giroscopio (mdps)", data.giroscopio);
}
