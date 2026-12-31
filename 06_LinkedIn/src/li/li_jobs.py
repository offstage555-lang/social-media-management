"""LinkedIn job handlers for the engine runner (platform.json hook "jobs", D-27, D-37).

What only LinkedIn knows: its NEEDS checks (the two tokens, the three routes, new media and drafts to pack, the owner's
hand-in, the newsletter week), its secret names, the owner's to-dos (LinkedIn-only steps, posts and replies he publishes
by hand, guest tags by hand, held sends, the daily list of posts the host should comment on), the owner's questions
(the host's own yes, a guest's tag permission, a held send, a by-hand post), extra prompt text (the cadence, the authors,
the guests who agreed) and the dry-run fixtures the runner writes in --fake mode (real-format files from examples/ filled
with the ACTIVE account's profile; nothing about one user is in here).
"""
from __future__ import annotations

import os
import re
from datetime import date, datetime, timedelta
from pathlib import Path

from smm_core import fake_review, fileio, profile
from smm_core.messages import L, M  # noqa: F401  (owner-facing lines: 02_Common_Teams/messages/catalogue.json, owner_language)
from smm_core.runner import TEAM, Account, _cfg, facts, week_of  # noqa: F401  (loaded after the runner)

from li import cadence, hand, permissions

PLATFORM_LABEL = "LinkedIn"
SECRET_KEYS = ["LI_MEMBER_TOKEN", "LI_ORG_TOKEN", "LINKEDIN_CLIENT_SECRET"]
ENV_PREFIXES = ["LI_", "LINKEDIN_"]
TOKEN_MESSAGE = L("li_jobs.token")
PROFILE_FROM_CONFIG = {"LinkedIn company Page name": "platforms.linkedin.company_page", "What the company does, in one line": "niche",
                       "Who they are (role, industry, country)": "audience_regions",
                       "90-day goal (one number: views, followers, leads or messages)": "goal_90d"}
COMPETITORS_KEY = "competitors.linkedin"
EX = TEAM / "examples"
VIDEO_EXT = (".mp4",)
IMAGE_EXT = (".jpg", ".jpeg", ".png", ".gif")
DOC_EXT = (".pdf",)
DRAFT_PREFIXES = ("LI_text_", "LI_doc_", "LI_page_", "LI_poll_", "LI_newsletter_")


def _env_has(a, *keys) -> bool:
    e = a.env()
    return all(e.get(k) for k in keys)


def _setting(prof: dict, key: str, default: str, allowed: tuple) -> str:
    v = str(profile.get(prof, f"platforms.linkedin.{key}", default) or default).strip().lower()
    return v if v in allowed else default


def routes(prof: dict) -> set[str]:
    """Every sender this account may use (post_check.route decides per post)."""
    r = {_setting(prof, "sender", "postiz", ("postiz", "api"))}
    if cadence.page_on():
        r.add(_setting(prof, "page_sender", "postiz", ("postiz", "api", "hand")))
    r.add("api" if _setting(prof, "polls", "hand", ("api", "hand")) == "api" else "hand")
    r.add("hand")                                     # the newsletter is always by hand (LF-06)
    return r


def _newest_packs(a) -> dict:
    from smm_core import approval, checker
    newest: dict = {}
    for f in approval.post_files(a.ig):
        text = f.read_text(encoding="utf-8", errors="ignore")
        for key in ("Media", "Draft"):
            for m in [x.strip() for x in checker.field(text, key).split(",") if x.strip() and x.strip().lower() not in ("none", "-")]:
                if m not in newest or (f.stat().st_mtime, str(f)) > (newest[m].stat().st_mtime, str(newest[m])):
                    newest[m] = f
    return newest


def _named(a) -> set:
    from smm_core import approval
    last = {r.get("sha256", ""): r.get("decision", "") for r in approval.rows(a.ig) if r.get("kind") == "post"}
    rmap = approval.review_map(a.ig)
    out = set()
    for m, f in _newest_packs(a).items():
        if last.get(approval.file_hash(f)) == "no":
            continue
        if approval._review_for(rmap, f.relative_to(a.ig / "pack").as_posix(), f.stat().st_mtime) == "fail":
            continue
        out.add(m)
    return out


def unpacked_media(a) -> list[str]:
    inbox = Path(_cfg(a).get("edited_inbox", "") or "")
    if not inbox.is_dir():
        return []
    named = _named(a)
    return sorted(v.name for v in inbox.iterdir() if v.is_file() and v.suffix.lower() in VIDEO_EXT + IMAGE_EXT + DOC_EXT
                  and not v.name.startswith(".") and v.name not in named and not v.stem.endswith(("_cover", "_thumb")))


