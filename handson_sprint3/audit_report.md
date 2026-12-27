# Sprint 3 Accessibility & HTML Review Audit (`S3-T08`)

Before-and-after accessibility review across `student_portal/index.html`, `register.html`, and `results.html`:

| Check Area | Before Fix | After Fix |
| :--- | :--- | :--- |
| **Skip Navigation (WCAG 2.4.1)** | Keyboard users tabbed through every `<nav>` link on each page reload. | Added `<a href="#main-content" class="skip-link">` as first DOM link targeting `<main id="main-content" tabindex="-1">`. |
| **Colour Contrast (WCAG 1.4.3 AA)** | Light grey secondary/placeholder hint (`#9ca3af` on `#ffffff` = `2.68:1`) failed 4.5:1. | Updated body/text tokens to `#1b3a6b` (`11.15:1`) and secondary text to `#4b5563` (`7.56:1`). |
| **Icon Controls & Landmarks (WCAG 4.1.2)** | Icon-only help button lacked an accessible name; results table lacked focusable scroll container. | Added `aria-label="Show keyboard shortcuts help"`, `aria-current="page"`, and `<div tabindex="0" role="region" aria-labelledby="results-caption">`. |
| **Form Semantics & Errors (WCAG 3.3.2)** | Verified all inputs pair explicit `<label for="...">` with `id` and `aria-describedby` helper hints. | Every control announces label, constraint, and description cleanly during keyboard Tab navigation. |
