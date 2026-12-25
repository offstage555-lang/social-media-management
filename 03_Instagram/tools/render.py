#!/usr/bin/env python3
"""Render the writer's design briefs into real Instagram images, with layout checks (ig-23, ig-24, ig-25). No AI tokens.

    python3 03_Instagram/tools/render.py --account A            every brief.json without a newer render_report.md
    python3 03_Instagram/tools/render.py --account A --brief designs/2026-12-24_kyc/brief.json

The writer (designs job) writes one brief per design, accounts/A/instagram/designs/<date>_<slug>/brief.json:
  {"kind": "carousel", "slides": [{"headline": "3 KYC checks", "body": "every bank runs"}, ...]}            1080x1350
  {"kind": "story",    "slides": [{"headline": "New reel", "body": "tap to watch", "sticker": "poll: yes/no"}]} 1080x1920
  {"kind": "cover",    "title": "Banks still said no", "frame": "media/edited_x/cover_candidates/c1_001.0s.jpg"}  1080x1920
  optional "template": "basic" -> rendered with Playwright + Chromium from OUR template 03_Instagram/templates/design/basic.html;
  each slide may add "image": "media/<id>/cover_candidates/c1_....jpg" (only files under the account's media/ or this design
  folder). Security: agent-written HTML ("html") is refused; text fields are HTML-escaped; JavaScript is off; every network
  and file request is blocked (images and brand fonts are embedded by Python as data: URIs after a path check), so a brief
  can never pull .env or any other local file into a PNG.
Brand kit: accounts/A/brand/brand.json {"colors": {"bg": "#111111", "text": "#FFFFFF", "accent": "#FFCC00"},
  "fonts": {"headline": "<path .ttf>", "body": "<path .ttf>"}, "handle": "@name"}; missing = neutral defaults, noted.
Writes slide_NN.png / frame_NN.png / cover_a.png + cover_b.png + grid_preview.png (3x3 with our last posts) and
render_report.md ("Issues: N" plus each problem: size, too many words, font under the minimum, text in an unsafe zone,
contrast under 4.5:1). Text on the images is the brief's text exactly. Missing Pillow: NEED PILLOW.
"""
import argparse, base64, html, json, os, re, sys
from pathlib import Path
from string import Template

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from smm import toolbox  # noqa: E402

SIZES = {"carousel": (1080, 1350), "story": (1080, 1920), "cover": (1080, 1920)}
SAFE = {"carousel": (80, 80, 80, 80), "story": (80, 250, 80, 340), "cover": (100, 240 + 60, 100, 240 + 60)}   # left, top, right, bottom
MIN_HEAD, MIN_BODY, MIN_ANY, MAX_WORDS = 64, 36, 28, 30
FONTS = ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial.ttf",
         "/System/Library/Fonts/Helvetica.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"]


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lum(c):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = c[:3]
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


TEMPLATES = Path(__file__).resolve().parents[1] / "templates" / "design"
MAGIC = {b"\x89PNG": "image/png", b"\xff\xd8\xff": "image/jpeg"}
HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")
UNSAFE = re.compile(r"<\s*[a-z!/]|file:|\.\./|\\\.\.", re.I)      # markup or a path in slide text = refused


def inside(p, *roots):
    p = Path(p).resolve()
    return any(p.is_relative_to(Path(r).resolve()) for r in roots)


def font(path, size):
    from PIL import ImageFont
    for p in [path] + FONTS if path else FONTS:
        if p and Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                continue
    return ImageFont.load_default(size=size)


