# Day 30 — CSS Grid, Positioning, Responsive Design & Days 4-7 Lab

Mobile-first responsive CSS Grid layout shared across all connected project pages (`index.html`, `trainees.html`, `trainee-detail.html`, `trainee-create.html`, `trainee-edit.html`).

- **Grid Page Shell (`styles.css`):** Named `grid-template-areas` (`header`, `content`, `sidebar`, `footer`) stacking single-column at `375px` and expanding cleanly at `768px`, `1024px`, and `1280px`, plus an `auto-fit` card grid with featured `span 2` card above `768px`.
- **Positioning:** Sticky `.site-header`, positioned `.corner-badge`, fixed `.fab-help` action button, and centered `.modal-overlay` / `.modal-box` with documented `z-index` layering.
- **Responsive & Theme Support:** `@media (prefers-color-scheme: dark)` token override, targeted link/button transitions, `:focus-visible` outlines, and `@keyframes cardFadeIn`.
