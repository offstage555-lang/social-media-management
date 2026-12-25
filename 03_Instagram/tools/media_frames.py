#!/usr/bin/env python3
"""Let the team SEE our media: frames, cut points, a transcript, cover-frame candidates and specs. No AI tokens.

    python3 03_Instagram/tools/media_frames.py --account A [--max 5] [--keep-video]

Sources (official only, our own media, C-21):
  1. our published reels/videos: data/IG_media_urls.json (official media_url, written by ig_collect.py), downloaded only to
     process them and deleted afterwards (unless --keep-video);
  2. edited reels waiting to be posted: config.json "edited_inbox" (Drive INPUT/02_EDITED), read in place, never changed.
Writes accounts/A/instagram/media/<id>/ (id = Instagram media id, or edited_<file stem>):
  frames/t00.jpg..t03.jpg   the first 3 seconds (hook, ig-07 / ig-03)
  frames/drop_<s>.jpg       the frame at each drop second from data/retention_screenshots.csv (ig-11)
  cuts/cut_NN_<s>.jpg       one frame per shot (PySceneDetect, else ffmpeg's scene filter)
  cover_candidates/cN_<s>.jpg  up to 3 frames with the biggest sharp face (OpenCV), 1080 wide (ig-24)
  transcript.txt            "[start-end] text" lines (faster-whisper, word end times) when installed
  info.json                 duration, size, ratio, fps, loudness (LUFS), faces, notes
and media/INDEX.md (one line per item) for the auditor, analyst, writer and IG Manager, who open the JPGs with Read.
SMM_OFFLINE=1 (dry runs) skips downloads. Missing ffmpeg: exits with NEED FFMPEG. Missing optional tools are written in info.json notes, never guessed.
"""
import argparse, csv, hashlib, json, os, shutil, subprocess, sys, tempfile, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from smm import media_spec, toolbox  # noqa: E402

VIDEO = {".mp4", ".mov", ".m4v"}


def ff(*args, timeout=300):
    return subprocess.run([shutil.which("ffmpeg"), "-v", "error", "-y", *map(str, args)], capture_output=True, text=True, timeout=timeout)


def grab(video, t, out, width=540):
    out.parent.mkdir(parents=True, exist_ok=True)
    ff("-ss", f"{max(t, 0):.2f}", "-i", video, "-frames:v", "1", "-vf", f"scale={width}:-2", "-q:v", "3", out)
    return out.exists()


def scene_cuts(video, duration, limit=12):
    """Start time of each shot after the first."""
    if toolbox.have_module("scenedetect"):
        try:
            from scenedetect import ContentDetector, detect
            return [round(s[0].get_seconds(), 2) for s in detect(str(video), ContentDetector())][1:limit + 1], "pyscenedetect"
        except Exception as e:
            note = f"pyscenedetect failed ({e.__class__.__name__}); ffmpeg scene filter used"
    else:
        note = "PySceneDetect not installed; ffmpeg scene filter used"
    r = subprocess.run([shutil.which("ffmpeg"), "-hide_banner", "-i", str(video), "-vf", "select='gt(scene,0.35)',showinfo", "-f", "null", "-"],
                       capture_output=True, text=True, timeout=600)
    ts = []
    for line in r.stderr.splitlines():
        if "pts_time:" in line:
            try:
                ts.append(round(float(line.split("pts_time:")[1].split()[0]), 2))
            except ValueError:
                pass
    return ts[:limit], note


