"""Guest pipeline inputs (skills yt-08 guest research, yt-09 interview script, yt-10 host prep).

The owner (through CUE) gives a CONFIRMED guest and the guest's LinkedIn URL:
    python3 04_YouTube/tools/guest_intake.py --account A --name "Full Name" --linkedin https://www.linkedin.com/in/<id>
        [--company "..."] [--role "..."] [--record-date YYYY-MM-DD] [--notes "..."] [--confirmed-by "<owner's words>"]
It writes accounts/<a>/youtube/inputs/guests/<slug>.md (the guest card; Python only, agents cannot write inputs/) and
copies the owner's own files about the guest (a profile PDF he saved himself, notes, a bio) from the guest inbox
(config.json "guest_inbox", default INPUT/04_GUESTS/<slug>/) into accounts/<a>/youtube/inputs/guests/<slug>/.

RULE (YC-04): the LinkedIn URL is only an IDENTIFIER (which person). Nothing opens, fetches or scrapes LinkedIn or any
logged-in site: no code here makes a network call, and the research skill may use only public web search (company
pages, talks, podcasts, articles, press releases, regulator registers) plus the owner's own files. What cannot be found
that way is written under "## Missing info" and asked of the owner, never guessed.
"""
from __future__ import annotations

import re
import shutil
import unicodedata
from datetime import datetime
from pathlib import Path

from smm_core import fileio, profile

LINKEDIN = re.compile(r"^https?://([a-z]{2,3}\.)?(www\.)?linkedin\.com/(in|pub)/[A-Za-z0-9\-_%.]{2,100}/?(\?.*)?$", re.I)
OWNER_FILE_TYPES = {".pdf", ".txt", ".md", ".docx", ".rtf", ".html", ".htm", ".json", ".csv", ".jpg", ".jpeg", ".png"}
MAX_OWNER_FILE_MB = 25


def slug_of(name: str) -> str:
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:60] or "guest"


def linkedin_id(url: str) -> str:
    """The public profile id from the URL (the only thing we keep from it). Raises ValueError for anything that is not
    a linkedin.com/in/<id> profile URL."""
    url = (url or "").strip()
    if not LINKEDIN.match(url):
        raise ValueError("not a LinkedIn profile URL (https://www.linkedin.com/in/<id>)")
    return re.sub(r"[?#].*$", "", url).rstrip("/").rsplit("/", 1)[-1]


def guests_dir(ig: Path) -> Path:
    return Path(ig) / "inputs" / "guests"


def cards(ig: Path) -> list[Path]:
    return sorted(guests_dir(ig).glob("*.md"))


def card_fields(p: Path) -> dict:
    out = {}
    for line in Path(p).read_text(encoding="utf-8", errors="ignore").splitlines():
        m = re.match(r"^([A-Za-z ]+):\s*(.*)$", line)
        if m:
            out[m.group(1).strip().lower()] = m.group(2).strip()
    return out


def research_for(ig: Path, slug: str) -> list[Path]:
    return sorted((Path(ig) / "research").glob(f"YT_guest_*_{slug}.md"), key=lambda f: f.stat().st_mtime)


def scripts_for(ig: Path, slug: str) -> list[Path]:
    return sorted((Path(ig) / "scripts").glob(f"YT_interview_*_{slug}.md"), key=lambda f: f.stat().st_mtime)


def reviews_for(ig: Path, slug: str) -> list[Path]:
    return sorted((Path(ig) / "checks").glob(f"YT_interview_review_*_{slug}.md"), key=lambda f: f.stat().st_mtime)


def new_guests(ig: Path) -> list[str]:
    """Guest cards with no research yet (or a card changed after its research: the owner added a file)."""
    out = []
    for c in cards(ig):
        slug = c.stem
        r = research_for(ig, slug)
        files = [f for f in (guests_dir(ig) / slug).glob("*") if f.is_file()] if (guests_dir(ig) / slug).is_dir() else []
        newest_in = max([c.stat().st_mtime] + [f.stat().st_mtime for f in files])
        if not r or r[-1].stat().st_mtime < newest_in:
            out.append(slug)
    return out


REVIEW_FAIL = re.compile(r"^\s*\**verdict\**\s*:\s*\**\s*(fail|reject)", re.I | re.M)
MAX_SCRIPT_VERSIONS = 2          # per research version: the first script and one rewrite after a FAIL review; then escalation


