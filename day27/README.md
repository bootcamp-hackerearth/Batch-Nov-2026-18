# Day 27 — CSS3 Core: The Cascade, Selectors & Box Model

Linked one shared `styles.css` stylesheet across all project pages (`index.html`, `trainees.html`, `trainee-create.html`, `trainee-edit.html`, `trainee-detail.html`, `batches.html`, `assignment1_cascade.html`).

- **Cascade & Specificity (`assignment1_cascade.html`):** Proved `#id (1,0,0)` overrides `.class (0,1,0)` regardless of source order, and equal-specificity classes resolve by later declaration order.
- **Selectors:** Type (`nav`), reusable `.card` class, single landmark `#main-content`, descendant (`nav a`) vs child (`nav > ul`), `:hover`, `:focus-visible`, and CSS-only `::before` asterisk on `[required]` inputs.
- **Box Model & Reset:** Universal `box-sizing: border-box` first in `styles.css`; demonstrated `344px` vs `300px` rendered widths, margin collapsing (`20px` gap), and `overflow-x: auto` around the gradebook table.
