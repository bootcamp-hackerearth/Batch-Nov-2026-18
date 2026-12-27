# Day 25 — HTML5 Links, Images, Media & Tables

Hands-on deliverables for Day 25 (`1795439178025-Day25_HTML5_Day_2.pdf`):

- [assignment1_links.html](assignment1_links.html) (+ [about.html](about.html), [trainees.html](trainees.html)): Semantic multi-page navigation with relative URLs, fragment link (`#stats`), `mailto:` link, and external `target="_blank" rel="noopener noreferrer"` link with security and URL reflections.
- [assignment2_images.html](assignment2_images.html): Accessible meaningful images (`alt`, `width`, `height`, `loading="lazy"`), `<figure>` + `<figcaption>`, deliberate empty `alt=""` decorative image, and Stretch `srcset`/`sizes` breakpoint demo.
- [assignment3_media.html](assignment3_media.html): Accessible `<video controls poster>` and `<audio controls>` players with multiple `<source>` formats (`.mp4`/`.webm` and `.mp3`/`.ogg`), `<track kind="captions">` WebVTT captions (`captions-en.vtt`), and fallback text.
- [assignment4_table.html](assignment4_table.html): Accessible data table wrapped in a keyboard-focusable region (`role="region"`, `tabindex="0"`) with `<caption>`, `<thead>`, `<th scope="col">`, `<tbody>` using `<th scope="row">`, `<tfoot>` summary row, and layout-table reflections.

## Preview Locally

Open any HTML file directly in Chrome/Edge or serve `day25/` locally:

```powershell
python -m http.server 8000 --directory day25
```

Then visit `http://127.0.0.1:8000/assignment1_links.html`.
