/* Work orders table rendering, lifecycle action dialogs (assign/start/parts), and API fetch logic */

import { apiRequest } from "./api.js";

const tbody = document.getElementById("work-orders-body");
const countBadge = document.getElementById("wo-count");
const statusBanner = document.getElementById("wo-status");
const refreshBtn = document.getElementById("refresh-wo-btn");
const filterForm = document.getElementById("wo-filter-form");
const filterStatus = document.getElementById("filter-status");
const filterPriority = document.getElementById("filter-priority");
const clearFilterBtn = document.getElementById("clear-filter-btn");

const actionDialog = document.getElementById("wo-action-dialog");
const dialogTitle = document.getElementById("dialog-title");
const dialogConfirmText = document.getElementById("dialog-confirm-text");
const dialogFields = document.getElementById("dialog-fields");
const dialogForm = document.getElementById("dialog-form");
const dialogError = document.getElementById("dialog-error");
const dialogCancelBtn = document.getElementById("dialog-cancel-btn");
const dialogConfirmBtn = document.getElementById("dialog-confirm-btn");

let currentOrders = [];
let activeActionHandler = null;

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

function createActionButton(label, variantClass, ariaLabel, onClick) {
  const btn = document.createElement("button");
  btn.type = "button";
  btn.className = `btn btn-sm ${variantClass}`;
  btn.textContent = label;
  btn.setAttribute("aria-label", ariaLabel);
  btn.addEventListener("click", onClick);
  return btn;
}

export function openActionModal({ title, confirmText, confirmLabel, renderFields, onSubmit }) {
  if (!actionDialog) return;
  dialogTitle.textContent = title;
  dialogConfirmText.textContent = confirmText;
  dialogConfirmBtn.textContent = confirmLabel || "Confirm";
  dialogFields.textContent = "";
  dialogError.hidden = true;
  dialogError.textContent = "";
  renderFields(dialogFields);
  activeActionHandler = onSubmit;
  actionDialog.showModal();

  const firstInput = dialogFields.querySelector("input, select, textarea");
  if (firstInput) {
    firstInput.focus();
  } else {
    dialogCancelBtn.focus();
  }
}

function addTextField(container, { id, name, label, placeholder = "", required = false, value = "" }) {
  const group = document.createElement("div");
  group.className = "mb-3";
  const labelEl = document.createElement("label");
  labelEl.className = "form-label fw-semibold";
  labelEl.setAttribute("for", id);
  labelEl.textContent = label;

  const input = document.createElement("input");
  input.type = "text";
  input.className = "form-control";
  input.id = id;
  input.name = name;
  input.value = value;
  if (placeholder) input.placeholder = placeholder;
  if (required) input.required = true;

  group.append(labelEl, input);
  container.appendChild(group);
  return input;
}

function addSelectField(container, { id, name, label, options, value = "" }) {
  const group = document.createElement("div");
  group.className = "mb-3";
  const labelEl = document.createElement("label");
  labelEl.className = "form-label fw-semibold";
  labelEl.setAttribute("for", id);
  labelEl.textContent = label;

  const select = document.createElement("select");
  select.className = "form-select";
  select.id = id;
  select.name = name;
  for (const opt of options) {
    const optionEl = document.createElement("option");
    optionEl.value = opt.value;
    optionEl.textContent = opt.label;
    if (opt.value === value) optionEl.selected = true;
    select.appendChild(optionEl);
  }

  group.append(labelEl, select);
  container.appendChild(group);
  return select;
}

function addCheckboxField(container, { id, name, label, checked = false }) {
  const group = document.createElement("div");
  group.className = "form-check mb-3";
  const input = document.createElement("input");
  input.type = "checkbox";
  input.className = "form-check-input";
  input.id = id;
  input.name = name;
  input.checked = checked;

  const labelEl = document.createElement("label");
  labelEl.className = "form-check-label fw-semibold";
  labelEl.setAttribute("for", id);
  labelEl.textContent = label;

  group.append(input, labelEl);
  container.appendChild(group);
  return input;
}

