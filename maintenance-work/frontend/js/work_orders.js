/* Work orders queue, P1 urgent strip, 300 ms search, lifecycle stepper, and Assign/Start/Parts/Complete/Close */

import { apiRequest, formatUtcTimestamp, shortUuid, statusLabel } from "./api.js";
import { validateDispatchInput, validateLotoInput } from "./validation.js";

const tbody = document.getElementById("work-orders-body");
const countBadge = document.getElementById("wo-count");
const searchSummary = document.getElementById("search-summary");
const statusBanner = document.getElementById("wo-status");
const p1Strip = document.getElementById("p1-alert-strip");
const p1StripText = document.getElementById("p1-alert-text");
const p1FilterBtn = document.getElementById("p1-filter-btn");
const searchInput = document.getElementById("wo-search-input");
const filterForm = document.getElementById("wo-filter-form");
const filterStatus = document.getElementById("filter-status");
const filterPriority = document.getElementById("filter-priority");
const clearFilterBtn = document.getElementById("clear-filter-btn");
const refreshBtn = document.getElementById("refresh-wo-btn");

const stepperEl = document.getElementById("wo-lifecycle-stepper");
const panelEmpty = document.getElementById("action-panel-empty");
const panelForm = document.getElementById("action-panel-form");
const panelTitle = document.getElementById("action-panel-title");
const panelSubtitle = document.getElementById("action-panel-subtitle");
const panelFields = document.getElementById("action-panel-fields");
const panelError = document.getElementById("action-panel-error");
const panelCancelBtn = document.getElementById("action-panel-cancel-btn");
const panelConfirmBtn = document.getElementById("action-panel-confirm-btn");

const STEP_ORDER = [
  { key: "new", label: "New" },
  { key: "assigned", label: "Assigned" },
  { key: "in_progress", label: "In Progress" },
  { key: "completed", label: "Completed" },
  { key: "closed", label: "Closed" },
];

let allOrders = [];
let selectedWoId = null;
let activeHandler = null;
let debounceTimer = null;

function renderStepper(currentStatus) {
  if (!stepperEl) return;
  stepperEl.textContent = "";

  const normalized = currentStatus === "waiting_parts" ? "in_progress" : currentStatus;
  let activeIndex = -1;
  for (let i = 0; i < STEP_ORDER.length; i += 1) {
    if (STEP_ORDER[i].key === normalized) {
      activeIndex = i;
      break;
    }
  }

  for (let i = 0; i < STEP_ORDER.length; i += 1) {
    const step = STEP_ORDER[i];
    const node = document.createElement("div");
    let cls = "step-node";
    if (activeIndex >= 0 && i < activeIndex) {
      cls += " done";
    } else if (i === activeIndex) {
      cls += " active";
    }
    node.className = cls;
    node.textContent = step.label;
    stepperEl.appendChild(node);
  }
}

function showBanner(type, message) {
  if (!statusBanner) return;
  statusBanner.className = `alert alert-${type} mt-3 mb-0`;
  statusBanner.setAttribute("role", type === "danger" ? "alert" : "status");
  statusBanner.textContent = message;
  statusBanner.hidden = false;
}

function makeBadge(text, className) {
  const span = document.createElement("span");
  span.className = `badge rounded-pill ${className}`;
  span.textContent = text;
  return span;
}

function priorityBadgeClass(priority) {
  const map = {
    P1: "text-bg-danger",
    P2: "text-bg-warning text-dark",
    P3: "text-bg-dark",
    P4: "text-bg-secondary",
  };
  return map[priority] || "text-bg-secondary";
}

