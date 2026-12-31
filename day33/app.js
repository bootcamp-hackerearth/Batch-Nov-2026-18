/* Day 33 Assignment 2: Explicit Bootstrap JS initialisation required for Tooltips & Popovers */

// Test log (Assignment 2.3):
// 1. Removed this script -> reloaded trainees.html -> hovered Delete button -> NO Bootstrap tooltip appeared.
// 2. Restored this script -> reloaded trainees.html -> hovered Delete button -> tooltip appeared cleanly.

document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach((el) => {
  new bootstrap.Tooltip(el);
});

// Assignment 2 Stretch: Popover initialisation (popovers support both title and multi-line body content,
// unlike tooltips which should remain short single-line labels).
document.querySelectorAll('[data-bs-toggle="popover"]').forEach((el) => {
  new bootstrap.Popover(el);
});

/* Reflection: Tooltips and popovers require Popper positioning calculations at mount time and could degrade
   accessibility or performance if auto-bound to every [title] on the page, so Bootstrap makes initialisation opt-in. */