function addNumberField(container, { id, name, label, min = "0", step = "1", placeholder = "", required = false, value = "" }) {
  const group = document.createElement("div");
  group.className = "mb-3";
  const labelEl = document.createElement("label");
  labelEl.className = "form-label fw-semibold";
  labelEl.setAttribute("for", id);
  labelEl.textContent = label;

  const input = document.createElement("input");
  input.type = "number";
  input.className = "form-control";
  input.id = id;
  input.name = name;
  input.min = min;
  input.step = step;
  input.value = value;
  if (placeholder) input.placeholder = placeholder;
  if (required) input.required = true;

  group.append(labelEl, input);
  container.appendChild(group);
  return input;
}

function openAssignModal(wo) {
  openActionModal({
    title: `Assign Technician — ${wo.wo_id}`,
    confirmText: `Confirm assigning a technician to ${wo.wo_id} (${wo.asset_id}, skill: ${wo.skill_required}).`,
    confirmLabel: "Confirm Assign",
    renderFields: (container) => {
      addTextField(container, {
        id: "assign-tech-id",
        name: "tech_id",
        label: "Technician ID (leave blank for auto-dispatch)",
        placeholder: "e.g. TECH-001",
      });
      addSelectField(container, {
        id: "assign-shift",
        name: "current_shift",
        label: "Shift",
        value: "A",
        options: [
          { value: "A", label: "Shift A (Morning)" },
          { value: "B", label: "Shift B (Afternoon)" },
          { value: "C", label: "Shift C (Night)" },
        ],
      });
    },
    onSubmit: async (formData) => {
      const payload = {
        current_shift: String(formData.get("current_shift") || "A"),
      };
      const techId = String(formData.get("tech_id") || "").trim();
      if (techId) {
        payload.tech_id = techId;
      }

      const result = await apiRequest(`/api/v1/work-orders/${encodeURIComponent(wo.wo_id)}/assign`, {
        method: "POST",
        body: JSON.stringify(payload),
      });
      showWoStatus("success", `Work order ${wo.wo_id} assigned to technician ${result.technician_id}.`);
      await loadWorkOrders();
    },
  });
}

function openStartModal(wo) {
  openActionModal({
    title: `Start Repair (LOTO) — ${wo.wo_id}`,
    confirmText: `Confirm Lock-Out / Tag-Out (LOTO) isolation before starting work on ${wo.asset_id}.`,
    confirmLabel: "Confirm Start",
    renderFields: (container) => {
      addCheckboxField(container, {
        id: "start-loto-confirmed",
        name: "lock_out_confirmed",
        label: "Lock-Out / Tag-Out (LOTO) physically applied and verified",
        checked: false,
      });
      addTextField(container, {
        id: "start-lock-number",
        name: "lock_number",
        label: "LOTO Lock Number (required for energized assets)",
        placeholder: "e.g. LOTO-104",
      });
    },
    onSubmit: async (formData) => {
      const payload = {
        lock_out_confirmed: formData.get("lock_out_confirmed") === "on",
        lock_number: String(formData.get("lock_number") || "").trim(),
      };
      const result = await apiRequest(`/api/v1/work-orders/${encodeURIComponent(wo.wo_id)}/start`, {
        method: "POST",
        body: JSON.stringify(payload),
      });
      showWoStatus("success", `Work order ${wo.wo_id} started (status: ${result.status}).`);
      await loadWorkOrders();
    },
  });
}