def _draft_made(f: Path) -> float:
    """When a draft was made: the date in its name (LI_newsletter_<YYYY-MM-DD>_...) when it has one, else its mtime
    (round 6: a copied or restored folder resets mtimes, which hid a fortnight's newsletter edition as 'too old')."""
    m = re.search(r"_(\d{4}-\d{2}-\d{2})(?:_|\.)", f.name)
    if m:
        try:
            t = datetime.combine(date.fromisoformat(m.group(1)), datetime.min.time(), profile.TZ).timestamp()
            if t <= fileio.utcnow().timestamp():          # a date in the future is never trusted
                return t
        except ValueError:
            pass
    return f.stat().st_mtime


def unpacked_drafts(a) -> list[str]:
    named = _named(a)
    cut = fileio.utcnow().timestamp() - 7 * 86400
    return sorted(f"scripts/{f.name}" for f in (a.ig / "scripts").glob("LI_*.md")
                  if _draft_made(f) >= cut and f"scripts/{f.name}" not in named and f.name.startswith(DRAFT_PREFIXES))


def _new_frames(a) -> bool:
    briefs = sorted((a.ig / "designs").glob("LI_covers_*.md"))
    last = briefs[-1].stat().st_mtime if briefs else 0
    return any(i.stat().st_mtime > last for i in (a.ig / "media").glob("*/INDEX.md"))


def handin_inbox(a) -> Path:
    v = _cfg(a).get("handin_inbox") or ""
    return Path(v) if v else a.ig / "inputs" / "handin"


def _new_handin(a) -> bool:
    d = handin_inbox(a)
    if not d.is_dir():
        return False
    seen = {r.get("sha256") for r in fileio.read_rows(a.ig / "community" / "handin_seen.csv")}
    from smm_core import approval
    return any(f.suffix.lower() == ".csv" and approval.file_hash(f) not in seen for f in d.iterdir() if f.is_file())


def _newsletter_week(a, n, s=None) -> bool:
    """Sunday before a newsletter Monday, or that Monday itself (a late draft still makes Tuesday); once per edition:
    not again on Monday when Sunday's draft is done (V3 L1-M2: the job has no input file, so 'skip if unchanged'
    skipped every edition after the first)."""
    d = n.astimezone(profile.TZ).date()
    last = fileio.parse_time((((s or {}).get("jobs") or {}).get("newsletter") or {}).get("last_ok") or "")
    if last is not None and (n - last) < timedelta(days=3):
        return False
    if d.weekday() == 0:
        return cadence.newsletter_day(a.ig, d)
    nxt = d + timedelta(days=(7 - d.weekday()) % 7 or 7)
    return cadence.newsletter_day(a.ig, nxt)


NEEDS = {
    "LI_MEMBER": (lambda a, s, n: _env_has(a, "LI_MEMBER_TOKEN", "LI_MEMBER_URN"), ""),
    "LI_ORG": (lambda a, s, n: _env_has(a, "LI_ORG_TOKEN", "LI_ORG_URN"), ""),
    "LI_ANY_TOKEN": (lambda a, s, n: _env_has(a, "LI_MEMBER_TOKEN") or _env_has(a, "LI_ORG_TOKEN"), ""),
    "LI_DATA": (lambda a, s, n: (a.ig / "data" / "LI_posts.csv").exists(), L("li_jobs.data")),
    "POSTIZ_SENDER": (lambda a, s, n: "postiz" in routes(a.profile), ""),
    "API_SENDER": (lambda a, s, n: "api" in routes(a.profile), ""),
    "HAND_ROUTE": (lambda a, s, n: True, ""),
    "PACK_INPUT": (lambda a, s, n: bool((unpacked_media(a) or unpacked_drafts(a)) and authors_free(a, n)), ""),
    "NEW_FRAMES": (lambda a, s, n: _new_frames(a), ""),
    "HANDIN": (lambda a, s, n: _new_handin(a), ""),
    "NEWSLETTER_WEEK": (lambda a, s, n: _newsletter_week(a, n, s), ""),
}


# ---------- the owner's side ----------

def _today(acc) -> str:
    return fileio.utcnow().astimezone(profile.TZ).date().isoformat()


