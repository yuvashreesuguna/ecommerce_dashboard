/**
 * Filter state management and query-string serialization for the dashboard.
 */
window.DashboardFilters = (function () {
  function populateSelect(selectId, items, allLabel) {
    const select = document.getElementById(selectId);
    if (!select) return;
    const current = select.value;
    select.innerHTML = "";

    const defaultOpt = document.createElement("option");
    defaultOpt.value = "All";
    defaultOpt.textContent = allLabel;
    select.appendChild(defaultOpt);

    (items || []).forEach((item) => {
      const opt = document.createElement("option");
      opt.value = item;
      opt.textContent = item;
      select.appendChild(opt);
    });

    if (items && items.includes(current)) {
      select.value = current;
    }
  }

  function applyFilterOptions(options) {
    populateSelect("filter-category", options.categories, "All Categories");
    populateSelect("filter-region", options.regions, "All Regions");
    populateSelect("filter-payment", options.payment_methods, "All Methods");

    const startInput = document.getElementById("filter-start-date");
    const endInput = document.getElementById("filter-end-date");
    if (startInput && options.min_date) {
      startInput.min = options.min_date;
      startInput.max = options.max_date || "";
    }
    if (endInput && options.max_date) {
      endInput.min = options.min_date || "";
      endInput.max = options.max_date;
    }
  }

  function getActiveFilters() {
    return {
      category: document.getElementById("filter-category")?.value || "All",
      region: document.getElementById("filter-region")?.value || "All",
      payment_method: document.getElementById("filter-payment")?.value || "All",
      start_date: document.getElementById("filter-start-date")?.value || "",
      end_date: document.getElementById("filter-end-date")?.value || "",
    };
  }

  function buildQueryString(extraParams) {
    const filters = getActiveFilters();
    const params = new URLSearchParams();

    if (filters.category && filters.category !== "All") {
      params.set("category", filters.category);
    }
    if (filters.region && filters.region !== "All") {
      params.set("region", filters.region);
    }
    if (filters.payment_method && filters.payment_method !== "All") {
      params.set("payment_method", filters.payment_method);
    }
    if (filters.start_date) {
      params.set("start_date", filters.start_date);
    }
    if (filters.end_date) {
      params.set("end_date", filters.end_date);
    }

    if (extraParams) {
      Object.entries(extraParams).forEach(([key, val]) => {
        if (val !== undefined && val !== null && val !== "") {
          params.set(key, String(val));
        }
      });
    }

    const qs = params.toString();
    return qs ? `?${qs}` : "";
  }

  function resetFilters() {
    const cat = document.getElementById("filter-category");
    const reg = document.getElementById("filter-region");
    const pay = document.getElementById("filter-payment");
    const start = document.getElementById("filter-start-date");
    const end = document.getElementById("filter-end-date");

    if (cat) cat.value = "All";
    if (reg) reg.value = "All";
    if (pay) pay.value = "All";
    if (start) start.value = "";
    if (end) end.value = "";
  }

  return {
    applyFilterOptions,
    getActiveFilters,
    buildQueryString,
    resetFilters,
  };
})();
