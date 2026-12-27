# Day 28 — CSS3 Units, Custom Properties, Typography & Colour

Token-driven stylesheet (`styles.css`) applied across `index.html`, `units-demo.html`, and `trainees.html`.

- **Units (`units-demo.html`):** Demonstrated 3-level nested `1.5em` compounding (`24px -> 36px -> 54px`), fixed predictably with `rem` (`24px`), plus `min()`, fluid `clamp()`, and two-column `calc()` layout.
- **Design Tokens (`:root`):** Centralized colour, spacing (`--space-xs`..`--space-xl`), and font tokens, plus `var(--color-accent, #6b7280)` fallback test.
- **Typography (`trainees.html`):** Built `rem` heading scale, unitless `line-height: 1.5`, and 3-property ellipsis truncation (`.truncate-text`).
- **Colour & Backgrounds (`index.html`):** Combined hex, `rgba()`, `hsl()`, `linear-gradient()`, `radial-gradient()`, and `currentColor`.
