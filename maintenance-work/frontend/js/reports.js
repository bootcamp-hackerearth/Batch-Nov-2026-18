/* MTTR and Repeat Failures report views powered by GET /api/v1/reports/* (S3-T27, S3-T30) */

import { apiRequest, shortUuid } from "./api.js";

const mttrForm = document.getElementById("mttr-filter-form");
const assetClassSelect = document.getElementById("report-asset-class");
const fromInput = document.getElementById("report-from");
const toInput = document.getElementById("report-to");
const mttrValueEl = document.getElementById("mttr-kpi-value");
const mttrCountEl = document.getElementById("mttr-kpi-count");
const mttrTbody = document.getElementById("mttr-tbody");
const mttrAlert = document.getElementById("mttr-alert");

const repeatsForm = document.getElementById("repeats-filter-form");
const daysInput = document.getElementById("report-days");
const repeatsTbody = document.getElementById("repeats-tbody");
const repeatsAlert = document.getElementById("repeats-alert");

function describePeriod(fromVal, toVal) {
  if (fromVal && toVal) return `${fromVal} to ${toVal}`;
  if (fromVal) return `From ${fromVal}`;
  if (toVal) return `Up to ${toVal}`;
  return "All dates";
}

async function loadMttr() {
  const assetClass = assetClassSelect ? assetClassSelect.value : "";
  const fromVal = fromInput ? fromInput.value : "";
  const toVal = toInput ? toInput.value : "";

  const params = new URLSearchParams();
  if (assetClass) params.set("asset_class", assetClass);
  if (fromVal) params.set("from", fromVal);
  if (toVal) params.set("to", toVal);

  const query = params.toString();
  const path = query ? `/api/v1/reports/mttr?${query}` : "/api/v1/reports/mttr";

  try {
    if (mttrAlert) mttrAlert.hidden = true;
    const data = await apiRequest(path);
    const hasOrders = data.count > 0 && data.mttr_min !== null;

    if (mttrValueEl) {
      mttrValueEl.textContent = hasOrders ? `${Number(data.mttr_min).toFixed(2)} min` : "No closed orders";
    }
    if (mttrCountEl) {
      mttrCountEl.textContent = String(data.count || 0);
    }

    if (mttrTbody) {
      mttrTbody.textContent = "";
      const row = document.createElement("tr");

      const classCell = document.createElement("td");
      classCell.textContent = assetClass || "All";

      const periodCell = document.createElement("td");
      periodCell.textContent = describePeriod(fromVal, toVal);

      const mttrCell = document.createElement("td");
      mttrCell.textContent = hasOrders ? Number(data.mttr_min).toFixed(2) : "-";

      const countCell = document.createElement("td");
      countCell.textContent = String(data.count || 0);

      row.append(classCell, periodCell, mttrCell, countCell);
      mttrTbody.appendChild(row);
    }
  } catch (error) {
    if (mttrAlert) {
      mttrAlert.className = "alert alert-danger mt-3 mb-0";
      mttrAlert.textContent = `Could not load MTTR report: ${error.message}`;
      mttrAlert.hidden = false;
    }
  }
}

async function loadRepeats() {
  const days = daysInput && daysInput.value ? daysInput.value : "30";
  const path = `/api/v1/reports/repeats?days=${encodeURIComponent(days)}`;

  try {
    if (repeatsAlert) repeatsAlert.hidden = true;
    const rows = await apiRequest(path);

    if (!repeatsTbody) return;
    repeatsTbody.textContent = "";

    if (!Array.isArray(rows) || rows.length === 0) {
      const emptyRow = document.createElement("tr");
      const emptyCell = document.createElement("td");
      emptyCell.colSpan = 4;
      emptyCell.className = "text-center text-secondary py-4";
      emptyCell.textContent = "No repeat failures found for the selected window.";
      emptyRow.appendChild(emptyCell);
      repeatsTbody.appendChild(emptyRow);
      return;
    }

    for (const item of rows) {
      const row = document.createElement("tr");

      const assetCell = document.createElement("th");
      assetCell.scope = "row";
      assetCell.textContent = item.asset_id;

      const causeCell = document.createElement("td");
      causeCell.textContent = item.cause_code;

      const idsCell = document.createElement("td");
      const shortIds = [];
      for (const id of item.wo_ids || []) {
        shortIds.push(shortUuid(id));
      }
      idsCell.textContent = shortIds.join(", ");
      idsCell.title = (item.wo_ids || []).join(", ");

      const countCell = document.createElement("td");
      countCell.textContent = String((item.wo_ids || []).length);

      row.append(assetCell, causeCell, idsCell, countCell);
      repeatsTbody.appendChild(row);
    }
  } catch (error) {
    if (repeatsAlert) {
      repeatsAlert.className = "alert alert-danger mt-3 mb-0";
      repeatsAlert.textContent = `Could not load repeat failures: ${error.message}`;
      repeatsAlert.hidden = false;
    }
  }
}

if (mttrForm) {
  mttrForm.addEventListener("submit", (event) => {
    event.preventDefault();
    loadMttr();
  });
}

if (repeatsForm) {
  repeatsForm.addEventListener("submit", (event) => {
    event.preventDefault();
    loadRepeats();
  });
}

loadMttr();
loadRepeats();