function openPartsModal(wo) {
  openActionModal({
    title: `Issue Spare Part — ${wo.wo_id}`,
    confirmText: `Confirm issuing spare parts to active work order ${wo.wo_id} (${wo.asset_id}).`,
    confirmLabel: "Confirm Issue Part",
    renderFields: (container) => {
      addTextField(container, {
        id: "parts-part-no",
        name: "part_no",
        label: "Part Number *",
        placeholder: "e.g. BRG-204",
        required: true,
      });
      addNumberField(container, {
        id: "parts-qty",
        name: "qty",
        label: "Quantity *",
        min: "1",
        step: "1",
        value: "1",
        required: true,
      });
      addNumberField(container, {
        id: "parts-unit-cost",
        name: "unit_cost",
        label: "Unit Cost (optional - defaults to spare stock price)",
        min: "0",
        step: "0.01",
        placeholder: "Leave blank to use stock unit cost",
        required: false,
      });
    },
    onSubmit: async (formData) => {
      const partNo = String(formData.get("part_no") || "").trim();
      const qty = Number.parseInt(String(formData.get("qty") || ""), 10);
      const rawUnitCost = String(formData.get("unit_cost") || "").trim();

      const payload = {
        part_no: partNo,
        qty: qty,
      };
      if (rawUnitCost !== "") {
        payload.unit_cost = Number.parseFloat(rawUnitCost);
      }
      const result = await apiRequest(`/api/v1/work-orders/${encodeURIComponent(wo.wo_id)}/parts`, {
        method: "POST",
        body: JSON.stringify(payload),
      });
      showWoStatus(
        "success",
        `Issued ${qty} x ${partNo} for ${wo.wo_id} (part issue ID: ${result.part_issue_id}).`
      );
      await loadWorkOrders();
    },
  });
}

export function buildActionButtons(wo) {
  const wrapper = document.createElement("div");
  wrapper.className = "wo-action-group";

  if (wo.status === "new" || wo.status === "assigned") {
    wrapper.appendChild(
      createActionButton("Assign", "btn-outline-primary", `Assign technician for ${wo.wo_id}`, () =>
        openAssignModal(wo)
      )
    );
  }
  if (wo.status === "assigned") {
    wrapper.appendChild(
      createActionButton("Start", "btn-outline-success", `Start repair with LOTO for ${wo.wo_id}`, () =>
        openStartModal(wo)
      )
    );
  }
  if (wo.status === "in_progress" || wo.status === "waiting_parts") {
    wrapper.appendChild(
      createActionButton("Issue Part", "btn-outline-dark", `Issue spare parts for ${wo.wo_id}`, () =>
        openPartsModal(wo)
      )
    );
  }

  if (wrapper.children.length === 0) {
    const info = document.createElement("span");
    info.className = "text-secondary small";
    info.textContent = wo.status === "closed" ? "Closed" : "Pending next step";
    wrapper.appendChild(info);
  }
  return wrapper;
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
    emptyCell.colSpan = 9;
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

    const actionsCell = document.createElement("td");
    actionsCell.appendChild(buildActionButtons(wo));

    row.append(
      idCell,
      assetCell,
      priorityCell,
      statusCell,
      skillCell,
      techCell,
      lotoCell,
      dueCell,
      actionsCell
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
    cell.colSpan = 9;
    cell.className = "text-center text-danger py-4";
    cell.textContent = `Could not load work orders: ${error.message}`;
    row.appendChild(cell);
    tbody.appendChild(row);
    showWoStatus("danger", `Failed to fetch work orders: ${error.message}`);
  }
}

if (dialogCancelBtn && actionDialog) {
  dialogCancelBtn.addEventListener("click", () => {
    actionDialog.close("cancel");
  });
  actionDialog.addEventListener("close", () => {
    actionDialog.returnValue = "";
  });
}

if (dialogForm && actionDialog) {
  dialogForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!activeActionHandler) return;
    dialogError.hidden = true;
    dialogConfirmBtn.disabled = true;

    try {
      await activeActionHandler(new FormData(dialogForm));
      actionDialog.close("confirm");
    } catch (error) {
      dialogError.textContent = error.message;
      dialogError.hidden = false;
    } finally {
      dialogConfirmBtn.disabled = false;
    }
  });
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
