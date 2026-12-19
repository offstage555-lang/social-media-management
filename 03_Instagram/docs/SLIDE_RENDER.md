---
name: ig-slide-render
description: "Produce real Instagram image files (carousel 1080x1350, reel cover 1080x1920 with grid preview, story 1080x1920) from one HTML file with render_slides.py, with layout checks. Use for IG-23, IG-24, IG-25."
---
# Slide rendering

## Steps
1. Read the brand kit in PROFILE.md (colours, fonts, logo). Copy fonts and images next to the HTML; remote URLs are blocked by the renderer.
2. Write one HTML file. Each slide is `<section class="slide">` with the exact size (1080x1350 carousel, 1080x1920 cover/story) and `overflow:hidden`.
3. Design rules: one idea per slide; headline ≥ 64 px, body ≥ 36 px (nothing under 28 px); max ~25 words per slide; slide 1 = the promise, last slide = save/send ask; keep text out of the bottom 340 px and top 250 px on stories, and inside the centre 3:4 area on reel covers.
4. Render: `python3 03_Instagram/tools/render_slides.py <file.html> --out <designs folder> --kind carousel|cover|story --name <date_slug>`
5. Fix every issue in the render report (overflow, unsafe zone, tiny font, wrong size) and render again until it reports 0 issues.
6. Look at every PNG with the Read tool before handing over. For covers also check `_grid-preview.png`.
7. Hand over: PNG paths + alt text suggestion per image (to IG-27).

## Optional
For art-style visuals use the vendored `canvas-design` skill, then place its PNG inside the HTML slide.

Part of the Instagram team kit (own skill, MIT). Owner of changes: IG-00.
