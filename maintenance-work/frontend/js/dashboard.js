/* Maintenance Dashboard KPIs, live P1 urgent alert check, and status progress bars (S3-T33) */

import { apiRequest } from "./api.js";

const totalWoEl = document.getElementById("kpi-total-wos");
const openWoEl = document.getElementById("kpi-open-wos");
const openP1El = document.getElementById("kpi-open-p1");
const p1Strip = document.getElementById("p1-alert-strip");
const p1StripText = document.getElementById("p1-alert-text");
const statusContainer = document.getElementById("status-bars-container");
const statusAlert = document.getElementById("dashboard-alert");

const STATUS_ROWS = [
  { key: "new", label: "New" },
  { key: "assigned", label: "Assigned" },
  { key: "in_progress", label: "In progress" },
  { key: "waiting_parts", label: "Waiting parts" },
  { key: "completed", label: "Completed" },
  { key: "closed", label: "Closed" },
];

function renderStatusBars(counts, total) {
  if (!statusContainer) return;
  statusContainer.textContent = "";

  const divisor = total > 0 ? total : 1;
  for (const item of STATUS_ROWS) {
    const count = counts[item.key] || 0;
    const percent = Math.round((count / divisor) * 100);

    const row = document.createElement("div");
    row.className = "status-bar-row";

    const label = document.createElement("span");
    label.className = "small fw-semibold";
    label.textContent = item.label;

    const track = document.createElement("div");
    track.className = "status-bar-track";
    track.setAttribute("role", "progressbar");
    track.setAttribute("aria-label", `${item.label} work orders`);
    track.setAttribute("aria-valuemin", "0");
    track.setAttribute("aria-valuemax", String(total));
    track.setAttribute("aria-valuenow", String(count));

    const fill = document.createElement("div");
    fill.className = "status-bar-fill";
    fill.style.width = `${percent}%`;
    track.appendChild(fill);

    const num = document.createElement("span");
    num.className = "small fw-bold text-end";
    num.textContent = String(count);

    row.append(label, track, num);
    statusContainer.appendChild(row);
  }
}

async function loadDashboard() {
  const counts = {
    new: 0,
    assigned: 0,
    in_progress: 0,
    waiting_parts: 0,
    completed: 0,
    closed: 0,
  };

  try {
    const orders = await apiRequest("/api/v1/work-orders");
    let openCount = 0;
    let p1OpenCount = 0;

    for (const wo of orders) {
      if (Object.prototype.hasOwnProperty.call(counts, wo.status)) {
        counts[wo.status] += 1;
      }
      if (wo.status !== "closed") {
        openCount += 1;
        if (wo.priority === "P1") {
          p1OpenCount += 1;
        }
      }
    }

    if (totalWoEl) totalWoEl.textContent = String(orders.length);
    if (openWoEl) openWoEl.textContent = String(openCount);
    if (openP1El) openP1El.textContent = String(p1OpenCount);
    renderStatusBars(counts, orders.length);

    if (p1Strip && p1StripText) {
      if (p1OpenCount > 0) {
        p1StripText.textContent = `Safety Alert (BRD §7): ${p1OpenCount} open P1 emergency work order(s) require 30-minute SLA response.`;
        p1Strip.hidden = false;
      } else {
        p1Strip.hidden = true;
      }
    }

    if (statusAlert) {
      statusAlert.hidden = true;
    }
  } catch (error) {
    renderStatusBars(counts, 0);
    if (totalWoEl) totalWoEl.textContent = "--";
    if (openWoEl) openWoEl.textContent = "--";
    if (openP1El) openP1El.textContent = "--";
    if (p1Strip) p1Strip.hidden = true;
    if (statusAlert) {
      statusAlert.className = "alert alert-warning mt-3 mb-0";
      statusAlert.textContent = `Live API offline (${error.message}). Start Flask on port 5000 to view live work order counts.`;
      statusAlert.hidden = false;
    }
  }
}

loadDashboard();
