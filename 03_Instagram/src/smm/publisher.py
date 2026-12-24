"""Publisher: the only code that queues a post (constitution C1, C2, decisions D-14, D-16).

Guards, in order:
  1. the post passes the checker (with the account's niche);
  2. the exact file version has a valid owner yes in the one approval ledger (board/approvals.csv, smm.approval);
  3. its media files are in the edited inbox and unchanged since the yes (media sha256 in the ledger, D-16);
  4. it has not been sent before (board/published.csv, and tools/buffer_publish.py also checks board/buffer_log.csv);
  5. the media files meet Instagram's specs (smm.media_spec: length, size, ratio; loudness and crop are warnings);
  6. every media file has a public URL from config.json ("media_urls" map or "media_url_template"); Buffer needs a
     public URL. The publisher never uploads a file anywhere: no URL = a clear NEED.

The runner's publish-due job calls prepare() and then tools/buffer_publish.py (Buffer queue: Buffer posts at the slot).

    python -m smm.publisher accounts/<account>/instagram pack/<week>/post_1.md   (check only: READY or BLOCKED)
"""
from __future__ import annotations

import csv
import json
import sys
import urllib.parse
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from smm import approval, checker, media_spec

VIDEO = {".mp4", ".mov", ".m4v"}


@dataclass
class Result:
    ok: bool
    reason: str
    payload: dict | None = None


def sent_rows(account: Path) -> list[dict]:
    log = Path(account) / "board" / "published.csv"
    if not log.exists():
        return []
    with log.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def send_state(account: Path, digest: str) -> str:
    """'queued' (Buffer took it), 'stuck' (a 'sending' row with no result: a run stopped mid-call, check Buffer by hand,
    never resent automatically), 'failed' (Buffer refused or errored: retried at the next tick) or '' (never tried)."""
    state = ""
    for r in sent_rows(account):
        if r.get("sha256") != digest:
            continue
        m = r.get("mode", "queue")
        if m == "queue":
            return "queued"
        state = {"sending": "stuck", "failed": "failed"}.get(m, state)
    return state


def already_sent(account: Path, digest: str) -> bool:
    """True when this version is queued in Buffer, or a send started and never finished (never resent automatically)."""
    return send_state(account, digest) in ("queued", "stuck")


def media_urls(account: Path, names: list[str]) -> tuple[list[str], list[str]]:
    """(urls, names without a URL). config.json: "media_urls": {"file.mp4": "https://..."} wins over
    "media_url_template": "https://host/path/{name}" ({name} is URL-quoted)."""
    p = Path(account) / "config.json"
    cfg = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    urls, missing = [], []
    for n in names:
        u = (cfg.get("media_urls") or {}).get(n) or (cfg["media_url_template"].format(name=urllib.parse.quote(n))
                                                     if cfg.get("media_url_template") else "")
        if u.startswith("https://"):
            urls.append(u)
        else:
            missing.append(n)
    return urls, missing


def prepare(account: Path, post: Path, niche: str | None = "igaming", now: datetime | None = None) -> Result:
    """account = accounts/<a>/instagram."""
    account, post = Path(account), Path(post)
    text = post.read_text(encoding="utf-8")
    problems = checker.check(text, regulated=niche)
    if problems:
        return Result(False, "checker failed: " + "; ".join(problems))
    digest = approval.file_hash(post)
    yes = approval.valid_yes(account, digest, now)
    if not yes:
        return Result(False, "not approved: this exact version has no valid owner yes (C1; a yes lasts 48 h)")
    missing, media_now = approval.media_state(account, text)
    if missing:
        return Result(False, "media missing in the edited inbox: " + ", ".join(missing))
    if yes.get("media_sha256", "") != media_now:
        return Result(False, "media changed after the owner's yes: needs a new yes")
    if already_sent(account, digest):
        return Result(False, "already sent")
    names = [n.strip() for n in checker.field(text, "Media").split(",") if n.strip()]
    if not all(checker.safe_name(n) for n in names):
        return Result(False, "media name with a path in it: refused (D-16)")
    inbox = Path(approval._cfg(account).get("edited_inbox", ""))
    cover = [n.strip() for n in checker.field(text, "Cover").split(",") if n.strip() and n.strip().lower() not in ("none", "-")]
    fails, warns = media_spec.check([(inbox / n, "media") for n in names] + [(inbox / n, "cover") for n in cover if checker.safe_name(n)])
    if fails:
        return Result(False, "media spec: " + "; ".join(fails[:3]))
    urls, no_url = media_urls(account, names)
    if no_url:
        return Result(False, "NEED MEDIA_URL: no public URL for " + ", ".join(no_url) +
                      " (config.json media_url_template or media_urls; Buffer needs a public link)")
    kind = "video" if names and Path(names[0]).suffix.lower() in VIDEO else "images"
    s = checker.sections(text)
    return Result(True, "ready", {"mode": "queue", "caption": s.get("Caption", ""), "sha256": digest,
                                  "media_kind": kind, "media_urls": urls, "approval_id": yes["id"],
                                  "warnings": warns})


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(__doc__)
        return 2
    account, post = Path(argv[1]), Path(argv[1]) / argv[2]
    r = prepare(account, post)
    print(("READY" if r.ok else "BLOCKED") + f": {r.reason}")
    return 0 if r.ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