def cover_candidates(video, duration, out_dir, n=3):
    """Score one frame per second by the biggest face times sharpness (OpenCV). Returns [(t, score, faces)], note."""
    if not toolbox.have_module("cv2"):
        return [], "OpenCV not installed: no face-based cover candidates (NEED OPENCV)"
    import cv2
    xml = os.path.join(getattr(getattr(cv2, "data", None), "haarcascades", ""), "haarcascade_frontalface_default.xml")
    casc = cv2.CascadeClassifier(xml) if os.path.exists(xml) else None
    if casc is not None and casc.empty():
        casc = None
    scored = []
    with tempfile.TemporaryDirectory() as d:
        step = max(1.0, (duration or 1) / 60)
        ff("-i", video, "-vf", f"fps=1/{step:.2f},scale=540:-2", Path(d) / "s_%04d.jpg", timeout=900)
        for f in sorted(Path(d).glob("s_*.jpg")):
            t = (int(f.stem.split("_")[1]) - 1) * step
            img = cv2.imread(str(f))
            if img is None:
                continue
            g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            faces = casc.detectMultiScale(g, 1.1, 5, minSize=(40, 40)) if casc is not None else []
            sharp = cv2.Laplacian(g, cv2.CV_64F).var()
            big = max((w * h for (_, _, w, h) in faces), default=0) / (g.shape[0] * g.shape[1])
            scored.append((round(t, 2), round(big * 100 * (1 + min(sharp, 500) / 500), 3) if len(faces) else round(min(sharp, 500) / 5000, 3), len(faces)))
    with_face = sorted([s for s in scored if s[2]], key=lambda s: -s[1])[:n]
    note = ("OpenCV face model not found (install opencv-python-headless); the sharpest frames are offered instead" if casc is None
            else "" if with_face else "no clear face found; the sharpest frames are offered instead")
    pick = with_face or sorted(scored, key=lambda s: -s[1])[:n]
    out = []
    for i, (t, sc, nf) in enumerate(pick, 1):
        if grab(video, t, out_dir / f"c{i}_{t:05.1f}s.jpg", width=1080):
            out.append({"t": t, "score": sc, "faces": nf, "file": f"cover_candidates/c{i}_{t:05.1f}s.jpg"})
    return out, note


def transcript(video, out, model="small"):
    if not toolbox.have_module("faster_whisper"):
        return "faster-whisper not installed: no transcript (NEED FASTER_WHISPER)"
    try:
        from faster_whisper import WhisperModel
        segs, _ = WhisperModel(model, compute_type="int8").transcribe(str(video), word_timestamps=True)
        lines = [f"[{s.start:06.2f}-{s.end:06.2f}] {s.text.strip()}" for s in segs]
        out.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return ""
    except Exception as e:
        return f"transcript failed: {e.__class__.__name__}"


def drops_for(ig, item_id, permalink):
    out = []
    p = ig / "data" / "retention_screenshots.csv"
    if p.exists():
        for r in csv.DictReader(p.open(encoding="utf-8")):
            ref = (r.get("reel") or "").strip()
            if ref and (ref == item_id or (permalink and ref in permalink)):
                try:
                    out.append(float(r.get("drop_s") or ""))
                except ValueError:
                    pass
    return sorted(set(out))


def process(ig, item_id, video, meta, keep):
    d = ig / "media" / item_id
    d.mkdir(parents=True, exist_ok=True)
    info = {"id": item_id, **meta, **media_spec.probe(video), "notes": []}
    dur = info.get("duration") or 0
    for t in (0.05, 1, 2, 3):
        if t <= max(dur, 0.1):
            grab(video, t, d / "frames" / f"t{int(t):02d}.jpg")
    for s in drops_for(ig, item_id, meta.get("permalink", "")):
        grab(video, s, d / "frames" / f"drop_{s:05.1f}s.jpg")
    cuts, note = scene_cuts(video, dur)
    if note:
        info["notes"].append(note)
    for i, t in enumerate(cuts, 1):
        grab(video, t, d / "cuts" / f"cut_{i:02d}_{t:05.1f}s.jpg")
    info["cuts"] = cuts
    info["cover_candidates"], note = cover_candidates(video, dur, d / "cover_candidates")
    if note:
        info["notes"].append(note)
    note = transcript(video, d / "transcript.txt")
    if note:
        info["notes"].append(note)
    info["lufs"] = media_spec.loudness(video) if info.get("has_audio") else None
    if info.get("has_audio") and info["lufs"] is None:
        info["notes"].append("loudness not measured")
    info["frames"] = sorted(p.relative_to(d).as_posix() for p in d.rglob("*.jpg"))
    (d / "info.json").write_text(json.dumps(info, indent=1, ensure_ascii=False), encoding="utf-8")
    if not keep and meta.get("source") == "instagram":
        Path(video).unlink(missing_ok=True)
    return info


def fetch(url, out):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "smm-media-frames"}), timeout=120) as r, open(out, "wb") as f:
        shutil.copyfileobj(r, f)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()[:16]


