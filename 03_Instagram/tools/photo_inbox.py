#!/usr/bin/env python3
"""Copy the owner's screenshots from Drive INPUT/03_PHOTO into the team's folder, so the analyst can open them. No AI tokens.

    python3 03_Instagram/tools/photo_inbox.py --account A

config.json "photo_inbox" = the synced local path of Drive INPUT/03_PHOTO. The inbox is only read, never changed.
New images go to accounts/A/instagram/inputs/photos/<file> (the agents' Read is limited to the repo, so this copy is the
only way a retention graph reaches the analyst, ig-11). With Tesseract + pytesseract installed, the numbers it reads go to
<file>.ocr.txt, marked (estimate): the analyst still looks at the image itself.

Naming rule for retention screenshots (tell the owner once): retention_<reel code or media id>[_drop<seconds>].png,
e.g. retention_C9xYz12_drop4.png. Such files also get a row in data/retention_screenshots.csv (reel, drop_s, file, source);
without _drop<N> the drop second stays empty until the analyst reads the image (it writes it in its report, not here).
Only real image files (PNG/JPEG/HEIC/WEBP by their first bytes) are copied; links are never followed.
Missing photo_inbox: exits with NEED PHOTO_INBOX.
"""
import argparse, hashlib, json, os, re, shutil, sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from smm import fileio, toolbox  # noqa: E402

IMG = {".png", ".jpg", ".jpeg", ".heic", ".webp"}
NAME = re.compile(r"^retention[_-]([A-Za-z0-9_-]+?)(?:[_-]drop(\d+(?:\.\d+)?)s?)?$", re.I)
COLS = ["reel", "drop_s", "file", "source", "added_at"]


def is_image(p: Path) -> bool:
    head = p.read_bytes()[:12]
    return head.startswith((b"\x89PNG", b"\xff\xd8\xff")) or (head[4:8] == b"ftyp") or (head[:4] == b"RIFF" and head[8:12] == b"WEBP")


def ocr(p: Path) -> str:
    if not (toolbox.have_module("pytesseract") and toolbox.have_bin("tesseract") and toolbox.have_module("PIL")):
        return ""
    try:
        import pytesseract
        from PIL import Image
        text = pytesseract.image_to_string(Image.open(p))
    except Exception:
        return ""
    nums = re.findall(r"\d+(?:[.,:]\d+)?\s*(?:%|s|sec)?", text)
    return "OCR numbers (estimate, check against the image): " + ", ".join(n.strip() for n in nums[:40]) + "\n\n--- raw OCR ---\n" + text


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--account", required=True)
    a = ap.parse_args()
    root = Path(os.environ.get("SMM_ROOT") or Path(__file__).resolve().parents[2])
    ig = root / "accounts" / a.account / "instagram"
    cfg = json.loads((ig / "config.json").read_text(encoding="utf-8")) if (ig / "config.json").exists() else {}
    inbox = Path(cfg.get("photo_inbox", "")) if cfg.get("photo_inbox") else None
    if not inbox or not inbox.is_dir():
        print("NEED PHOTO_INBOX: set \"photo_inbox\" in accounts/<a>/instagram/config.json to the synced Drive folder INPUT/03_PHOTO "
              f"(cd 03_Instagram && python3 -m smm.setup_tools --account {a.account} finds it)")
        return 3
    dst = ig / "inputs" / "photos"
    dst.mkdir(parents=True, exist_ok=True)
    reg = ig / "data" / "retention_screenshots.csv"
    have = {r["file"] for r in fileio.read_rows(reg)}
    new_rows, n, n_ocr = [], 0, 0
    real_inbox = inbox.resolve()
    for f in sorted(inbox.iterdir()):
        if f.suffix.lower() not in IMG or f.is_symlink() or not f.is_file() or not f.resolve().is_relative_to(real_inbox):
            continue                                       # never follow a link out of the inbox
        if not is_image(f):
            continue
        out = dst / f.name
        if out.exists():
            a_, b_ = f.stat(), out.stat()
            if a_.st_size == b_.st_size and int(a_.st_mtime) == int(b_.st_mtime):
                continue                                   # same size and time (copy2 keeps the time): not read again
            if a_.st_size == b_.st_size and hashlib.sha256(out.read_bytes()).digest() == hashlib.sha256(f.read_bytes()).digest():
                continue
        shutil.copy2(f, out)
        n += 1
        t = ocr(out)
        if t:
            (dst / (f.name + ".ocr.txt")).write_text(t, encoding="utf-8"); n_ocr += 1
        m = NAME.match(f.stem)
        rel = out.relative_to(ig).as_posix()
        if m and rel not in have:
            new_rows.append({"reel": m.group(1), "drop_s": m.group(2) or "", "file": rel, "source": "owner screenshot",
                             "added_at": datetime.now(timezone.utc).isoformat(timespec="minutes")})
    for row in new_rows:
        fileio.append_row(reg, COLS, row)
    print(f"DONE: {n} new photo(s) copied, {n_ocr} OCR, {len(new_rows)} retention screenshot(s) registered" if n else "no new photos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
