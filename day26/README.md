# Day 26 — HTML5 Forms, Accessibility & Days 1-3 Lab

Complete connected HTML5 Trainee Portal pages (`index.html`, `trainees.html`, `trainee-detail.html`, `trainee-create.html`, `trainee-edit.html`, `batches.html`).

## Accessibility & Keyboard Audit (Assignment 3)
- **Skip Navigation:** `<a href="#main-content" class="skip-link">` is the first focusable element in `<body>` across all 6 pages, jumping past the `<nav>` to `<main id="main-content" tabindex="-1">`.
- **Keyboard Focus Order:** Verified sequential Tab traversal across every link, icon button (`aria-label="Keyboard navigation help"`), form input, radio group, checkbox, and button with visible `:focus-visible` indicator (`2px solid #0F6E56`).
- **WCAG AA Contrast:** Primary text `#1B3A6B` on `#FFFFFF` gives `11.15:1` contrast (exceeding `4.5:1` normal text threshold).

## Reflection Summary
Using native semantic landmarks (`header`, `nav`, `main`, `footer`) and explicit `<label for="...">` pairs from Days 1-3 made keyboard navigation and screen-reader announcements predictable before adding any external stylesheet.
