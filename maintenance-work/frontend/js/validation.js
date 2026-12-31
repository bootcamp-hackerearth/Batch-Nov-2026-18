/* Business rule validation helpers (R-01, R-02, R-03, R-04) & post-interaction ARIA state */

export function computeExpectedPriority(safetyImpact, productionImpact, assetCriticality = "B") {
  if (safetyImpact === "major" || productionImpact === "line_down") {
    return "P1";
  }
  if (safetyImpact === "minor" || productionImpact === "partial") {
    return "P2";
  }
  if (assetCriticality === "A") {
    return "P2";
  }
  return "P3";
}

export function describeResponseTarget(priority) {
  if (priority === "P1") {
    return "R-02: Response target 30 minutes from creation time.";
  }
  if (priority === "P2") {
    return "R-02: Response target 2 hours from creation time.";
  }
  if (priority === "P3") {
    return "R-02: Response target 8 hours (if asset criticality is A, backend upgrades priority to P2).";
  }
  return "R-02: Response target 3 working days.";
}

export function describePriorityRule(safetyImpact, productionImpact) {
  const priority = computeExpectedPriority(safetyImpact, productionImpact, "B");
  if (priority === "P1") {
    return "R-01: Priority P1 (major safety impact or line down).";
  }
  if (priority === "P2") {
    return "R-01: Priority P2 (minor safety or partial production impact).";
  }
  return "R-01: Baseline Priority P3 (backend upgrades to P2 automatically if Asset Criticality is A).";
}

export function validateDispatchInput(shift, techId) {
  const validShifts = ["A", "B", "C"];
  if (!validShifts.includes(shift)) {
    return "R-03: Current shift must be A, B, or C.";
  }
  if (techId && !/^[A-Za-z0-9_-]{3,32}$/.test(techId)) {
    return "R-03: Technician ID format should look like TECH-01.";
  }
  return "";
}

export function validateLotoInput(lockConfirmed, lockNumber) {
  if (!lockConfirmed) {
    return "R-04: Confirm Lock-Out / Tag-Out for energized assets before starting repair.";
  }
  if (!lockNumber || !lockNumber.trim()) {
    return "R-04: Enter a LOTO lock number (e.g. LOTO-101) for energized assets.";
  }
  return "";
}

export function linkFieldError(control, showError) {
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

export function syncFieldState(control, showInvalid) {
  if (!control.matches("input, select, textarea")) return;
  const invalid = showInvalid ? !control.validity.valid : control.matches(":user-invalid");
  control.setAttribute("aria-invalid", invalid ? "true" : "false");
  control.classList.toggle("user-invalid-fallback", invalid);
  linkFieldError(control, invalid);
}