def script_name(ig: Path, slug: str, date: str) -> str:
    """The file name of the next interview script: YT_interview_<date>_<slug>.md, then YT_interview_<date>-r<n>_<slug>.md
    (n = 2, 3, ...: a rewrite never overwrites an older version, and the count of versions stays true)."""
    n = len(scripts_for(ig, slug))
    return f"YT_interview_{date}{'' if not n else f'-r{n + 1}'}_{slug}.md"


def scripts_since_research(ig: Path, slug: str) -> list[Path]:
    """The scripts written from the newest research (new research, e.g. after the owner's answers, starts a new round)."""
    r = research_for(ig, slug)
    t = r[-1].stat().st_mtime if r else 0
    return [s for s in scripts_for(ig, slug) if s.stat().st_mtime >= t]


def interviews_todo(ig: Path) -> list[str]:
    """Guests whose research is done and who need an interview script: none from the newest research yet (first
    research, or research redone after the owner's answers or files), or the newest review FAILED it and there has been
    only one script from this research so far (one rewrite, then escalation)."""
    out = []
    for c in cards(ig):
        slug = c.stem
        r, v = research_for(ig, slug), reviews_for(ig, slug)
        if not r:
            continue
        s = scripts_since_research(ig, slug)
        if not s:
            out.append(slug)
            continue
        if v and v[-1].stat().st_mtime >= s[-1].stat().st_mtime and len(s) < MAX_SCRIPT_VERSIONS and \
                REVIEW_FAIL.search(v[-1].read_text(encoding="utf-8", errors="ignore")):
            out.append(slug)
    return out


def reviews_todo(ig: Path) -> list[str]:
    """Interview scripts with no review newer than them."""
    out = []
    for c in cards(ig):
        s, v = scripts_for(ig, c.stem), reviews_for(ig, c.stem)
        if s and (not v or v[-1].stat().st_mtime < s[-1].stat().st_mtime):
            out.append(c.stem)
    return out


def escalations(ig: Path) -> list[str]:
    """Guests whose script failed review after the one rewrite (the YT Manager -> CUE -> owner)."""
    out = []
    for c in cards(ig):
        s, v = scripts_since_research(ig, c.stem), reviews_for(ig, c.stem)
        if len(s) >= MAX_SCRIPT_VERSIONS and v and v[-1].stat().st_mtime >= s[-1].stat().st_mtime and \
                REVIEW_FAIL.search(v[-1].read_text(encoding="utf-8", errors="ignore")):
            out.append(c.stem)
    return out


# ---------- the research's "Missing info" as owner questions (D-30: asked, never guessed) ----------

ANSWERS_FILE = "owner_answers.md"                 # inputs/guests/<slug>/owner_answers.md: the owner's answers (an owner file)
QUESTIONS_LOG = "questions.csv"                  # inputs/guests/questions.csv: every answered or cleared question id
Q_FIELDS = ["time", "id", "slug", "status", "by", "question", "answer"]


def question_id(slug: str, question: str) -> str:
    """GQ-<8 hex>: the same question for the same guest keeps its id when the research is redone."""
    import hashlib
    norm = " ".join(re.sub(r"[^\w\s]", " ", question.lower()).split())
    return "GQ-" + hashlib.sha256(f"{slug}|{norm}".encode()).hexdigest()[:8]


def missing_info(text: str) -> list[str]:
    m = re.search(r"^## Missing info\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return [ln[2:].strip() for ln in (m.group(1).splitlines() if m else []) if ln.startswith("- ")
            and ln[2:].strip().lower().rstrip(".") not in ("none", "-", "")]


def questions_done(ig: Path) -> dict[str, dict]:
    return {r["id"]: r for r in fileio.read_rows(guests_dir(ig) / QUESTIONS_LOG)}


def open_questions(ig: Path, today: str = "") -> list[dict]:
    """[{id, slug, question, research}] from each guest's newest research, minus the ones he answered or cleared, until
    the recording day has passed."""
    done = questions_done(ig)
    out = []
    for c in cards(ig):
        rec = card_fields(c).get("recording date", "")
        if today and rec and rec < today:
            continue
        r = research_for(ig, c.stem)
        if not r:
            continue
        for q in missing_info(r[-1].read_text(encoding="utf-8", errors="ignore")):
            qid = question_id(c.stem, q)
            if qid not in done:
                out.append({"id": qid, "slug": c.stem, "question": q, "research": r[-1].name})
    return out