def wrap(draw, text, f, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= width or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    return lines + ([cur] if cur else [])


def fit(draw, text, fpath, width, height, start, minimum):
    size = start
    while True:
        f = font(fpath, size)
        lines = wrap(draw, text, f, width)
        h = len(lines) * int(size * 1.2)
        if (h <= height and all(draw.textlength(l, font=f) <= width for l in lines)) or size <= minimum:
            return f, lines, size, h
        size -= 4


def text_block(img, draw, items, box, color, issues, name, band=None):
    """items: [(text, font path, start size, min size)]. Draws top-down inside box; records issues."""
    x0, y0, x1, y1 = box
    y = y0
    for text, fp, start, mn in items:
        if not text:
            continue
        f, lines, size, h = fit(draw, text, fp, x1 - x0, max(y1 - y, 1), start, mn)
        if size < mn:
            issues.append(f"{name}: font {size}px under the {mn}px minimum")
        if size < MIN_ANY:
            issues.append(f"{name}: text under {MIN_ANY}px")
        if band is not None:
            draw.rectangle([x0 - 30, y - 20, x1 + 30, y + h + 10], fill=band)
        for line in lines:
            draw.text((x0, y), line, font=f, fill=color)
            y += int(size * 1.2)
        y += int(size * 0.5)
        if y > y1:
            issues.append(f"{name}: text runs out of the safe zone (bottom {img.height - y1}px kept clear)")
    return y


def render_slides(brief, out, brand, issues, kind):
    from PIL import Image, ImageDraw
    W, H = SIZES[kind]
    l, t, r, b = SAFE[kind]
    bg, fg, ac = (hexrgb(brand["colors"].get(k, d)) for k, d in (("bg", "#111111"), ("text", "#FFFFFF"), ("accent", "#FFCC00")))
    if contrast(bg, fg) < 4.5:
        issues.append(f"brand text/background contrast {contrast(bg, fg):.1f}:1 is under 4.5:1")
    files = []
    for i, s in enumerate(brief.get("slides", []), 1):
        name = f"{'slide' if kind == 'carousel' else 'frame'}_{i:02d}.png"
        words = len(" ".join(str(s.get(k, "")) for k in ("headline", "body", "sticker")).split())
        if words > MAX_WORDS:
            issues.append(f"{name}: {words} words (max about {MAX_WORDS})")
        img = Image.new("RGB", (W, H), bg)
        d = ImageDraw.Draw(img)
        y = text_block(img, d, [(s.get("headline", ""), brand["fonts"].get("headline"), 110, MIN_HEAD),
                                (s.get("body", ""), brand["fonts"].get("body"), 52, MIN_BODY)], (l, t, W - r, H - b), fg, issues, name)
        if s.get("sticker"):
            text_block(img, d, [("[ " + s["sticker"] + " ]", brand["fonts"].get("body"), 44, MIN_BODY)], (l, y + 20, W - r, H - b), ac, issues, name)
        if brand.get("handle"):
            d.text((l, H - b + 20 if kind == "carousel" else H - b - 60), brand["handle"], font=font(brand["fonts"].get("body"), 32), fill=ac)
        img.save(out / name)
        files.append(name)
    return files


def render_cover(brief, ig, out, brand, issues):
    from PIL import Image, ImageDraw, ImageOps
    W, H = SIZES["cover"]
    title = brief.get("title", "")
    if len(title.split()) > 5:
        issues.append(f"cover title has {len(title.split())} words (max 5)")
    fr = (ig / brief["frame"]).resolve() if brief.get("frame") else None
    if fr and not inside(fr, ig / "media", ig / "designs"):
        issues.append("frame path outside the account folder (media/ or designs/ only): ignored"); fr = None
    base = ImageOps.fit(Image.open(fr).convert("RGB"), (W, H)) if fr and fr.exists() else Image.new("RGB", (W, H), hexrgb(brand["colors"].get("bg", "#111111")))
    if brief.get("frame") and not (fr and fr.exists()):
        issues.append(f"frame not found: {brief.get('frame')} (plain background used)")
    fg = hexrgb(brand["colors"].get("text", "#FFFFFF"))
    band = (0, 0, 0) if lum(fg) > 0.5 else (255, 255, 255)
    files = []
    l, t, r, b = SAFE["cover"]
    for tag, box in (("a", (l, t + 60, W - r, t + 560)), ("b", (l, H - b - 520, W - r, H - b - 20))):
        img = base.copy()
        d = ImageDraw.Draw(img)
        text_block(img, d, [(title, brand["fonts"].get("headline"), 120, MIN_HEAD)], box, fg, issues, f"cover_{tag}.png", band=band)
        if contrast(fg, band) < 4.5:
            issues.append(f"cover_{tag}.png: contrast under 4.5:1")
        img.save(out / f"cover_{tag}.png")
        files.append(f"cover_{tag}.png")
    grid(ig, out, out / "cover_a.png")
    files.append("grid_preview.png")
    return files


def grid(ig, out, cover):
    """3x3 profile grid mock-up (3:4 tiles): the new cover first, then our latest posts' frames when we have them."""
    from PIL import Image, ImageOps
    tw, th = 360, 480
    thumbs = [cover] + sorted((ig / "media").glob("*/frames/t01.jpg"), key=lambda p: p.stat().st_mtime, reverse=True)[:8]
    g = Image.new("RGB", (tw * 3 + 8, th * 3 + 8), (255, 255, 255))
    for i in range(9):
        tile = ImageOps.fit(Image.open(thumbs[i]).convert("RGB"), (tw, th)) if i < len(thumbs) else Image.new("RGB", (tw, th), (220, 220, 220))
        g.paste(tile, ((i % 3) * (tw + 4), (i // 3) * (th + 4)))
    g.save(out / "grid_preview.png")


def data_uri(p):
    p = Path(p)
    head = p.read_bytes()[:4]
    mime = next((m for k, m in MAGIC.items() if head.startswith(k)), None)
    if not mime:
        return None
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def fill(tpl, slide, brand, kind, ig, folder, issues, name):
    """Our template + escaped text; colours validated; images and fonts embedded only from allowed folders."""
    W, H = SIZES[kind]
    l, t, r, b = SAFE[kind]
    col = {k: brand["colors"].get(k, d) for k, d in (("bg", "#111111"), ("text", "#FFFFFF"), ("accent", "#FFCC00"))}
    for k, v in col.items():
        if not HEX.match(str(v)):
            issues.append(f"brand colour {k} '{str(v)[:20]}' is not #RRGGBB: default used")
            col[k] = {"bg": "#111111", "text": "#FFFFFF", "accent": "#FFCC00"}[k]
    img = ""
    if slide.get("image"):
        ip = (ig / str(slide["image"])).resolve()
        uri = data_uri(ip) if inside(ip, ig / "media", folder) and ip.is_file() else None
        if uri:
            img = f'<img class="img" src="{uri}">'
        else:
            issues.append(f"{name}: image '{str(slide['image'])[:60]}' refused (only PNG/JPEG under media/ or this design folder)")
    faces = []
    for fam, key in (("BrandHead", "headline"), ("BrandBody", "body")):
        fp = brand["fonts"].get(key)
        if fp and Path(fp).suffix.lower() in (".ttf", ".otf"):
            faces.append(f"@font-face {{ font-family: {fam}; src: url(data:font/ttf;base64,{base64.b64encode(Path(fp).read_bytes()).decode()}); }}")
    e = lambda k: html.escape(str(slide.get(k, "") or ""), quote=True)
    return Template(tpl).safe_substitute(
        width=W, height=H, top=t, right=r, bottom=b, left=l, bg=col["bg"], fg=col["text"], accent=col["accent"],
        fontface="\n".join(faces), image=img, headline=e("headline"), body=e("body"),
        sticker=f'<div class="sticker">{e("sticker")}</div>' if slide.get("sticker") else "",
        handle=html.escape(str(brand.get("handle", "")))[:40])


def render_html(brief, ig, folder, brand, issues, kind):
    """Playwright render of OUR template only. JavaScript off; every request except data: is aborted and counted."""
    name = str(brief.get("template", ""))
    tp = (TEMPLATES / f"{name}.html").resolve()
    if not re.match(r"^[a-z0-9_-]{1,40}$", name) or not inside(tp, TEMPLATES) or not tp.exists():
        issues.append(f"unknown template '{name[:40]}' (templates/design/*.html)")
        return []
    if not toolbox.have_module("playwright"):
        issues.append("template brief but Playwright is not installed (NEED PLAYWRIGHT): rendered with Pillow instead")
        return None
    from playwright.sync_api import sync_playwright
    tpl = tp.read_text(encoding="utf-8")
    W, H = SIZES[kind]
    files, blocked = [], []

    def guard(route):
        u = route.request.url
        if u.startswith("data:"):
            return route.continue_()
        blocked.append(u[:80])
        return route.abort()
    try:
        with sync_playwright() as p:
            br = p.chromium.launch()
            ctx = br.new_context(viewport={"width": W, "height": H}, java_script_enabled=False, offline=True)
            ctx.route("**/*", guard)
            pg = ctx.new_page()
            for i, slide in enumerate(brief.get("slides", []), 1):
                nm = f"{'slide' if kind == 'carousel' else 'frame'}_{i:02d}.png"
                pg.set_content(fill(tpl, slide, brand, kind, ig, folder, issues, nm), wait_until="load")
                pg.screenshot(path=str(folder / nm), clip={"x": 0, "y": 0, "width": W, "height": H})
                files.append(nm)
            br.close()
    except Exception as e:
        issues.append(f"Playwright render failed ({e.__class__.__name__}; cd 03_Instagram && python3 -m smm.setup_tools installs Chromium)")
        return None
    if blocked:
        issues.append(f"{len(blocked)} outside request(s) blocked (only embedded images are allowed): {', '.join(blocked[:3])}")
    return files


def check_sizes(folder, files, kind, issues):
    from PIL import Image
    want = SIZES[kind]
    for f in files:
        if f.endswith(".png") and f != "grid_preview.png":
            with Image.open(folder / f) as im:
                if im.size != want:
                    issues.append(f"{f}: {im.size[0]}x{im.size[1]}, should be {want[0]}x{want[1]}")


def render(ig, brief_path, brand):
    folder = brief_path.parent
    issues = []
    try:
        brief = json.loads(brief_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        brief, files = {}, []
        issues.append(f"brief.json is not valid JSON ({e.msg} line {e.lineno})")
    if not isinstance(brief, dict):
        issues.append("brief.json must be one JSON object (not a list)")
        brief = {}
    kind = brief.get("kind", "carousel")
    files = []
    if brief and kind not in SIZES:
        issues.append(f"unknown kind '{kind}' (carousel, story, cover)")
    elif brief:
        if kind == "cover":
            files = render_cover(brief, ig, folder, brand, issues)
        else:
            bad = [f"slide {i}: {k}" for i, sl in enumerate(brief.get("slides", []) + [{"title": brief.get("title", "")}], 1)
                   for k, v in (sl.items() if isinstance(sl, dict) else []) if k != "image" and UNSAFE.search(str(v))]
            if bad:
                issues.append("text with HTML tags or a file path is not rendered (security): " + ", ".join(bad[:4]))
            elif brief.get("html"):
                issues.append("agent-written HTML is not rendered (security: it could load local files); use \"template\": \"basic\"")
            else:
                got = render_html(brief, ig, folder, brand, issues, kind) if brief.get("template") else None
                files = got if got is not None else render_slides(brief, folder, brand, issues, kind)
        check_sizes(folder, files, kind, issues)
    notes = brand.get("_notes", [])
    rep = [f"# Render report — {folder.name}", f"Kind: {kind}  Files: {', '.join(files) or 'none'}", f"Issues: {len(issues)}"]
    rep += [f"- {i}" for i in issues] + ([f"Note: {n}" for n in notes])
    tmp = folder / ".render_report.md.tmp"
    tmp.write_text("\n".join(rep) + "\n", encoding="utf-8")
    os.replace(tmp, folder / "render_report.md")
    return files, issues


def load_brand(acc):
    p = acc / "brand" / "brand.json"
    try:
        b = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    except json.JSONDecodeError:
        b = {}
    if not isinstance(b, dict):
        b = {}
    b.setdefault("colors", {}); b.setdefault("fonts", {})
    b["_notes"] = [] if p.exists() else ["no brand kit (accounts/<a>/brand/brand.json): neutral colours and a system font used (S12)"]
    if not isinstance(b["colors"], dict):
        b["colors"] = {}
    for k, v in list(b["colors"].items()):          # validated once: "red", "#fff" or a typo never crashes a render
        if not HEX.match(str(v)):
            b["_notes"].append(f"brand colour {k}={str(v)[:20]!r} is not #RRGGBB: the default colour is used")
            del b["colors"][k]
    if not isinstance(b["fonts"], dict):
        b["fonts"] = {}
    for k, v in list(b["fonts"].items()):
        fp = (Path(v) if Path(v).is_absolute() else acc / "brand" / v).resolve()
        ok = fp.suffix.lower() in (".ttf", ".otf", ".ttc") and fp.is_file() and (inside(fp, acc / "brand") or str(fp) in FONTS)
        b["fonts"][k] = str(fp) if ok else None
    return b


def due(ig):
    out = []
    for b in sorted((ig / "designs").glob("*/brief.json")):
        rep = b.parent / "render_report.md"
        if not rep.exists() or rep.stat().st_mtime < b.stat().st_mtime:
            out.append(b)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--account", required=True); ap.add_argument("--brief")
    a = ap.parse_args()
    toolbox.need_module("PIL", "pillow", a.account)
    root = Path(os.environ.get("SMM_ROOT") or Path(__file__).resolve().parents[2])
    acc = root / "accounts" / a.account
    ig = acc / "instagram"
    if a.brief:
        b = (ig / a.brief).resolve()
        if not inside(b, ig / "designs") or b.name != "brief.json":
            print("REFUSED: --brief must be designs/<folder>/brief.json of this account")
            return 2
        todo = [b]
    else:
        todo = due(ig)
    brand = load_brand(acc)
    total = 0
    for b in todo:
        files, issues = render(ig, b, brand)
        total += len(issues)
        print(f"{b.parent.name}: {len(files)} file(s), {len(issues)} issue(s)")
    print(f"DONE: {len(todo)} brief(s) rendered, {total} issue(s) in render_report.md" if todo else "no new briefs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
