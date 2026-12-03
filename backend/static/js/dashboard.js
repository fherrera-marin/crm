// Mismos colores que $status-colors en static/scss/abstracts/_variables.scss.
const STATUS_COLORS = ["#0dcaf0", "#198754", "#6c757d", "#dc3545"];

let statusData = JSON.parse(document.getElementById("status-data").textContent);
let monthData = JSON.parse(document.getElementById("month-data").textContent);

new Chart(document.getElementById("status-chart"), {
  type: "doughnut",
  data: {
    labels: statusData.labels,
    datasets: [{ data: statusData.data, backgroundColor: STATUS_COLORS }],
  },
  options: {
    plugins: { legend: { position: "bottom" } },
  },
});

new Chart(document.getElementById("month-chart"), {
  type: "bar",
  data: {
    labels: monthData.labels,
    datasets: [{ label: "Interacciones", data: monthData.data, backgroundColor: "#0d6efd" }],
  },
  options: {
    plugins: { legend: { display: false } },
    scales: { y: { beginAtZero: true, ticks: { precision: 0 } } },
  },
});