def answer(ig: Path, qid: str, text: str = "", by: str = "owner-chat", now: datetime | None = None) -> dict:
    """The owner answers (text) or clears (no text) one question. An answer is written into the guest's owner files
    (inputs/guests/<slug>/owner_answers.md), so the research reruns with it and then the interview script (D-30: from
    the owner, never guessed). Raises KeyError for an unknown id, ValueError for an id already answered or a secret."""
    qid = (qid or "").strip()
    hit = next((q for q in open_questions(ig) if q["id"] == qid), None)
    if not hit:
        if qid in questions_done(ig):
            raise ValueError(f"{qid} is already {questions_done(ig)[qid]['status']}")
        raise KeyError(qid)
    text = " ".join((text or "").split())[:1000]
    from smm_core import onboard
    if text and onboard.SECRETISH.search(text):
        raise ValueError("this looks like a password, token or key: never in chat")
    when = (now or fileio.utcnow()).astimezone(profile.TZ)
    if text:
        d = guests_dir(ig) / hit["slug"]
        d.mkdir(parents=True, exist_ok=True)
        f = d / ANSWERS_FILE
        old = f.read_text(encoding="utf-8") if f.exists() else (f"# Owner answers for guest {hit['slug']} (facts from the owner: "
                                                                 "tag them [Owner]; never shown as public sources)\n")
        fileio.atomic_write_text(f, old.rstrip("\n") + f"\n\n## {qid} ({when:%Y-%m-%d %H:%M}, {by})\nQ: {hit['question']}\nA: {text}\n")
    row = {"time": when.isoformat(timespec="seconds"), "id": qid, "slug": hit["slug"], "status": "answered" if text else "cleared",
           "by": by, "question": hit["question"][:300], "answer": text}
    p = guests_dir(ig) / QUESTIONS_LOG
    rows = fileio.read_rows(p) + [row]
    fileio.write_rows(p, Q_FIELDS, rows)
    return row


def answered_since_research(ig: Path, slug: str) -> bool:
    f = guests_dir(ig) / slug / ANSWERS_FILE
    r = research_for(ig, slug)
    return f.exists() and (not r or f.stat().st_mtime > r[-1].stat().st_mtime)


def intake(ig: Path, name: str, linkedin: str, company: str = "", role: str = "", record_date: str = "", notes: str = "",
           confirmed_by: str = "", inbox: Path | None = None, now: datetime | None = None) -> Path:
    """Write the guest card (and copy the owner's own files from the guest inbox). Never opens the LinkedIn URL."""
    name = " ".join((name or "").split())
    if len(name) < 2:
        raise ValueError("the guest's name is needed")
    lid = linkedin_id(linkedin)
    if record_date and not re.match(r"^\d{4}-\d{2}-\d{2}$", record_date):
        raise ValueError("record date: YYYY-MM-DD")
    base = slug = slug_of(name)
    d = guests_dir(ig)
    d.mkdir(parents=True, exist_ok=True)
    n = 2
    while (d / f"{slug}.md").exists() and card_fields(d / f"{slug}.md").get("linkedin id", lid) != lid:
        slug = f"{base}-{n}"                               # another guest with the same name: never overwrite (VERIFY_YT B17)
        n += 1
    copied = []
    if inbox and Path(inbox).is_dir():
        src = next((Path(inbox) / x for x in (slug, base) if (Path(inbox) / x).is_dir()), None)
        if src:
            dest = d / slug
            dest.mkdir(exist_ok=True)
            for f in sorted(src.iterdir()):
                if f.is_file() and not f.is_symlink() and f.suffix.lower() in OWNER_FILE_TYPES and \
                        f.stat().st_size <= MAX_OWNER_FILE_MB * 1e6 and not f.name.startswith("."):
                    shutil.copy2(f, dest / f.name)
                    copied.append(f.name)
    when = (now or fileio.utcnow().astimezone(profile.TZ)).strftime("%Y-%m-%d %H:%M")
    lines = [f"# Guest: {name}", f"Slug: {slug}", f"Name: {name}",
             f"LinkedIn: https://www.linkedin.com/in/{lid} (identifier only: never opened or scraped, YC-04)",
             f"LinkedIn id: {lid}", f"Company: {company}", f"Role: {role}", f"Recording date: {record_date}",
             f"Confirmed by: {confirmed_by or 'owner'}", f"Added: {when}", f"Owner notes: {notes}",
             "Owner files: " + (", ".join(f"inputs/guests/{slug}/{n}" for n in copied) if copied else "none"), ""]
    card = d / f"{slug}.md"
    card.write_text("\n".join(lines), encoding="utf-8")
    try:                         # the owner's input: signed in the owner journal, so an agent run at the same time never
        from smm_core import journal          # quarantines it (runner sandbox: unsigned new files in inputs/ are moved out)
        for f in [card] + [d / slug / n for n in copied]:
            journal.note(Path(ig).parent, f)
    except Exception:
        pass
    return card