def owner_todo(acc) -> list[str]:
    """Owner steps only LinkedIn can do, and posts or replies he publishes himself (CUE's report, To do)."""
    from li import community, sender
    li = acc.ig
    out = []
    for h in hand.waiting(li)[:6]:
        out.append(M("li_jobs.hand_post", p0=h["qid"], p1=h["author"].upper(), p2=h["kind"], p3=h["scheduled_at"][:16], p4=h["path"]))
    for r in community.by_hand(li)[:6]:
        out.append(M("li_jobs.hand_reply", p0=r.get("item", "")[:60]))
    out += [M("li_jobs.api_stuck", p0=x) for x in sender.stuck(li)][:4]
    out += gate_lines(acc)[:6]
    for g in permissions.pending_guests(li)[:4]:
        out.append(M("li_jobs.guest_q", p0=permissions.guest_qid(g), p1=g, p2=acc.name))
    if permissions.host_approves() == "host":
        if not permissions.pin_set(li):
            out.append(M("li_jobs.pin_first", p0=acc.name))
        if permissions.locked(li):
            out.append(M("li_jobs.pin_locked", p0=permissions.LOCK_TRIES))
    kp = permissions.key_problem(li)
    if kp:
        out.append(M("li_jobs.host_key_problem", p0=kp, p1=acc.name))
    bad = permissions.bad_host_rows(li)
    if bad:                                           # a host 'yes' written without his PIN: never counted; said, and logged once
        out.append(M("li_jobs.host_row_forged", p0=len(bad), p1=", ".join(sorted({r.get("path", "")[-40:] for r in bad}))[:200]))
        seen = {r.get("note", "") for r in permissions.pin_events(li) if r.get("event") == "unsigned_row"}
        for r in bad:
            note = f"{r.get('time', '')} {r.get('sha256', '')[:12]}"
            if note not in seen:
                permissions._event(li, "unsigned_row", "check", note)
                from smm_core import registry
                registry.log(li / "board" / "errors.csv", "li-host-yes", "unsigned_host_yes",
                             f"a host yes row for {r.get('path', '')} has no valid PIN signature: not counted", 1)
    rs = permissions.last_reset(li)
    if rs and (fileio.parse_time(rs.get("time", "")) or fileio.utcnow()) > fileio.utcnow() - timedelta(days=14):
        out.append(M("li_jobs.pin_reset", p0=rs["time"][:10]))
    for r in permissions.recent_changes(li):            # round 2 A-LOW: every set / change in the last 14 days is told
        if r.get("event") != "reset":
            out.append(M("li_jobs.pin_changed", p0=r.get("time", "")[:16].replace("T", " "), p1=r.get("event", "")))
    cut = fileio.utcnow() - timedelta(days=1)
    nf = sum(1 for r in fileio.read_rows(li / community.FOREIGN) if (fileio.parse_time(r.get("time", "")) or cut) > cut)
    if nf:
        out.append(M("li_jobs.foreign_comments", p0=nf))
    nm = newsletter_missed(li)
    if nm:
        out.append(nm)
    eng = li / "community" / f"LI_engage_{_today(acc)}.md"
    if eng.exists():
        out.append(M("li_jobs.engage", p0=f"community/{eng.name}"))
    if cadence.page_on() and not _env_has(acc, "LI_ORG_TOKEN"):
        out.append(M("li_jobs.cma"))
    tok = fileio.load_json(li / "board" / "li_token.json", {}) or {}
    for who in ("host", "page"):
        miss = (tok.get(who) or {}).get("missing_scopes") or []
        if miss:
            out.append(M("li_jobs.scopes", p0=who.upper(), p1=", ".join(miss)))
    return out


def newsletter_missed(li: Path, now: datetime | None = None) -> str:
    """Round 6 (B R5-M1): the cycle's Monday/Tuesday passed with no edition given: said (the edition moves to the next
    free weekday of the same cycle, never doubled)."""
    from li import post_check
    d = (now or fileio.utcnow()).astimezone(profile.TZ).date()
    if not cadence.newsletter_on() or not cadence.host_on() or d < cadence.start(li, d):
        return ""
    m, end = cadence.nl_cycle_days(li, d)
    if d <= m + timedelta(days=1) or m < cadence.start(li, d) - timedelta(days=6):
        return ""
    dry = (li / "board" / "published_dryrun.csv").exists()
    if any(m <= x <= end for x in post_check.newsletter_given(li, dry)):
        return ""
    return M("li_jobs.newsletter_missed", p0=f"{m.isoformat()}/{(m + timedelta(days=1)).isoformat()}", p1=end.isoformat())


def gate_lines(acc, now: datetime | None = None) -> list[str]:
    """CUE's To do: every approved post that waits on a second yes (the host's own yes, fresh or expired; a guest's
    permission), so a gated post is never stuck silently (V3 LI-1)."""
    from smm_core import approval
    from li import post_check
    li = acc.ig
    out = []
    for row in approval.approved(li, "post", now):
        try:
            text = (li / row["path"]).read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        gate = post_check.send_gate(li, text, row["sha256"], now)
        if not gate:
            continue
        st = permissions.host_state(li, row["sha256"], now) if "LQ-host-" in gate else ""
        key = {"expired": "li_jobs.gate_host_expired", "no": "li_jobs.gate_host_no"}.get(st, "li_jobs.gate_wait")
        out.append(M(key, p0=row["path"], p1=gate, p2=acc.name))
    return out


