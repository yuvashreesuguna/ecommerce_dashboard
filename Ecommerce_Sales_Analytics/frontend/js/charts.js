/**
 * Chart.js visualizations for sales, product, regional, payment, delivery, and ratings.
 */
window.DashboardCharts = (function () {
  const chartInstances = {};

  const PALETTE = [
    "#6366f1",
    "#10b981",
    "#f59e0b",
    "#06b6d4",
    "#ec4899",
    "#8b5cf6",
    "#84cc16",
  ];

  const baseGridOptions = {
    color: "rgba(148, 163, 184, 0.14)",
  };

  const baseTickColor = "#94a3b8";

  function upsertChart(canvasId, config) {
    const canvas = document.getElementById(canvasId);
    if (!canvas || typeof Chart === "undefined") return;

    if (chartInstances[canvasId]) {
      chartInstances[canvasId].destroy();
    }
    chartInstances[canvasId] = new Chart(canvas.getContext("2d"), config);
  }

  function renderAll(payload) {
    renderMonthlyTrend(payload.sales?.monthly_trend || []);
    renderCategoryRevenue(payload.products?.categories || []);
    renderRegionalRevenue(payload.regions?.regions || []);
    renderPaymentMethods(payload.sales?.payment_methods || []);
    renderDeliveryRating(payload.delivery?.speed_tiers || []);
    renderDiscountImpact(payload.sales?.discount_brackets || []);
    renderRatingDistribution(payload.customers?.rating_distribution || []);
  }

  function renderMonthlyTrend(rows) {
    upsertChart("monthlyTrendChart", {
      type: "line",
      data: {
        labels: rows.map((r) => r.month),
        datasets: [
          {
            label: "Revenue ($)",
            data: rows.map((r) => r.revenue),
            borderColor: "#6366f1",
            backgroundColor: "rgba(99, 102, 241, 0.18)",
            fill: true,
            tension: 0.3,
            yAxisID: "y",
          },
          {
            label: "Orders",
            data: rows.map((r) => r.orders),
            borderColor: "#10b981",
            backgroundColor: "rgba(16, 185, 129, 0.12)",
            borderDash: [4, 4],
            tension: 0.3,
            yAxisID: "y1",
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { mode: "index", intersect: false },
        plugins: { legend: { labels: { color: "#e2e8f0" } } },
        scales: {
          x: { grid: baseGridOptions, ticks: { color: baseTickColor } },
          y: {
            type: "linear",
            position: "left",
            grid: baseGridOptions,
            ticks: { color: baseTickColor },
          },
          y1: {
            type: "linear",
            position: "right",
            grid: { drawOnChartArea: false },
            ticks: { color: baseTickColor },
          },
        },
      },
    });
  }

  function renderCategoryRevenue(rows) {
    upsertChart("categoryRevenueChart", {
      type: "bar",
      data: {
        labels: rows.map((r) => r.product_category),
        datasets: [
          {
            label: "Revenue ($)",
            data: rows.map((r) => r.revenue),
            backgroundColor: rows.map((_, i) => PALETTE[i % PALETTE.length]),
            borderRadius: 6,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          x: { grid: { display: false }, ticks: { color: baseTickColor } },
          y: { grid: baseGridOptions, ticks: { color: baseTickColor } },
        },
      },
    });
  }

  function renderRegionalRevenue(rows) {
    upsertChart("regionalRevenueChart", {
      type: "bar",
      data: {
        labels: rows.map((r) => r.region),
        datasets: [
          {
            label: "Revenue ($)",
            data: rows.map((r) => r.revenue),
            backgroundColor: "#06b6d4",
            borderRadius: 6,
            yAxisID: "y",
          },
          {
            label: "Avg Order Value ($)",
            data: rows.map((r) => r.avg_order_value),
            type: "line",
            borderColor: "#f59e0b",
            backgroundColor: "#f59e0b",
            yAxisID: "y1",
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { labels: { color: "#e2e8f0" } } },
        scales: {
          x: { grid: { display: false }, ticks: { color: baseTickColor } },
          y: { grid: baseGridOptions, ticks: { color: baseTickColor } },
          y1: {
            position: "right",
            grid: { drawOnChartArea: false },
            ticks: { color: baseTickColor },
          },
        },
      },
    });
  }

  function renderPaymentMethods(rows) {
    upsertChart("paymentMethodChart", {
      type: "doughnut",
      data: {
        labels: rows.map((r) => r.payment_method),
        datasets: [
          {
            data: rows.map((r) => r.revenue),
            backgroundColor: rows.map((_, i) => PALETTE[i % PALETTE.length]),
            borderColor: "#1e293b",
            borderWidth: 2,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: "right", labels: { color: "#e2e8f0" } },
        },
      },
    });
  }

  function renderDeliveryRating(rows) {
    upsertChart("deliveryRatingChart", {
      type: "bar",
      data: {
        labels: rows.map((r) => r.tier),
        datasets: [
          {
            label: "Orders",
            data: rows.map((r) => r.orders),
            backgroundColor: "#8b5cf6",
            borderRadius: 6,
            yAxisID: "y",
          },
          {
            label: "Avg Rating",
            data: rows.map((r) => r.avg_rating),
            type: "line",
            borderColor: "#10b981",
            backgroundColor: "#10b981",
            yAxisID: "y1",
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { labels: { color: "#e2e8f0" } } },
        scales: {
          x: { grid: { display: false }, ticks: { color: baseTickColor } },
          y: { grid: baseGridOptions, ticks: { color: baseTickColor } },
          y1: {
            position: "right",
            min: 0,
            max: 5,
            grid: { drawOnChartArea: false },
            ticks: { color: baseTickColor },
          },
        },
      },
    });
  }

  function renderDiscountImpact(rows) {
    upsertChart("discountImpactChart", {
      type: "bar",
      data: {
        labels: rows.map((r) => r.bracket),
        datasets: [
          {
            label: "Total Revenue ($)",
            data: rows.map((r) => r.revenue),
            backgroundColor: "#ec4899",
            borderRadius: 6,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          x: { grid: { display: false }, ticks: { color: baseTickColor } },
          y: { grid: baseGridOptions, ticks: { color: baseTickColor } },
        },
      },
    });
  }

  function renderRatingDistribution(rows) {
    upsertChart("ratingDistChart", {
      type: "bar",
      data: {
        labels: rows.map((r) => r.rating_bucket),
        datasets: [
          {
            label: "Orders",
            data: rows.map((r) => r.count),
            backgroundColor: ["#ef4444", "#f97316", "#f59e0b", "#84cc16", "#10b981"],
            borderRadius: 6,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          x: { grid: { display: false }, ticks: { color: baseTickColor } },
          y: { grid: baseGridOptions, ticks: { color: baseTickColor } },
        },
      },
    });
  }

  return { renderAll };
})();
