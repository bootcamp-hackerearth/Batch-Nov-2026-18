/* Form validation and fetch submission for POST /api/v1/breakdowns */

import { apiRequest } from "./api.js";

const form = document.getElementById("breakdown-form");
const submitBtn = document.getElementById("submit-breakdown-btn");
const statusBox = document.getElementById("breakdown-status");
const symptomInput = document.getElementById("symptom");
const symptomCount = document.getElementById("symptom-count");

function linkError(control, showError) {
  const errorId = control.dataset.error;
  if (!errorId) return;

  const raw = control.getAttribute("aria-describedby") || "";
  const ids = [];
  for (const item of raw.split(/\s+/)) {
    if (item && item !== errorId) {
      ids.push(item);
    }
  }
  if (showError) {
    ids.push(errorId);
  }
  if (ids.length > 0) {
    control.setAttribute("aria-describedby", ids.join(" "));
  } else {
    control.removeAttribute("aria-describedby");
  }
}

function syncFieldState(control, showInvalid) {
  if (!control.matches("input, select, textarea")) return;
  const invalid = showInvalid ? !control.validity.valid : control.matches(":user-invalid");
  control.setAttribute("aria-invalid", invalid ? "true" : "false");
  control.classList.toggle("user-invalid-fallback", invalid);
  linkError(control, invalid);
}

function showStatusMessage(type, nodes) {
  statusBox.className = `alert alert-${type} mt-3`;
  statusBox.setAttribute("role", type === "danger" ? "alert" : "status");
  statusBox.textContent = "";
  for (const node of nodes) {
    statusBox.appendChild(node);
  }
  statusBox.hidden = false;
}

function makeText(text) {
  return document.createTextNode(text);
}

function makeElement(tag, text, className) {
  const el = document.createElement(tag);
  if (className) el.className = className;
  el.textContent = text;
  return el;
}

if (symptomInput && symptomCount) {
  symptomInput.addEventListener("input", () => {
    symptomCount.textContent = `${symptomInput.value.length} / 500 characters`;
  });
}

if (form) {
  const allControls = Array.from(form.querySelectorAll("input, select, textarea"));
  for (const el of allControls) {
    el.setAttribute("aria-invalid", "false");
  }

  form.addEventListener(
    "blur",
    (event) => {
      if (event.target.matches("input, select, textarea")) {
        syncFieldState(event.target, true);
      }
    },
    true
  );

  form.addEventListener("input", (event) => {
    if (event.target.hasAttribute("aria-invalid")) {
      syncFieldState(event.target, false);
    }
  });

  form.addEventListener("reset", () => {
    if (symptomCount) {
      symptomCount.textContent = "0 / 500 characters";
    }
    statusBox.hidden = true;
    for (const control of allControls) {
      control.setAttribute("aria-invalid", "false");
      control.classList.remove("user-invalid-fallback");
      linkError(control, false);
    }
  });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    statusBox.hidden = true;

    let firstInvalid = null;
    for (const control of allControls) {
      if (!control.checkValidity()) {
        syncFieldState(control, true);
        if (!firstInvalid) {
          firstInvalid = control;
        }
      } else {
        syncFieldState(control, false);
      }
    }

    if (firstInvalid) {
      firstInvalid.focus();
      showStatusMessage("danger", [
        makeText("Please fix the highlighted validation errors before submitting."),
      ]);
      return;
    }

    const formData = new FormData(form);
    const payload = {
      asset_id: String(formData.get("asset_id") || "").trim(),
      reported_by: String(formData.get("reported_by") || "").trim(),
      symptom: String(formData.get("symptom") || "").trim(),
      safety_impact: String(formData.get("safety_impact") || "none"),
      production_impact: String(formData.get("production_impact") || "none"),
      skill_required: String(formData.get("skill_required") || "mechanical"),
    };

    submitBtn.disabled = true;
    submitBtn.textContent = "Submitting...";

    try {
      const result = await apiRequest("/api/v1/breakdowns", {
        method: "POST",
        body: JSON.stringify(payload),
      });

      const workOrdersLink = makeElement("a", "Go to Work Orders", "alert-link ms-1");
      workOrdersLink.href = "work-orders.html";

      form.reset();
      showStatusMessage("success", [
        makeElement("strong", "Breakdown Logged! "),
        makeText("Request "),
        makeElement("code", result.request_id),
        makeText(" created work order "),
        makeElement("strong", result.wo_id),
        makeText(" with priority "),
        makeElement("strong", result.priority),
        makeText(" (SLA due: "),
        makeElement("code", result.due_by),
        makeText(")."),
        workOrdersLink,
      ]);
    } catch (error) {
      showStatusMessage("danger", [
        makeElement("strong", "Submission Failed: "),
        makeText(error.message),
      ]);
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = "Submit Breakdown Request";
    }
  });
}