def owner_questions(acc, now: datetime | None = None) -> list[dict]:
    """CUE's questions (smm_core.questions), each a DECISION with exact words: the host's own yes for a HOST post or reply
    (LQ-host), a guest's tag permission (LQ-guest), a held API send (LQ-send), a by-hand post (LQ-hand)."""
    from smm_core import approval
    from li import sender
    li = acc.ig
    out = []
    if permissions.host_approves() == "host":
        for row in approval.approved(li, "post", now) + approval.approved(li, "reply", now):
            sha = row["sha256"]
            if permissions.host_answered(li, sha, now):
                continue
            expired = permissions.host_state(li, sha, now) == "expired"
            f = li / row["path"].partition("#")[0]
            try:
                t = f.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            if row["kind"] == "post" and not re.search(r"^Author:\s*HOST\s*$", t, re.M | re.I):
                continue
            if row["kind"] == "reply" and not re.search(r"^\s*author\s*:\s*host\s*$", t, re.M | re.I):
                continue
            out.append({"id": f"LQ-host-{sha[:8]}", "text": M("li_jobs.host_text_again" if expired else "li_jobs.host_text", p0=row["path"],
                                                              p1=f"LQ-host-{sha[:8]}", p2=acc.name),
                        "about": f"HOST {row['kind']} ({row['path']})", "choices": list(YES_NO), "sha256": sha})
    for g in permissions.pending_guests(li):
        out.append({"id": permissions.guest_qid(g), "text": M("li_jobs.guest_text", p0=g), "about": f"guest tag ({g})", "choices": list(YES_NO)})
    for name, oid in permissions.pending_orgs(li):
        out.append({"id": permissions.org_qid(oid), "text": M("li_jobs.org_text", p0=name, p1=oid), "about": f"Page mention ({name}, {oid})",
                    "choices": list(YES_NO)})
    out += [{"id": h["qid"], "text": M("li_jobs.send_held_text", p0=h["path"], p1=h["author"].upper()), "about": f"LinkedIn send ({h['path']})",
             "choices": list(sender.DECISIONS)} for h in sender.held(li)]
    out += [{"id": h["qid"], "text": M("li_jobs.hand_text", p0=h["author"].upper(), p1=h["kind"], p2=h["scheduled_at"][:16], p3=h["path"]),
             "about": f"by hand ({h['path']})", "choices": list(hand.DECISIONS)} for h in hand.waiting(li)]
    return out


YES_NO = ("yes", "no")


def exact(text: str, choices) -> str:
    """V3: an owner decision is exactly one of the choices (case-insensitive, trimmed); '' = no decision (ask again)."""
    t = (text or "").strip().lower()
    return t if t in choices else ""


def host_answer(acc, qid: str, text: str, pin: str, now: datetime | None = None) -> str:
    """The host's own answer to LQ-host-<sha8> with his PIN (tools/li_host_yes.py; V3 LI-L2). Exact yes|no only."""
    from smm_core import approval
    li = acc.ig
    q = next((x for x in owner_questions(acc, now) if x["id"] == qid.strip() and x["id"].startswith("LQ-host-")), None)
    if q is None:
        raise KeyError(qid)
    word = exact(text, YES_NO)
    if not word:
        raise ValueError(M("questions.choose", p0=qid, p1="yes | no"))
    row = next((r for r in approval.approved(li, "post", now) + approval.approved(li, "reply", now)
                if r["sha256"] == q.get("sha256")), None)          # the full hash, never an 8-character prefix (L2-5)
    if row is None:
        raise KeyError(qid)
    reset = permissions.reset_since_last_answer(li)
    permissions.record_host_pin(li, row["sha256"], row["path"], word, pin, now)
    note = (M("li_jobs.pin_reset", p0=reset["time"][:10]) + " ") if reset else ""   # the host sees a reset at his next answer
    return note + M("li_jobs.host_done" if word == "yes" else "li_jobs.host_not", p0=q["id"], p1=row["path"])


