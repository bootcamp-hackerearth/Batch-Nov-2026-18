/* Work orders table fetching and rendering from GET /api/v1/work-orders */

import { apiRequest } from "./api.js";

const tbody = document.getElementById("work-orders-body");
const countBadge = document.getElementById("wo-count");
const statusBanner = document.getElementById("wo-status");
const refreshBtn = document.getElementById("refresh-wo-btn");
const filterForm = document.getElementById("wo-filter-form");
const filterStatus = document.getElementById("filter-status");
const filterPriority = document.getElementById("filter-priority");
const clearFilterBtn = document.getElementById("clear-filter-btn");

let currentOrders = [];

export function showWoStatus(type, message) {
  if (!statusBanner) return;
  statusBanner.className = `alert alert-${type} mt-2 mb-0`;
  statusBanner.setAttribute("role", type === "danger" ? "alert" : "status");
  statusBanner.textContent = message;
  statusBanner.hidden = false;
}

function makeBadge(text, colorClass) {
  const span = document.createElement("span");
  span.className = `badge ${colorClass}`;
  span.textContent = text;
  return span;
}

function priorityBadgeClass(priority) {
  const map = {
    P1: "text-bg-danger",
    P2: "text-bg-warning text-dark",
    P3: "text-bg-primary",
    P4: "text-bg-secondary",
  };
  return map[priority] || "text-bg-secondary";
}

function statusBadgeClass(status) {
  const map = {
    new: "text-bg-secondary",
    assigned: "text-bg-info text-dark",
    in_progress: "text-bg-primary",
    waiting_parts: "text-bg-warning text-dark",
    completed: "text-bg-success",
    closed: "text-bg-dark",
  };
  return map[status] || "text-bg-secondary";
}

function formatDueDate(isoValue) {
  if (!isoValue) return "-";
  const date = new Date(isoValue);
  if (Number.isNaN(date.getTime())) return isoValue;
  return date.toLocaleString([], {
    year: "numeric",
    month: "short",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function currentFilters() {
  const params = {};
  if (filterStatus && filterStatus.value) {
    params.status = filterStatus.value;
  }
  if (filterPriority && filterPriority.value) {
    params.priority = filterPriority.value;
  }
  return params;
}

export function renderWorkOrders(orders) {
  if (!tbody) return;
  tbody.textContent = "";

  if (countBadge) {
    const unit = orders.length === 1 ? "item" : "items";
    countBadge.textContent = `${orders.length} ${unit}`;
  }

  if (orders.length === 0) {
    const emptyRow = document.createElement("tr");
    const emptyCell = document.createElement("td");
    emptyCell.colSpan = 8;
    emptyCell.className = "text-center text-secondary py-4";
    emptyCell.textContent = "No work orders found.";
    emptyRow.appendChild(emptyCell);
    tbody.appendChild(emptyRow);
    return;
  }

  for (const wo of orders) {
    const row = document.createElement("tr");

    const idCell = document.createElement("th");
    idCell.scope = "row";
    idCell.className = "fw-semibold text-nowrap";
    idCell.textContent = wo.wo_id;

    const assetCell = document.createElement("td");
    assetCell.textContent = wo.asset_id;

    const priorityCell = document.createElement("td");
    priorityCell.appendChild(makeBadge(wo.priority, priorityBadgeClass(wo.priority)));

    const statusCell = document.createElement("td");
    statusCell.appendChild(makeBadge(wo.status, statusBadgeClass(wo.status)));

    const skillCell = document.createElement("td");
    skillCell.textContent = wo.skill_required || "-";

    const techCell = document.createElement("td");
    techCell.textContent = wo.technician_id || "Unassigned";

    const lotoCell = document.createElement("td");
    if (wo.lock_out_confirmed) {
      lotoCell.textContent = `Yes (${wo.lock_number || "verified"})`;
    } else {
      lotoCell.textContent = "No";
    }

    const dueCell = document.createElement("td");
    dueCell.className = "text-nowrap";
    dueCell.textContent = formatDueDate(wo.due_by);

    row.append(
      idCell,
      assetCell,
      priorityCell,
      statusCell,
      skillCell,
      techCell,
      lotoCell,
      dueCell
    );
    tbody.appendChild(row);
  }
}

export async function loadWorkOrders(queryParams = currentFilters()) {
  if (!tbody) return;
  const params = new URLSearchParams();
  if (queryParams.status) params.set("status", queryParams.status);
  if (queryParams.priority) params.set("priority", queryParams.priority);
  const queryString = params.toString();
  const path = queryString ? `/api/v1/work-orders?${queryString}` : "/api/v1/work-orders";

  try {
    currentOrders = await apiRequest(path);
    renderWorkOrders(currentOrders);
  } catch (error) {
    tbody.textContent = "";
    const row = document.createElement("tr");
    const cell = document.createElement("td");
    cell.colSpan = 8;
    cell.className = "text-center text-danger py-4";
    cell.textContent = `Could not load work orders: ${error.message}`;
    row.appendChild(cell);
    tbody.appendChild(row);
    showWoStatus("danger", `Failed to fetch work orders: ${error.message}`);
  }
}

if (filterForm) {
  filterForm.addEventListener("submit", (event) => {
    event.preventDefault();
    loadWorkOrders(currentFilters());
  });
}

if (clearFilterBtn && filterForm) {
  clearFilterBtn.addEventListener("click", () => {
    filterForm.reset();
    loadWorkOrders({});
  });
}

if (refreshBtn) {
  refreshBtn.addEventListener("click", () => {
    loadWorkOrders(currentFilters());
  });
}

loadWorkOrders();
