/* Shared REST API helper for MFG-CP-06 Sprint 3 */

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
