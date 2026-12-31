/* Shared REST API helper and UI formatting utilities for MFG-CP-06 Sprint 3 */

export function getApiBase() {
  if (window.location.protocol === "file:") {
    return "http://127.0.0.1:5000";
  }
  if (window.location.port && window.location.port !== "5000") {
    return "http://127.0.0.1:5000";
  }
  return "";
}

export async function apiRequest(path, options = {}) {
  const url = `${getApiBase()}${path}`;
  const customHeaders = options.headers || {};
  const headers = { "Content-Type": "application/json" };
  for (const key of Object.keys(customHeaders)) {
    headers[key] = customHeaders[key];
  }

  const fetchOptions = {};
  for (const key of Object.keys(options)) {
    fetchOptions[key] = options[key];
  }
  fetchOptions.headers = headers;

  const response = await fetch(url, fetchOptions);
  const contentType = response.headers.get("content-type") || "";
  let data = {};

  if (contentType.includes("application/json")) {
    data = await response.json();
  } else {
    const text = await response.text();
    if (text) {
      data = { error: text };
    }
  }

  if (!response.ok) {
    const message = (data && data.error) || `Request failed with status ${response.status}`;
    const err = new Error(message);
    err.status = response.status;
    err.payload = data;
    throw err;
  }

  return data;
}

export function shortUuid(value) {
  if (!value || typeof value !== "string") return "-";
  if (value.length <= 12) return value;
  return `${value.slice(0, 4)}...${value.slice(-4)}`;
}

export function formatUtcTimestamp(isoValue) {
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

export function statusLabel(status) {
  const labels = {
    new: "New",
    assigned: "Assigned",
    in_progress: "In progress",
    waiting_parts: "Waiting parts",
    completed: "Completed",
    closed: "Closed",
  };
  return labels[status] || status || "-";
}