def answer_question(acc, qid: str, text: str = "", by: str = "owner-chat", now: datetime | None = None) -> str:
    if os.environ.get("SMM_AGENT_RUN"):
        raise PermissionError("an agent run cannot answer the owner's questions")
    from li import sender
    li = acc.ig
    qid = qid.strip()
    if qid.startswith("LQ-host-"):
        q = next((x for x in owner_questions(acc, now) if x["id"] == qid), None)
        if q is None:
            raise KeyError(qid)
        # V3 LI-L2: the host is not the owner, so the owner's chat (any --by) can never answer for him
        raise ValueError(M("li_jobs.host_own_path", p0=qid, p1=acc.name))
    if qid.startswith("LQ-guest-"):
        g = next((x for x in permissions.pending_guests(li) if permissions.guest_qid(x) == qid), None)
        if g is None:
            raise KeyError(qid)
        word = exact(text, YES_NO)
        if not word:
            raise ValueError(M("questions.choose", p0=qid, p1="yes | no"))
        permissions.record_guest(li, g, "granted" if word == "yes" else "declined", by, word, now)
        return M("li_jobs.guest_granted" if word == "yes" else "li_jobs.guest_declined", p0=qid, p1=g)
    if qid.startswith("LQ-org-"):
        o = next(((n, i) for n, i in permissions.pending_orgs(li) if permissions.org_qid(i) == qid), None)
        if o is None:
            raise KeyError(qid)
        word = exact(text, YES_NO)
        if not word:
            raise ValueError(M("questions.choose", p0=qid, p1="yes | no"))
        permissions.record_guest(li, permissions.org_key(o[1]), "granted" if word == "yes" else "declined", by, word, now)
        return M("li_jobs.org_granted" if word == "yes" else "li_jobs.org_declined", p0=qid, p1=o[0])
    if qid.startswith("LQ-send-"):
        h = next((x for x in sender.held(li) if x["qid"] == qid), None)
        if h is None:
            raise KeyError(qid)
        word = exact(text, sender.DECISIONS)
        if not word:
            raise ValueError(M("questions.choose", p0=qid, p1=" | ".join(sender.DECISIONS)))
        return M("li_jobs.send_decided", p0=qid, p1=sender.owner_decides(li, h["sha256"], word, by, now), p2=h["path"])
    if qid.startswith("LQ-hand-"):
        h = next((x for x in hand.waiting(li) if x["qid"] == qid), None)
        if h is None:
            raise KeyError(qid)
        word = exact(text, hand.DECISIONS)
        if not word:
            raise ValueError(M("questions.choose", p0=qid, p1=" | ".join(hand.DECISIONS)))
        return M("li_jobs.hand_decided", p0=qid, p1=hand.owner_decides(li, h["sha256"], word, by, now), p2=h["path"])
    raise KeyError(qid)


def prompt_extra(job: dict, acc) -> str:
    """Extra prompt text: the week's cadence and the authors for the planner and the writer, the guests who agreed for
    packaging, the peer list for the daily comment list."""
    jid = job.get("id")
    today = fileio.utcnow().astimezone(profile.TZ).date()
    prof = acc.profile
    if jid in ("packaging", "weekly-plan", "pack", "scripts"):
        granted = [r["guest"] for r in permissions.guests(acc.ig).values() if r.get("status") == "granted"]
        text = (f"This week's cadence: {cadence.explain(acc.ig, today)}. Every item names 'Author: HOST' or 'Author: PAGE' (LD-01). "
                f"Senders: host posts {_setting(prof, 'sender', 'postiz', ('postiz', 'api'))}, Page posts "
                f"{_setting(prof, 'page_sender', 'postiz', ('postiz', 'api', 'hand'))}, polls {_setting(prof, 'polls', 'hand', ('api', 'hand'))}, "
                "newsletter by hand. ")
        if permissions.host_approves() == "host":
            text += "The host is not the owner: every HOST item also needs the host's own yes (LD-03). "
        text += ("Guests who agreed to be tagged: " + (", ".join(granted) or "nobody yet") +
                 ". 'Guest consent: yes' and a guest Page mention only for those; otherwise 'Guest consent: pending' (LC-10). ")
        if jid == "packaging":
            text += (f"Media waiting for a post file: {', '.join(unpacked_media(acc)[:20]) or 'none'}. Drafts waiting: "
                     f"{', '.join(unpacked_drafts(acc)[:10]) or 'none'} (name each in the post's 'Draft:' header). ")
        return text
    if jid == "engagement-plan":
        peers = profile.get(prof, "competitors.linkedin", []) or []
        return ("Peer voices and Pages from the profile (names only; never open or fetch linkedin.com): "
                + (", ".join(str(x) for x in peers[:10]) or "none yet (ask the owner through CUE, LI-05)") + ". ")
    return ""


# ---------- dry-run fixtures ----------