function statusBadgeClass(status) {
  return `badge-status-${status || "new"}`;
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

function addTextField(container, { id, name, label, placeholder = "", required = false, value = "", listId = "" }) {
  const group = document.createElement("div");
  group.className = "mb-3";
  const labelEl = document.createElement("label");
  labelEl.className = "form-label fw-semibold small mb-1";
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
  if (listId) input.setAttribute("list", listId);

  group.append(labelEl, input);
  container.appendChild(group);
  return input;
}

function addTextareaField(container, { id, name, label, placeholder = "", required = false, rows = 3 }) {
  const group = document.createElement("div");
  group.className = "mb-3";
  const labelEl = document.createElement("label");
  labelEl.className = "form-label fw-semibold small mb-1";
  labelEl.setAttribute("for", id);
  labelEl.textContent = label;

  const area = document.createElement("textarea");
  area.className = "form-control";
  area.id = id;
  area.name = name;
  area.rows = rows;
  if (placeholder) area.placeholder = placeholder;
  if (required) area.required = true;

  group.append(labelEl, area);
  container.appendChild(group);
  return area;
}

function addSelectField(container, { id, name, label, options, value = "" }) {
  const group = document.createElement("div");
  group.className = "mb-3";
  const labelEl = document.createElement("label");
  labelEl.className = "form-label fw-semibold small mb-1";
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

function addNumberField(container, { id, name, label, min = "0", step = "1", placeholder = "", required = false, value = "" }) {
  const group = document.createElement("div");
  group.className = "mb-3";
  const labelEl = document.createElement("label");
  labelEl.className = "form-label fw-semibold small mb-1";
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
  labelEl.className = "form-check-label fw-semibold small";
  labelEl.setAttribute("for", id);
  labelEl.textContent = label;

  group.append(input, labelEl);
  container.appendChild(group);
  return input;
}

function addRuleNote(container, text, boxClass = "rule-box") {
  const div = document.createElement("div");
  div.className = `${boxClass} mb-3`;
  div.textContent = text;
  container.appendChild(div);
  return div;
}

function closeActionPanel() {
  selectedWoId = null;
  activeHandler = null;
  renderStepper("");
  if (panelForm) panelForm.hidden = true;
  if (panelEmpty) panelEmpty.hidden = false;
  if (panelError) {
    panelError.hidden = true;
    panelError.textContent = "";
  }
  applySearchAndRender();
}

function openSideAction(wo, { title, subtitle, confirmLabel, renderFields, onSubmit }) {
  selectedWoId = wo.wo_id;
  activeHandler = onSubmit;
  renderStepper(wo.status);
  panelTitle.textContent = title;
  panelSubtitle.textContent = subtitle;
  panelConfirmBtn.textContent = confirmLabel || "Confirm";
  panelFields.textContent = "";
  panelError.hidden = true;
  panelError.textContent = "";
  renderFields(panelFields);

  panelEmpty.hidden = true;
  panelForm.hidden = false;
  applySearchAndRender();

  const firstInput = panelFields.querySelector("input, select, textarea");
  if (firstInput) {
    firstInput.focus();
  } else {
    panelConfirmBtn.focus();
  }
}

function openAssignPanel(wo) {
  openSideAction(wo, {
    title: "Assign Technician",
    subtitle: `${shortUuid(wo.wo_id)} | ${wo.asset_id} | Skill: ${wo.skill_required}`,
    confirmLabel: "Confirm Assign",
    renderFields: (container) => {
      const shiftSelect = addSelectField(container, {
        id: "assign-shift",
        name: "current_shift",
        label: "Current shift *",
        value: "A",
        options: [
          { value: "A", label: "Shift A (Morning)" },
          { value: "B", label: "Shift B (Afternoon)" },
          { value: "C", label: "Shift C (Night)" },
        ],
      });
      const techInput = addTextField(container, {
        id: "assign-tech-id",
        name: "tech_id",
        label: "Technician ID (leave blank for auto-dispatch)",
        placeholder: "e.g. TECH-01",
      });
      const ruleNote = addRuleNote(
        container,
        "R-03: Dispatch selects qualified skill and on-shift technician, same zone first, then fewest open work orders."
      );

      const syncDispatchHint = () => {
        const msg = validateDispatchInput(shiftSelect.value, techInput.value.trim());
        if (msg) {
          ruleNote.className = "rule-box rule-box-danger mb-3";
          ruleNote.textContent = msg;
        } else {
          ruleNote.className = "rule-box mb-3";
          ruleNote.textContent =
            "R-03: Dispatch selects qualified skill and on-shift technician, same zone first, then fewest open work orders.";
        }
      };
      shiftSelect.addEventListener("change", syncDispatchHint);
      techInput.addEventListener("input", syncDispatchHint);
    },
    onSubmit: async (formData) => {
      const shift = String(formData.get("current_shift") || "A");
      const techId = String(formData.get("tech_id") || "").trim();
      const validationMsg = validateDispatchInput(shift, techId);
      if (validationMsg) {
        throw new Error(validationMsg);
      }

      const payload = { current_shift: shift };
      if (techId) payload.tech_id = techId;

      const result = await apiRequest(`/api/v1/work-orders/${encodeURIComponent(wo.wo_id)}/assign`, {
        method: "POST",
        body: JSON.stringify(payload),
      });
      showBanner("success", `Work order ${shortUuid(wo.wo_id)} assigned to ${result.technician_id}.`);
      closeActionPanel();
      await loadWorkOrders();
    },
  });
}

function openStartPanel(wo) {
  openSideAction(wo, {
    title: "Start Work (LOTO)",
    subtitle: `${shortUuid(wo.wo_id)} | ${wo.asset_id} | Assigned: ${wo.technician_id || "-"}`,
    confirmLabel: "Confirm Start",
    renderFields: (container) => {
      const lotoCheck = addCheckboxField(container, {
        id: "start-loto-confirmed",
        name: "lock_out_confirmed",
        label: "Lock-Out / Tag-Out (LOTO) physically confirmed *",
        checked: false,
      });
      const lockInput = addTextField(container, {
        id: "start-lock-number",
        name: "lock_number",
        label: "Lock number (required for energized assets)",
        placeholder: "e.g. LOTO-101",
      });
      const ruleNote = addRuleNote(
        container,
        "R-04 / TDD §8: Electrical, mechanical, and hydraulic assets require LOTO confirmation + lock number before start.",
        "rule-box rule-box-warning"
      );

      const syncLotoHint = () => {
        const msg = validateLotoInput(lotoCheck.checked, lockInput.value);
        if (msg) {
          ruleNote.className = "rule-box rule-box-warning mb-3";
          ruleNote.textContent = msg;
        } else {
          ruleNote.className = "rule-box rule-box-success mb-3";
          ruleNote.textContent = `R-04 ready: LOTO verified with lock ${lockInput.value.trim()}.`;
        }
      };
      lotoCheck.addEventListener("change", syncLotoHint);
      lockInput.addEventListener("input", syncLotoHint);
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
      showBanner("success", `Work order ${shortUuid(wo.wo_id)} started (status: ${statusLabel(result.status)}).`);
      closeActionPanel();
      await loadWorkOrders();
    },
  });
}

function openPartsPanel(wo) {
  openSideAction(wo, {
    title: "Record Parts",
    subtitle: `${shortUuid(wo.wo_id)} | ${wo.asset_id} | Deducts from spare_stock`,
    confirmLabel: "Confirm Parts",
    renderFields: (container) => {
      addTextField(container, {
        id: "parts-part-no",
        name: "part_no",
        label: "Part number *",
        placeholder: "e.g. BRG-204 or FUSE-10A",
        required: true,
        listId: "spare-parts-suggestions",
      });
      const qtyInput = addNumberField(container, {
        id: "parts-qty",
        name: "qty",
        label: "Quantity *",
        min: "1",
        step: "1",
        value: "1",
        required: true,
      });
      const costInput = addNumberField(container, {
        id: "parts-unit-cost",
        name: "unit_cost",
        label: "Unit cost (optional - defaults to spare_stock price)",
        min: "0",
        step: "0.01",
        placeholder: "Leave blank to auto-fill from spare_stock",
        required: false,
      });
      const preview = addRuleNote(container, "Confirm spare_stock availability before issuing.");

      const syncCostPreview = () => {
        const qty = Number.parseInt(qtyInput.value || "0", 10);
        const rawCost = costInput.value.trim();
        if (rawCost && qty >= 1) {
          const total = (qty * Number.parseFloat(rawCost)).toFixed(2);
          preview.textContent = `Entered total cost preview: ${total} (verified against spare_stock).`;
        } else {
          preview.textContent = "Stock count & default unit cost are verified automatically by Flask.";
        }
      };
      qtyInput.addEventListener("input", syncCostPreview);
      costInput.addEventListener("input", syncCostPreview);
    },
    onSubmit: async (formData) => {
      const partNo = String(formData.get("part_no") || "").trim();
      const qty = Number.parseInt(String(formData.get("qty") || ""), 10);
      const rawCost = String(formData.get("unit_cost") || "").trim();

      const payload = { part_no: partNo, qty: qty };
      if (rawCost !== "") {
        payload.unit_cost = Number.parseFloat(rawCost);
      }

      const result = await apiRequest(`/api/v1/work-orders/${encodeURIComponent(wo.wo_id)}/parts`, {
        method: "POST",
        body: JSON.stringify(payload),
      });
      showBanner("success", `Issued ${qty} x ${partNo} on ${shortUuid(wo.wo_id)} (issue ID: ${result.part_issue_id}).`);
      closeActionPanel();
      await loadWorkOrders();
    },
  });
}

function openCompletePanel(wo) {
  openSideAction(wo, {
    title: "Complete Work",
    subtitle: `${shortUuid(wo.wo_id)} | ${wo.asset_id} | Record repair action taken`,
    confirmLabel: "Confirm Complete",
    renderFields: (container) => {
      addTextareaField(container, {
        id: "complete-action-taken",
        name: "action_taken",
        label: "Action taken *",
        placeholder: "e.g. Replaced damaged motor bearing and tested equipment under load.",
        required: true,
        rows: 3,
      });
      addRuleNote(container, "Completion records repair work done; closing the order happens next with downtime & cause code.");
    },
    onSubmit: async (formData) => {
      const actionTaken = String(formData.get("action_taken") || "").trim();
      if (!actionTaken) {
        throw new Error("Action taken cannot be empty.");
      }

      const result = await apiRequest(`/api/v1/work-orders/${encodeURIComponent(wo.wo_id)}/complete`, {
        method: "POST",
        body: JSON.stringify({ action_taken: actionTaken }),
      });
      showBanner("success", `Work order ${shortUuid(wo.wo_id)} marked ${statusLabel(result.status)}.`);
      closeActionPanel();
      await loadWorkOrders();
    },
  });
}

function openClosePanel(wo) {
  const needsRootCause = wo.priority === "P1" || wo.priority === "P2";
  openSideAction(wo, {
    title: "Close Work Order",
    subtitle: `${shortUuid(wo.wo_id)} | ${wo.asset_id} | Priority ${wo.priority}`,
    confirmLabel: "Confirm Close",
    renderFields: (container) => {
      addTextField(container, {
        id: "close-cause-code",
        name: "cause_code",
        label: "Cause code *",
        placeholder: "e.g. BEARING_WEAR, OVERHEAT, SHORT",
        required: true,
        listId: "cause-code-suggestions",
      });
      addNumberField(container, {
        id: "close-downtime",
        name: "downtime_min",
        label: "Downtime (minutes) *",
        min: "0",
        step: "1",
        value: "30",
        required: true,
      });
      addTextareaField(container, {
        id: "close-root-cause",
        name: "root_cause_text",
        label: needsRootCause ? "Root cause * (required for P1/P2)" : "Root cause (optional for P3/P4)",
        placeholder: "Describe root cause of the breakdown...",
        required: needsRootCause,
        rows: 3,
      });
      addRuleNote(
        container,
        needsRootCause
          ? "R-05 / R-06: Cause code must belong to the asset's valid cause list; root cause is required for P1 and P2."
          : "R-05 / R-06: Cause code must belong to the asset's valid cause list; downtime must be whole minutes >= 0."
      );
    },
    onSubmit: async (formData) => {
      const causeCode = String(formData.get("cause_code") || "").trim();
      const downtimeMin = Number.parseInt(String(formData.get("downtime_min") || ""), 10);
      const rootCauseText = String(formData.get("root_cause_text") || "").trim();

      const payload = {
        cause_code: causeCode,
        downtime_min: downtimeMin,
      };
      if (rootCauseText) {
        payload.root_cause_text = rootCauseText;
      }

      const result = await apiRequest(`/api/v1/work-orders/${encodeURIComponent(wo.wo_id)}/close`, {
        method: "POST",
        body: JSON.stringify(payload),
      });
      showBanner("success", `Work order ${shortUuid(wo.wo_id)} ${statusLabel(result.status)}.`);
      closeActionPanel();
      await loadWorkOrders();
    },
  });
}

function buildActionButtons(wo) {
  const wrapper = document.createElement("div");
  wrapper.className = "wo-action-group";

  if (wo.status === "new" || wo.status === "assigned") {
    wrapper.appendChild(
      createActionButton("Assign", "btn-outline-dark", `Assign technician for ${wo.wo_id}`, () => openAssignPanel(wo))
    );
  }
  if (wo.status === "assigned") {
    wrapper.appendChild(
      createActionButton("Start", "btn-outline-success", `Start repair with LOTO for ${wo.wo_id}`, () => openStartPanel(wo))
    );
  }
  if (wo.status === "in_progress" || wo.status === "waiting_parts") {
    wrapper.appendChild(
      createActionButton("Parts", "btn-outline-dark", `Issue spare parts for ${wo.wo_id}`, () => openPartsPanel(wo))
    );
    wrapper.appendChild(
      createActionButton("Complete", "btn-outline-primary", `Complete work order ${wo.wo_id}`, () => openCompletePanel(wo))
    );
  }
  if (wo.status === "completed") {
    wrapper.appendChild(
      createActionButton("Close", "btn-outline-danger", `Close work order ${wo.wo_id}`, () => openClosePanel(wo))
    );
  }

  if (wrapper.children.length === 0) {
    const done = document.createElement("span");
    done.className = "text-secondary small";
    done.textContent = "Closed";
    wrapper.appendChild(done);
  }
  return wrapper;
}

function filterOrdersLocally(orders, term) {
  const clean = term.trim().toLowerCase();
  if (!clean) return orders;

  const matched = [];
  for (const wo of orders) {
    const hay = `${wo.wo_id} ${wo.asset_id} ${wo.technician_id || ""}`.toLowerCase();
    if (hay.includes(clean)) {
      matched.push(wo);
    }
  }
  return matched;
}

function renderTable(orders) {
  if (!tbody) return;
  tbody.textContent = "";

  if (countBadge) {
    countBadge.textContent = `${orders.length} ${orders.length === 1 ? "item" : "items"}`;
  }
  if (searchSummary) {
    const q = searchInput ? searchInput.value.trim() : "";
    searchSummary.textContent = q
      ? `${orders.length} matching work orders • Search settles after 300 ms`
      : `Showing ${orders.length} work orders`;
  }

  if (orders.length === 0) {
    const emptyRow = document.createElement("tr");
    const emptyCell = document.createElement("td");
    emptyCell.colSpan = 9;
    emptyCell.className = "text-center text-secondary py-4";
    emptyCell.textContent = "No matching work orders.";
    emptyRow.appendChild(emptyCell);
    tbody.appendChild(emptyRow);
    return;
  }

  for (const wo of orders) {
    const row = document.createElement("tr");
    if (selectedWoId === wo.wo_id) {
      row.className = "wo-row-selected";
    }

    const idCell = document.createElement("th");
    idCell.scope = "row";
    idCell.className = "fw-semibold text-nowrap";
    idCell.title = wo.wo_id;
    idCell.textContent = shortUuid(wo.wo_id);

    const assetCell = document.createElement("td");
    assetCell.textContent = wo.asset_id;

    const priorityCell = document.createElement("td");
    priorityCell.appendChild(makeBadge(wo.priority, priorityBadgeClass(wo.priority)));

    const statusCell = document.createElement("td");
    statusCell.appendChild(makeBadge(statusLabel(wo.status), statusBadgeClass(wo.status)));

    const skillCell = document.createElement("td");
    skillCell.textContent = wo.skill_required || "-";

    const techCell = document.createElement("td");
    techCell.textContent = wo.technician_id || "-";

    const lotoCell = document.createElement("td");
    lotoCell.textContent = wo.lock_out_confirmed ? `Yes (${wo.lock_number || "verified"})` : "No";

    const dueCell = document.createElement("td");
    dueCell.className = "text-nowrap small";
    dueCell.textContent = formatUtcTimestamp(wo.due_by);

    const actionsCell = document.createElement("td");
    actionsCell.appendChild(buildActionButtons(wo));

    row.append(idCell, assetCell, priorityCell, statusCell, skillCell, techCell, lotoCell, dueCell, actionsCell);
    tbody.appendChild(row);
  }
}

function applySearchAndRender() {
  const term = searchInput ? searchInput.value : "";
  renderTable(filterOrdersLocally(allOrders, term));
}

function updateP1AlertStrip(orders) {
  if (!p1Strip || !p1StripText) return;
  let openP1 = 0;
  for (const wo of orders) {
    if (wo.priority === "P1" && wo.status !== "closed") {
      openP1 += 1;
    }
  }
  if (openP1 > 0) {
    p1StripText.textContent = `Safety Alert (BRD §7): ${openP1} open P1 emergency order(s) active (30-min SLA target).`;
    p1Strip.hidden = false;
  } else {
    p1Strip.hidden = true;
  }
}

function currentQueryParams() {
  const params = new URLSearchParams();
  if (filterStatus && filterStatus.value) params.set("status", filterStatus.value);
  if (filterPriority && filterPriority.value) params.set("priority", filterPriority.value);
  return params.toString();
}

export async function loadWorkOrders() {
  if (!tbody) return;
  const query = currentQueryParams();
  const path = query ? `/api/v1/work-orders?${query}` : "/api/v1/work-orders";

  try {
    allOrders = await apiRequest(path);
    updateP1AlertStrip(allOrders);
    applySearchAndRender();
  } catch (error) {
    if (p1Strip) p1Strip.hidden = true;
    tbody.textContent = "";
    const row = document.createElement("tr");
    const cell = document.createElement("td");
    cell.colSpan = 9;
    cell.className = "text-center text-danger py-4";
    cell.textContent = `Could not load work orders: ${error.message}`;
    row.appendChild(cell);
    tbody.appendChild(row);
    showBanner("danger", `Failed to load work orders: ${error.message}`);
  }
}

const statusChips = Array.from(document.querySelectorAll("[data-status-chip]"));

function syncStatusChips(selectedStatus) {
  for (const chip of statusChips) {
    const val = chip.getAttribute("data-status-chip") || "";
    chip.setAttribute("aria-pressed", val === selectedStatus ? "true" : "false");
  }
}

for (const chip of statusChips) {
  chip.addEventListener("click", () => {
    const chosen = chip.getAttribute("data-status-chip") || "";
    if (filterStatus) {
      filterStatus.value = chosen;
    }
    syncStatusChips(chosen);
    loadWorkOrders();
  });
}

if (filterStatus) {
  filterStatus.addEventListener("change", () => {
    syncStatusChips(filterStatus.value);
  });
}

if (p1FilterBtn) {
  p1FilterBtn.addEventListener("click", () => {
    if (filterPriority) filterPriority.value = "P1";
    if (filterStatus) filterStatus.value = "";
    syncStatusChips("");
    loadWorkOrders();
  });
}

if (searchInput) {
  searchInput.addEventListener("input", () => {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => {
      applySearchAndRender();
    }, 300);
  });
}

if (filterForm) {
  filterForm.addEventListener("submit", (event) => {
    event.preventDefault();
    loadWorkOrders();
  });
}

if (clearFilterBtn) {
  clearFilterBtn.addEventListener("click", () => {
    if (filterForm) filterForm.reset();
    if (searchInput) searchInput.value = "";
    syncStatusChips("");
    loadWorkOrders();
  });
}

if (refreshBtn) {
  refreshBtn.addEventListener("click", () => {
    loadWorkOrders();
  });
}

if (panelCancelBtn) {
  panelCancelBtn.addEventListener("click", closeActionPanel);
}

if (panelForm) {
  panelForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!activeHandler) return;
    panelError.hidden = true;
    panelConfirmBtn.disabled = true;

    try {
      await activeHandler(new FormData(panelForm));
    } catch (error) {
      panelError.textContent = error.message;
      panelError.hidden = false;
    } finally {
      panelConfirmBtn.disabled = false;
    }
  });
}

renderStepper("");
loadWorkOrders();
