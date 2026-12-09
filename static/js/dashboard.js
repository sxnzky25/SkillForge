(() => {
  const dataElement = document.querySelector("#dashboard-chart-data");
  if (!dataElement) {
    return;
  }

  const data = JSON.parse(dataElement.textContent);
  if (typeof Chart === "undefined") {
    document.querySelectorAll(".chart-wrap").forEach((container) => {
      container.textContent = "Charts could not be loaded. Refresh to try again.";
    });
    return;
  }

  const colors = ["#5274ec", "#39a778", "#aab4c3", "#e6a14e", "#8d69dc", "#45a4b8"];
  const chartDefaults = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        labels: {
          color: "#758198",
          usePointStyle: true,
          boxWidth: 8,
          padding: 16,
          font: { family: "Inter, system-ui, sans-serif", size: 11 },
        },
      },
    },
  };

  const createChart = (id, type, chartData, options = {}) => {
    const canvas = document.getElementById(id);
    if (!canvas) {
      return;
    }

    new Chart(canvas, {
      type,
      data: chartData,
      options: { ...chartDefaults, ...options },
    });
  };

  createChart(
    "project-status-chart",
    "doughnut",
    {
      labels: data.project_status.labels,
      datasets: [{
        data: data.project_status.values,
        backgroundColor: colors.slice(0, data.project_status.labels.length),
        borderWidth: 0,
        hoverOffset: 5,
      }],
    },
    {
      cutout: "68%",
      plugins: { ...chartDefaults.plugins, legend: { ...chartDefaults.plugins.legend, position: "bottom" } },
    },
  );

  createChart(
    "skill-category-chart",
    "bar",
    {
      labels: data.skill_categories.labels,
      datasets: [{
        label: "Skills",
        data: data.skill_categories.values,
        backgroundColor: "#6b84ee",
        borderRadius: 6,
        maxBarThickness: 26,
      }],
    },
    {
      plugins: { ...chartDefaults.plugins, legend: { display: false } },
      scales: {
        x: { ticks: { color: "#8792a4", precision: 0 }, grid: { display: false } },
        y: { beginAtZero: true, ticks: { color: "#8792a4", precision: 0 }, grid: { color: "#edf0f6" } },
      },
    },
  );

  createChart(
    "skill-proficiency-chart",
    "bar",
    {
      labels: data.skill_proficiency.labels,
      datasets: [{
        label: "Skills",
        data: data.skill_proficiency.values,
        backgroundColor: colors.slice(0, data.skill_proficiency.labels.length),
        borderRadius: 6,
        maxBarThickness: 24,
      }],
    },
    {
      indexAxis: "y",
      plugins: { ...chartDefaults.plugins, legend: { display: false } },
      scales: {
        x: { beginAtZero: true, ticks: { color: "#8792a4", precision: 0 }, grid: { color: "#edf0f6" } },
        y: { ticks: { color: "#8792a4" }, grid: { display: false } },
      },
    },
  );

  createChart(
    "learning-hours-chart",
    "line",
    {
      labels: data.learning_weeks.labels,
      datasets: [{
        label: "Hours",
        data: data.learning_weeks.values,
        borderColor: "#5274ec",
        backgroundColor: "rgba(82, 116, 236, 0.12)",
        fill: true,
        tension: 0.35,
        pointRadius: 3,
      }],
    },
    {
      plugins: { ...chartDefaults.plugins, legend: { display: false } },
      scales: {
        x: { ticks: { color: "#8792a4" }, grid: { display: false } },
        y: { beginAtZero: true, ticks: { color: "#8792a4" }, grid: { color: "#edf0f6" } },
      },
    },
  );
})();