def _fill(text: str, acc, now: datetime, n: int = 1, extra: dict | None = None) -> str:
    prof = acc.profile if acc is not None else profile.current()
    full = (profile.host_full_names(prof) or [prof.get("brand_name") or "the host"])[0]
    page = str(profile.get(prof, "platforms.linkedin.company_page", "") or prof.get("brand_name") or "the Page")
    vals = {"DATE": now.date().isoformat(), "WEEK": week_of(now), "N": str(n), "GUEST": "Guest Name", "ROLE": "Head of Partnerships",
            "COMPANY": "the company", "HOST_FULL": full, "HOST_KW_TAGS": ", ".join(profile.host_keywords(prof)),
            "HOST_HASHTAGS": " ".join(profile.host_tags(prof)), "EPISODE": "episode", "MEDIA": "none", "DRAFT": "none",
            "PAGE": page, "COMMENT_ID": "urn:li:comment:(urn:li:activity:1,1)", "POST_URN": "urn:li:share:1",
            "RECEIVED": now.isoformat(timespec="seconds"), "JOB": "review", "AUTHOR": "HOST", **(extra or {})}
    for k, v in vals.items():
        text = text.replace("{" + k + "}", v)
    return text


EXAMPLE = {"text": "LI-14-host-text-posts/good_text.md", "document": "LI-15-document-carousels/good_doc.md",
           "video": "LI-16-video-posts/good_video.md", "page": "LI-17-page-posts/good_page.md", "poll": "LI-19-polls/good_poll.md",
           "newsletter": "LI-18-newsletter/good_newsletter.md"}


def _kind_for(name: str) -> str:
    low = name.lower()
    if low.endswith(DOC_EXT):
        return "document"
    if low.endswith(IMAGE_EXT):
        return "page"
    return "video"


def fake_pack_post(n: int, week: str = "", media: str = "", kind: str | None = None, draft: str = "") -> str:
    kind = kind or (_kind_for(media) if media else "text")
    text = (EX / EXAMPLE[kind]).read_text(encoding="utf-8")
    return _fill(text, None, fileio.utcnow(), n, {"WEEK": week or "week", "MEDIA": media or "none", "DRAFT": draft or "none"})


FAKE_PLAN = (EX / "LI-10-weekly-plan" / "good.md").read_text(encoding="utf-8").replace("{WEEK}", "{week}").replace("{DATE}", "{date}") \
    .replace("{EPISODE}", "episode") \
    if (EX / "LI-10-weekly-plan" / "good.md").exists() else "# Weekly Plan — LI-10 — {week}\n"


def _review(jid: str, date: str) -> str:
    return (f"# {jid} — {date}\nVerdict: PASS\nPREDICTED GOOD: line 1 is the claim with a number (LP-03); one specific question at "
            "the end (LP-06).\n")


def _pack_day(f: Path):
    """The day of a pack file from its folder (pack/<week>/<YYYY-MM-DD>/post_n.md), or None."""
    try:
        return date.fromisoformat(f.parent.name)
    except ValueError:
        return None


def _author_free(li: Path, author: str, now: datetime) -> bool:
    """This author has more FREE cadence days in the next 3 days than posts still waiting to go (LD-02): packaging writes
    at most what the cadence can send while the owner's yes (48 h) is valid. A cadence day already holding one of the
    author's posts (handed over or sent) is not free (21-day L4 run: one HOST and one PAGE post were packed every day
    against 3 a week each, so half of the approved posts and the host's PIN yeses expired unsent and were asked again)."""
    from smm_core import approval, modes
    d = now.astimezone(profile.TZ).date()
    cadence_days = [d + timedelta(days=i) for i in range(0, 3) if cadence.day_cap(li, d + timedelta(days=i), author)]
    if not cadence_days:
        return False
    rx = re.compile(rf"^Author:\s*{author}\s*$", re.M | re.I)
    gone, used_days = set(), set()
    for n in ("published.csv", "published_dryrun.csv"):
        for r in fileio.read_rows(li / "board" / n):
            if not modes.taken(r, dry=True):
                continue
            gone.add(r.get("sha256", ""))
            f = li / str(r.get("path", "")).partition("#")[0]
            when = fileio.parse_time(r.get("scheduled_at", "") or "")
            try:
                mine = f.is_file() and rx.search(f.read_text(encoding="utf-8", errors="ignore"))
            except OSError:
                mine = False
            if mine and when:
                used_days.add(when.astimezone(profile.TZ).date())
    free = [x for x in cadence_days if x not in used_days]
    waiting = 0
    for f in approval.post_files(li):
        made = _pack_day(f) or datetime.fromtimestamp(f.stat().st_mtime, profile.TZ).date()   # the pack's own day first
        if made < d - timedelta(days=2) or approval.file_hash(f) in gone:
            continue
        t = f.read_text(encoding="utf-8", errors="ignore")
        if rx.search(t) and not re.search(r"^Kind:\s*newsletter", t, re.M | re.I):
            waiting += 1
    return len(free) > waiting


