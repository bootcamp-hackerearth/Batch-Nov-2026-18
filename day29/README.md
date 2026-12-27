# Day 29 — CSS Layouts: Flexbox

Applied token-driven Flexbox patterns (`styles.css`, `index.html`, `empty-state.html`) using `gap` instead of margin hacks:

- **Navbar & Centering:** `.site-nav` (`justify-content: space-between; align-items: safe center`), `.center-badge`, and full-height centered `.empty-state` (`100dvh`).
- **Wrapping Card Row:** `.card-row` with `flex-wrap: wrap`, `gap: var(--space-md)`, `align-content: flex-start`, and `.card { flex: 1 1 220px; }`.
- **Sidebar + Main:** Fixed `250px` `.sidebar` (`flex: 0 0 250px`) paired with `.main-panel` (`flex: 1 1 300px; min-inline-size: 0`), plus accessibility tradeoff comment on `order`.
- **Full Page + Even Footer:** Combined navbar, hero, sidebar+main, wrapping card row, and 3-column `space-evenly` footer.