def index(ig):
    rows = []
    for f in sorted((ig / "media").glob("*/info.json")):
        i = json.loads(f.read_text(encoding="utf-8"))
        rows.append(f"| {i['id']} | {i.get('source', '')} | {i.get('permalink', i.get('file', ''))} | {i.get('duration')} s | "
                    f"{i.get('width')}x{i.get('height')} | {i.get('lufs')} | {len(i.get('cuts', []))} | {len(i.get('cover_candidates', []))} | "
                    f"{'yes' if (f.parent / 'transcript.txt').exists() else 'no'} | {'; '.join(i.get('notes', []))[:120]} |")
    (ig / "media" / "INDEX.md").write_text(
        "# Media index (written by tools/media_frames.py; open the JPGs with Read)\n\n"
        "| Id | Source | Post / file | Length | Size | LUFS | Cuts | Cover options | Transcript | Notes |\n|---|---|---|---|---|---|---|---|---|---|\n"
        + "\n".join(rows) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--account", required=True); ap.add_argument("--max", type=int, default=5); ap.add_argument("--keep-video", action="store_true")
    a = ap.parse_args()
    toolbox.need_bin("ffmpeg", "ffmpeg", a.account)
    toolbox.need_bin("ffprobe", "ffmpeg", a.account)
    root = Path(os.environ.get("SMM_ROOT") or Path(__file__).resolve().parents[2])
    ig = root / "accounts" / a.account / "instagram"
    (ig / "media").mkdir(parents=True, exist_ok=True)
    done, notes = 0, []
    mu = ig / "data" / "IG_media_urls.json"
    media = json.loads(mu.read_text(encoding="utf-8")).get("media", []) if mu.exists() else []
    if os.environ.get("SMM_OFFLINE") == "1":
        media = []                                   # dry runs: no download, only the local edited inbox
    local_ok = os.environ.get("SMM_TEST_LOCAL_MEDIA") == "1"     # tests only: a local fake media host
    for m in media:
        if done >= a.max:
            break
        if m.get("media_type") != "VIDEO" or not m.get("media_url") or (ig / "media" / m["id"] / "info.json").exists():
            continue
        if not str(m["media_url"]).startswith(("https://",) + (("http://127.0.0.1", "http://localhost") if local_ok else ())):
            notes.append(f"{m['id']}: media_url is not https; skipped"); continue
        v = ig / "media" / m["id"] / "video.mp4"
        v.parent.mkdir(parents=True, exist_ok=True)
        try:
            fetch(m["media_url"], v)
        except Exception as e:
            notes.append(f"{m['id']}: download failed ({e.__class__.__name__}; media_url expires, next collect refreshes it)"); continue
        process(ig, m["id"], v, {"source": "instagram", "permalink": m.get("permalink", ""), "published_at": m.get("timestamp", "")}, a.keep_video)
        done += 1
    try:
        cfg = json.loads((ig / "config.json").read_text(encoding="utf-8")) if (ig / "config.json").exists() else {}
    except ValueError:
        cfg = {}
    inbox = Path(cfg.get("edited_inbox", "")) if cfg.get("edited_inbox") else None
    for v in sorted(inbox.iterdir()) if inbox and inbox.is_dir() else []:
        if done >= a.max:
            break
        if v.suffix.lower() not in VIDEO:
            continue
        iid = "edited_" + "".join(c if c.isalnum() or c in "-_" else "_" for c in v.stem)
        old = ig / "media" / iid / "info.json"
        st = v.stat()
        prev = {}
        if old.exists():
            try:
                prev = json.loads(old.read_text(encoding="utf-8"))
            except ValueError:
                prev = {}
        if prev.get("size") == st.st_size and prev.get("mtime_ns") == st.st_mtime_ns:
            continue                                 # unchanged (size + mtime): not read again (Drive "stream" files)
        s = sha(v)
        if prev.get("sha") == s:
            continue
        process(ig, iid, v, {"source": "edited_inbox", "file": v.name, "sha": s, "size": st.st_size, "mtime_ns": st.st_mtime_ns}, True)
        done += 1
    index(ig)
    print(f"DONE: {done} media item(s) processed" + (f"; {'; '.join(notes[:3])}" if notes else "") if done or notes else "no new media")
    return 0


if __name__ == "__main__":
    sys.exit(main())