def authors_free(a, now: datetime) -> list[str]:
    out = []
    if cadence.host_on() and _author_free(a.ig, "host", now):
        out.append("host")
    if cadence.page_on() and _author_free(a.ig, "page", now):
        out.append("page")
    if any(Path(x).name.startswith("LI_newsletter_") for x in unpacked_drafts(a)):
        out.append("newsletter")
    return out


def fake_output(job: dict, acc: Account, out: Path, now: datetime) -> str:
    jid, date, week = job["id"], now.date().isoformat(), week_of(now)
    _d = re.search(r"\d{4}-\d{2}-\d{2}", Path(out).name)          # a late per-day run is for its slot's day (runner.out_patterns)
    if _d and _d.group(0) < date:
        date = _d.group(0)
    out.parent.mkdir(parents=True, exist_ok=True)
    li = acc.ig
    ex = {"research-weekly": "LI-01-weekly-research/good.md", "keyword-monthly": "LI-04-keywords/good.md",
          "cover-briefs": "LI-22-cover-brief/good.md", "engagement-plan": "LI-27-engagement-plan/good.md"}
    if jid in ex:
        out.write_text(_fill((EX / ex[jid]).read_text(encoding="utf-8"), acc, now), encoding="utf-8")
    elif jid == "clips":
        out.write_text(_fill((EX / "LI-13-clip-picks" / "good.md").read_text(encoding="utf-8"), acc, now, extra={"EPISODE": out.stem}), encoding="utf-8")
    elif jid == "weekly-plan":
        out.write_text(FAKE_PLAN.format(week=week, date=date), encoding="utf-8")
    elif jid in ("plan-review", "first-audit", "audit-90"):
        out.write_text(_review(jid, date) if jid == "plan-review" else
                       f"# Profile and Page audit — LI-07 — {date} (dry run)\n## Host profile\n- headline names the audience and the topic\n"
                       "## Page\n- tagline, about, call to action\n## Proposals (owner steps)\n- Put the episode link in the host's Featured section.\n",
                       encoding="utf-8")
    elif jid == "draft-review":
        out.write_text(fake_review.draft_review(jid, date, fake_review.outputs_of(acc, "scripts", "LI_*.md")), encoding="utf-8")
    elif jid == "scripts":
        (li / "scripts" / f"LI_text_{date}_lesson.md").write_text(_fill((EX / "LI-14-host-text-posts" / "good_draft.md").read_text(encoding="utf-8"), acc, now),
                                                                  encoding="utf-8")
    elif jid == "newsletter":
        (li / "scripts" / f"LI_newsletter_{date}_edition.md").write_text(
            _fill((EX / "LI-18-newsletter" / "good_draft.md").read_text(encoding="utf-8"), acc, now), encoding="utf-8")
    elif jid == "packaging":
        day = li / "pack" / week / date
        day.mkdir(parents=True, exist_ok=True)
        i = len(list(day.glob("post_*.md")))
        start = i
        media = unpacked_media(acc)
        drafts = unpacked_drafts(acc)
        if cadence.host_on() and _author_free(li, "host", now):
            m = next((x for x in media if _kind_for(x) == "video"), "")
            d = next((x for x in drafts if Path(x).name.startswith("LI_text_")), "")
            i += 1
            (day / f"post_{i}.md").write_text(fake_pack_post(i, f"{week} {date}", m, "video" if m else "text", draft=d), encoding="utf-8")
        if cadence.page_on() and _author_free(li, "page", now):
            i += 1
            (day / f"post_{i}.md").write_text(fake_pack_post(i, f"{week} {date}", "", "page"), encoding="utf-8")
        nl = next((x for x in drafts if Path(x).name.startswith("LI_newsletter_")), "")
        if nl:
            i += 1
            (day / f"post_{i}.md").write_text(fake_pack_post(i, f"{week} {date}", "", "newsletter", draft=nl), encoding="utf-8")
        if i == start:
            out.parent.mkdir(parents=True, exist_ok=True)
    elif jid == "pack":
        from smm_core import approval
        posts = [p for p in approval.post_files(li) if p.parent.name == date or p.parent.parent.name == week]
        out.write_text(f"# Pack review — LI-00 — {date}\n" + "\n".join(fake_review.pack_review(posts, li / "pack", None)) + "\n", encoding="utf-8")
    elif jid in ("comments", "crisis-check"):
        from li import community
        if jid == "crisis-check":
            out.write_text(f"# Crisis check — {date} (dry run)\n- none\n", encoding="utf-8")
            return "DONE"
        srcs = community.sources(li)
        done = community.handled_ids(li)
        blocks = [f"# Comment drafts — {date} (dry run)"]
        for iid, src in [(k, v) for k, v in srcs.items() if k not in done][:40]:
            kind = "comment_reply" if str(src["target"]).startswith("urn:li:comment:") else "hand_reply"
            blocks.append(f"## item {iid}\nkind: {kind}\nauthor: {src.get('author', 'page').upper()}\ntarget: {src['target']}\n"
                          f"received: {src['received']}\nlabel: question\ntemplate: T-01\ndraft: Good question on onboarding. "
                          "The guest spent ten minutes on exactly that step in the episode; which part slows your team most?")
        out.write_text("\n\n".join(blocks) + "\n", encoding="utf-8")
    elif job.get("numbers") and out.exists():
        import analytics
        out.write_text(out.read_text(encoding="utf-8") + analytics.fake_sections(None, "", job["numbers"].get("receivers", [])), encoding="utf-8")
    elif jid == "workflow-build":
        for name in ("WORKFLOW.md", "MILESTONES.md", "ROADMAP.md"):
            (li / name).write_text(f"# {name[:-3].title()} (dry run) — {date}\nHost 3 then 4 a week, Page 3 a week, newsletter every 2 weeks.\n",
                                   encoding="utf-8")
    else:
        out.write_text(f"# DRY RUN — {jid} — {date}\nAgent {job.get('agent')} would run skills: {', '.join(job.get('skills', []))}.\n"
                       "No model call and no network in dry-run mode.\n", encoding="utf-8")
    return "DONE"


