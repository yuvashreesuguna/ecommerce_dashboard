/**
 * Main controller for dashboard lifecycle, API communication, tables, and upload/export.
 */
(function () {
  const state = {
    viewMode: "preview", // "preview" | "browse"
    currentPage: 1,
    perPage: 25,
    totalPages: 1,
    latestPayload: null,
  };

  function formatCurrency(val) {
    return new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: "USD",
      maximumFractionDigits: 2,
    }).format(Number(val || 0));
  }

  function formatNumber(val) {
    return new Intl.NumberFormat("en-US").format(Number(val || 0));
  }

  function showToast(message, type = "success") {
    const toast = document.getElementById("status-toast");
    if (!toast) return;
    toast.textContent = message;
    toast.className = `toast ${type}`;
    toast.classList.remove("hidden");
    setTimeout(() => toast.classList.add("hidden"), 5000);
  }

  function setStatusPill(ready, totalRecords) {
    const pill = document.getElementById("dataset-status-pill");
    if (!pill) return;
    if (ready) {
      pill.textContent = `Dataset Active (${formatNumber(totalRecords)} rows)`;
      pill.className = "status-pill ready";
    } else {
      pill.textContent = "Dataset Not Loaded";
      pill.className = "status-pill waiting";
    }
  }

  function renderSchemaChips(columns) {
    const container = document.getElementById("expected-schema-chips");
    if (!container) return;
    container.innerHTML = "";
    (columns || []).forEach((col, idx) => {
      const chip = document.createElement("span");
      chip.className = "schema-chip";
      chip.textContent = `${idx + 1}. ${col}`;
      container.appendChild(chip);
    });
  }

  async function fetchJSON(url, options) {
    const res = await fetch(url, options);
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.error || data.message || `HTTP ${res.status}`);
    }
    return data;
  }

  async function initializeDashboard() {
    try {
      const status = await fetchJSON("/api/status");
      renderSchemaChips(status.required_columns);

      if (!status.dataset_ready) {
        setStatusPill(false, 0);
        document.getElementById("empty-state-panel")?.classList.remove("hidden");
        document.getElementById("dashboard-main")?.classList.add("hidden");
        return;
      }

      document.getElementById("empty-state-panel")?.classList.add("hidden");
      document.getElementById("dashboard-main")?.classList.remove("hidden");
      setStatusPill(true, status.total_records);

      const filterOpts = await fetchJSON("/api/filters");
      window.DashboardFilters.applyFilterOptions(filterOpts);
      await Promise.all([loadDashboardData(), loadPreprocessingAudit()]);
    } catch (err) {
      showToast(`Initialization failed: ${err.message}`, "error");
    }
  }

  async function loadPreprocessingAudit() {
    const audit = await fetchJSON("/api/preprocessing");
    if (!audit.dataset_ready) return;

    const caption = document.getElementById("preprocessing-summary-caption");
    const cr = audit.cleaning_report;
    if (caption) {
      if (cr) {
        caption.textContent =
          `Cleaned ${formatNumber(cr.cleaned_rows)} rows (${cr.exact_duplicates_removed} exact + ${cr.duplicate_orders_removed} order_id duplicates removed, ${cr.invalid_dates_repaired} dates repaired).`;
      } else {
        caption.textContent =
          `Active dataset (${formatNumber(audit.row_count)} rows) — IQR & Z-score audit across numeric columns.`;
      }
    }

    const tbody = document.querySelector("#outlier-audit-table tbody");
    if (tbody) {
      tbody.innerHTML = "";
      Object.entries(audit.outlier_investigation || {}).forEach(([col, stats]) => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
          <td><code>${col}</code></td>
          <td>${stats.min}</td>
          <td>${stats.q1}</td>
          <td>${stats.median}</td>
          <td>${stats.q3}</td>
          <td>${stats.max}</td>
          <td>[${stats.iqr_lower_bound}, ${stats.iqr_upper_bound}]</td>
          <td>${formatNumber(stats.iqr_outlier_count)} (${stats.iqr_outlier_pct}%)</td>
          <td>${formatNumber(stats.zscore_outlier_count)}</td>
        `;
        tbody.appendChild(tr);
      });
    }

    const chips = document.getElementById("engineered-features-chips");
    if (chips) {
      chips.innerHTML = "";
      (audit.engineered_features || []).forEach((feat) => {
        const span = document.createElement("span");
        span.className = "schema-chip";
        span.textContent = `+ ${feat}`;
        chips.appendChild(span);
      });
    }
  }

  async function loadDashboardData() {
    const qs = window.DashboardFilters.buildQueryString();
    const payload = await fetchJSON(`/api/dashboard${qs}`);

    if (!payload.dataset_ready) {
      setStatusPill(false, 0);
      document.getElementById("empty-state-panel")?.classList.remove("hidden");
      document.getElementById("dashboard-main")?.classList.add("hidden");
      return;
    }

    state.latestPayload = payload;
    setStatusPill(true, payload.record_summary.total_records);
    renderKPIs(payload);
    window.DashboardCharts.renderAll(payload);
    renderCategoryTable(payload.products?.categories || []);
    renderTopCustomersTable(payload.customers?.top_customers || []);

    if (state.viewMode === "preview") {
      renderRecordsRows(payload.sample_preview || []);
      updateRecordsHeader(payload.record_summary);
    } else {
      await loadPaginatedRecords(state.currentPage);
    }
  }

  function renderKPIs(payload) {
    const kpis = payload.sales?.kpis || {};
    const custSummary = payload.customers?.summary || {};
    const delivSummary = payload.delivery?.summary || {};
    const rec = payload.record_summary || {};

    document.getElementById("kpi-total-revenue").textContent = formatCurrency(kpis.total_revenue);
    document.getElementById("kpi-record-count").textContent =
      `${formatNumber(rec.filtered_records)} of ${formatNumber(rec.total_records)} records`;

    document.getElementById("kpi-total-orders").textContent = formatNumber(kpis.total_orders);
    document.getElementById("kpi-units-sold").textContent = `${formatNumber(kpis.total_units_sold)} units sold`;

    document.getElementById("kpi-aov").textContent = formatCurrency(kpis.average_order_value);
    document.getElementById("kpi-unique-customers").textContent =
      `${formatNumber(kpis.unique_customers)} unique customers`;

    document.getElementById("kpi-repeat-rate").textContent = `${custSummary.repeat_purchase_rate_pct || 0}%`;
    document.getElementById("kpi-clv").textContent =
      `Avg CLV: ${formatCurrency(custSummary.avg_customer_lifetime_value)}`;

    document.getElementById("kpi-avg-discount").textContent = `${kpis.average_discount_pct || 0}%`;
    document.getElementById("kpi-avg-delivery").textContent = `${kpis.average_delivery_days || 0} days`;
    document.getElementById("kpi-ontime-rate").textContent =
      `On-time (≤5d): ${delivSummary.on_time_rate_pct || 0}%`;

    document.getElementById("kpi-avg-rating").textContent = `${kpis.average_customer_rating || 0} / 5`;
    document.getElementById("kpi-delivery-corr").textContent =
      `Delivery corr: ${delivSummary.delivery_rating_correlation ?? 0}`;

    document.getElementById("kpi-columns-count").textContent = String(rec.column_count || 12);
  }

  function renderCategoryTable(categories) {
    const tbody = document.querySelector("#category-table tbody");
    if (!tbody) return;
    tbody.innerHTML = "";
    categories.forEach((row) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td><strong>${row.product_category}</strong></td>
        <td>${formatNumber(row.orders)}</td>
        <td>${formatNumber(row.units_sold)}</td>
        <td>${formatCurrency(row.avg_unit_price)}</td>
        <td>${row.avg_discount_pct}%</td>
        <td>${row.avg_rating}</td>
        <td>${formatCurrency(row.revenue)}</td>
        <td>${row.revenue_share_pct}%</td>
      `;
      tbody.appendChild(tr);
    });
  }

  function renderTopCustomersTable(customers) {
    const tbody = document.querySelector("#top-customers-table tbody");
    if (!tbody) return;
    tbody.innerHTML = "";
    customers.forEach((row) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td><code>${row.customer_id}</code></td>
        <td>${formatNumber(row.orders)}</td>
        <td>${formatNumber(row.units_purchased)}</td>
        <td>${row.avg_rating}</td>
        <td><strong>${formatCurrency(row.total_revenue)}</strong></td>
      `;
      tbody.appendChild(tr);
    });
  }

  function renderRecordsRows(rows) {
    const tbody = document.querySelector("#records-table tbody");
    if (!tbody) return;
    tbody.innerHTML = "";
    if (!rows || rows.length === 0) {
      const tr = document.createElement("tr");
      tr.innerHTML = `<td colspan="12" style="text-align:center;color:var(--text-muted);padding:20px;">No records match the selected filters.</td>`;
      tbody.appendChild(tr);
      return;
    }
    rows.forEach((row) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td>${row.order_id}</td>
        <td>${row.order_date ?? ""}</td>
        <td>${row.customer_id}</td>
        <td>${row.product_category}</td>
        <td>${row.region}</td>
        <td>${row.quantity}</td>
        <td>${formatCurrency(row.unit_price)}</td>
        <td>${row.discount ?? 0}</td>
        <td>${row.payment_method}</td>
        <td>${row.delivery_days}</td>
        <td>${row.customer_rating}</td>
        <td><strong>${formatCurrency(row.revenue)}</strong></td>
      `;
      tbody.appendChild(tr);
    });
  }

  function updateRecordsHeader(summary) {
    const titleEl = document.getElementById("records-table-title");
    const captionEl = document.getElementById("records-table-caption");
    const paginationEl = document.getElementById("pagination-bar");

    if (state.viewMode === "preview") {
      if (titleEl) {
        titleEl.textContent = "Sample Preview (First 10 Rows — All 12 Columns Retained)";
      }
      if (captionEl && summary) {
        captionEl.textContent =
          `Showing first ${summary.sample_preview_count} rows as a preview; all KPIs and charts aggregate all ${formatNumber(summary.filtered_records)} filtered records.`;
      }
      paginationEl?.classList.add("hidden");
    } else {
      if (titleEl) {
        titleEl.textContent = "All Filtered Records (Paginated — All 12 Columns)";
      }
      paginationEl?.classList.remove("hidden");
    }
  }

  async function loadPaginatedRecords(page) {
    const qs = window.DashboardFilters.buildQueryString({
      page,
      per_page: state.perPage,
    });
    const res = await fetchJSON(`/api/records${qs}`);
    state.currentPage = res.page;
    state.totalPages = Math.max(1, res.total_pages || 1);

    renderRecordsRows(res.records || []);
    updateRecordsHeader(state.latestPayload?.record_summary);
    const captionEl = document.getElementById("records-table-caption");
    if (captionEl) {
      captionEl.textContent = `Page ${state.currentPage} of ${state.totalPages} (${formatNumber(res.total_records)} total filtered records).`;
    }
    const indicator = document.getElementById("page-indicator");
    if (indicator) {
      indicator.textContent = `Page ${state.currentPage} of ${state.totalPages}`;
    }
  }

  function bindEvents() {
    document.getElementById("apply-filters-btn")?.addEventListener("click", () => {
      state.currentPage = 1;
      loadDashboardData().catch((e) => showToast(e.message, "error"));
    });

    document.getElementById("reset-filters-btn")?.addEventListener("click", () => {
      window.DashboardFilters.resetFilters();
      state.currentPage = 1;
      loadDashboardData().catch((e) => showToast(e.message, "error"));
    });

    document.getElementById("mode-preview-btn")?.addEventListener("click", () => {
      state.viewMode = "preview";
      document.getElementById("mode-preview-btn").className = "btn btn-sm btn-primary";
      document.getElementById("mode-browse-btn").className = "btn btn-sm btn-outline";
      if (state.latestPayload) {
        renderRecordsRows(state.latestPayload.sample_preview || []);
        updateRecordsHeader(state.latestPayload.record_summary);
      }
    });

    document.getElementById("mode-browse-btn")?.addEventListener("click", () => {
      state.viewMode = "browse";
      state.currentPage = 1;
      document.getElementById("mode-browse-btn").className = "btn btn-sm btn-primary";
      document.getElementById("mode-preview-btn").className = "btn btn-sm btn-outline";
      loadPaginatedRecords(1).catch((e) => showToast(e.message, "error"));
    });

    document.getElementById("prev-page-btn")?.addEventListener("click", () => {
      if (state.currentPage > 1) {
        loadPaginatedRecords(state.currentPage - 1).catch((e) => showToast(e.message, "error"));
      }
    });

    document.getElementById("next-page-btn")?.addEventListener("click", () => {
      if (state.currentPage < state.totalPages) {
        loadPaginatedRecords(state.currentPage + 1).catch((e) => showToast(e.message, "error"));
      }
    });

    document.getElementById("run-pipeline-btn")?.addEventListener("click", async () => {
      try {
        const res = await fetchJSON("/api/pipeline/run", { method: "POST" });
        const rows = res.summary?.cleaning_report?.cleaned_rows || 0;
        showToast(`Pipeline completed: ${formatNumber(rows)} rows processed across 12 columns.`);
        await initializeDashboard();
      } catch (err) {
        showToast(err.message, "error");
      }
    });

    document.getElementById("csv-upload-input")?.addEventListener("change", async (event) => {
      const file = event.target.files?.[0];
      if (!file) return;
      const formData = new FormData();
      formData.append("file", file);

      try {
        const res = await fetchJSON("/api/upload", {
          method: "POST",
          body: formData,
        });
        showToast(
          `Uploaded & processed ${formatNumber(res.total_records)} rows (${res.columns_retained} columns retained).`
        );
        await initializeDashboard();
      } catch (err) {
        showToast(err.message, "error");
      } finally {
        event.target.value = "";
      }
    });

    document.getElementById("generate-reports-btn")?.addEventListener("click", async () => {
      try {
        await fetchJSON("/api/reports/generate", { method: "POST" });
        showToast("Generated analysis_report.md, business_insights.md, and PNG charts in reports/.");
      } catch (err) {
        showToast(err.message, "error");
      }
    });

    document.getElementById("export-csv-btn")?.addEventListener("click", () => {
      if (!state.latestPayload) {
        showToast("Load or upload a dataset before exporting.", "error");
        return;
      }
      const qs = window.DashboardFilters.buildQueryString();
      window.location.href = `/api/export${qs}`;
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    bindEvents();
    initializeDashboard();
  });
})();
