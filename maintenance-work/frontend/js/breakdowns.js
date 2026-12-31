/* Breakdown form validation, R-01/R-02 live preview, and POST /api/v1/breakdowns submission */

import { apiRequest } from "./api.js";
import { describePriorityRule, describeResponseTarget, linkFieldError, syncFieldState } from "./validation.js";

const form = document.getElementById("breakdown-form");
const submitBtn = document.getElementById("submit-breakdown-btn");
const statusBox = document.getElementById("breakdown-status");
const symptomInput = document.getElementById("symptom");
const symptomCount = document.getElementById("symptom-count");
const safetySelect = document.getElementById("safety_impact");
const productionSelect = document.getElementById("production_impact");
const r01Preview = document.getElementById("r01-preview");
const r02Preview = document.getElementById("r02-preview");

function updateRulePreview() {
  if (!safetySelect || !productionSelect) return;
  const safety = safetySelect.value || "none";
  const prod = productionSelect.value || "none";

  if (r01Preview) {
    r01Preview.textContent = describePriorityRule(safety, prod);
  }
  if (r02Preview) {
    r02Preview.textContent = describeResponseTarget(
      safety === "major" || prod === "line_down"
        ? "P1"
        : safety === "minor" || prod === "partial"
          ? "P2"
          : "P3"
    );
  }
}

function showStatusMessage(type, nodes) {
  statusBox.className = `alert alert-${type} mt-3 mb-0`;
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

if (safetySelect) {
  safetySelect.addEventListener("change", updateRulePreview);
}
if (productionSelect) {
  productionSelect.addEventListener("change", updateRulePreview);
}
updateRulePreview();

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
      linkFieldError(control, false);
    }
    setTimeout(updateRulePreview, 0);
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

      const workOrdersLink = makeElement("a", "Open Work Orders", "alert-link ms-2");
      workOrdersLink.href = "work-orders.html";

      form.reset();
      showStatusMessage("success", [
        makeElement("strong", "Breakdown Request Logged: "),
        makeText("Request "),
        makeElement("code", result.request_id),
        makeText(" | Work Order "),
        makeElement("code", result.wo_id),
        makeText(" | "),
        makeElement("strong", result.priority),
        makeText(" | Due: "),
        makeElement("code", result.due_by),
        workOrdersLink,
      ]);
    } catch (error) {
      showStatusMessage("danger", [
        makeElement("strong", "Submission Failed: "),
        makeText(error.message),
      ]);
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = "Submit Request";
    }
  });
}
