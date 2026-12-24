---
name: ig-slide-render
description: "Produce real Instagram image files (carousel 1080x1350, reel cover 1080x1920 with grid preview, story 1080x1920) from a brief.json (Pillow layout or our HTML template) with tools/render.py, with layout checks. Use for IG-23, IG-24, IG-25."
---
# Slide rendering

## Steps
1. Read the brand kit (`accounts/<a>/brand/brand.json`: colours, fonts, handle). Fonts must be files in `accounts/<a>/brand/`.
2. Write one brief per design: `accounts/<a>/instagram/designs/<date>_<slug>/brief.json` with `"kind"` (carousel 1080x1350, cover or story 1080x1920) and plain text only: `slides` (`headline`, `body`, `sticker`, optional `image` = a frame under `media/`), or for a cover `title` + `frame`. Add `"template": "basic"` to use our HTML template (`templates/design/basic.html`, Playwright) instead of the Pillow layout.
3. Design rules: one idea per slide; headline ≥ 64 px, body ≥ 36 px (nothing under 28 px); max ~25 words per slide; slide 1 = the promise, last slide = save/send ask; keep text out of the bottom 340 px and top 250 px on stories, and inside the centre 3:4 area on reel covers.
4. Render: the hourly `render` job runs `python3 03_Instagram/tools/render.py --account <a>` and writes the PNGs and `render_report.md`.
5. Fix every issue in the render report (overflow, unsafe zone, tiny font, wrong size, contrast) by editing the brief; the next hourly run renders it again.
6. Look at every PNG with the Read tool before handing over. For covers also check `grid_preview.png`.
7. Hand over: PNG paths + alt text suggestion per image (to IG-27).

Security: agent-written HTML is never rendered; text with HTML tags or a file path is refused; template fields are escaped, JavaScript is off, and every file or network request is blocked (images and fonts are embedded by Python after a path check). A brief can never pull `.env` or any other local file into an image.

## Optional
For art-style visuals use the vendored `canvas-design` skill, save its PNG in the design folder and name it as the slide's `image` (the template embeds it).

Part of the Instagram team kit (own skill, MIT). Owner of changes: IG-00.