def fake_py(job: dict, acc: Account, now: datetime) -> str:
    jid = job["id"]
    li = acc.ig
    if jid == "transcribe":
        inbox = Path(_cfg(acc).get("video_inbox", "") or "")
        n = 0
        for v in sorted(inbox.iterdir()) if inbox.is_dir() else []:
            if v.suffix.lower() in (".mp4", ".mov", ".m4v") and not (li / "episodes" / v.stem / "transcript.txt").exists():
                (li / "episodes" / v.stem).mkdir(parents=True, exist_ok=True)
                (li / "episodes" / v.stem / "transcript.txt").write_text(
                    "[00:00:01] We were losing a third of new customers in week one.\n[00:15:42] One setting fixed it.\n", encoding="utf-8")
                n += 1
        return f"dry run: {n} fake transcript(s)"
    if jid == "collect-facts":
        (li / "hive").mkdir(parents=True, exist_ok=True)
        (li / "data").mkdir(parents=True, exist_ok=True)
        rows = fileio.read_rows(li / "board" / "published_dryrun.csv")
        posts = fileio.read_rows(li / "data" / "LI_posts.csv")
        have = {r["post_id"] for r in posts}
        for i, r in enumerate(rows):
            pid = "fake_" + r.get("sha256", "")[:10]
            if pid in have or not r.get("scheduled_at"):
                continue
            posts.append({"post_id": pid, "author": "host", "kind": "text", "created": r["scheduled_at"], "source": "dry-run",
                          "impressions": str(800 + 40 * i), "members_reached": str(500 + 30 * i), "reactions": "21", "comments": "6",
                          "reshares": "2", "saves": "5", "sends": "3", "link_clicks": "", "followers_gained": "2", "profile_views": "9",
                          "pulled_at": now.isoformat(timespec="seconds")})
        from analytics import POST_FIELDS
        fileio.write_rows(li / "data" / "LI_posts.csv", POST_FIELDS, posts)
        f = facts(acc)
        f.update(followers=f.get("followers", 40), posts_7d=len(rows), _updated=now.isoformat() + " (dry run)")
        fileio.atomic_write_json(li / "hive" / "facts.json", f)
        return "dry run: fixture facts and post numbers"
    if jid in ("hand-due", "api-publish"):                   # the real routing and guards, with no network (dry)
        from smm_core import niche
        if jid == "hand-due":
            notes = hand.due(acc.root, acc.name, niche.active_id(), now, dry=True)
        else:
            from li import sender
            notes = sender.send_due(acc.root, acc.name, niche.active_id(), now, dry=True)
        return f"dry run: {jid}: " + ("; ".join(notes)[:300] or "nothing due")
    if jid in ("community-collect", "community-send", "token-check", "handin-import"):
        return f"dry run: {jid} would call the LinkedIn API or read the hand-in (nothing sent)"
    if jid == "cover-frames":
        return "dry run: frames would be taken with ffmpeg"
    return "dry run (no API call)"
