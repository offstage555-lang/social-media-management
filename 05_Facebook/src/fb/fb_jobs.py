"""Facebook job handlers for the engine runner (platform.json hook "jobs", D-27, D-34).

What only Facebook knows: its NEEDS checks (the Page token, the sender choice, new media and drafts to pack, cover
frames, Collab invites due), its secret names, the owner's to-dos (Meta-only steps, the Instagram auto-share, refused
sends), the owner's questions (a guest's Collab permission, FC-10; the auto-share confirmation), extra prompt text (the
ramp's cap, the link allowance, the Collab permissions) and the dry-run fixtures the runner writes in --fake mode
(real-format files from examples/ filled with the ACTIVE account's profile; nothing about one user is in here).
"""
from __future__ import annotations

import os
import re
from datetime import datetime
from pathlib import Path

from smm_core import fake_review, fileio, profile
from smm_core.messages import L, M  # noqa: F401  (owner-facing lines: 02_Common_Teams/messages/catalogue.json, owner_language)
from smm_core.runner import TEAM, Account, _cfg, facts, week_of  # noqa: F401  (loaded after the runner)

from fb import collab, ramp

PLATFORM_LABEL = "Facebook"
SECRET_KEYS = ["FB_PAGE_ACCESS_TOKEN"]
ENV_PREFIXES = ["FB_"]
TOKEN_MESSAGE = L("fb_jobs.token")
PROFILE_FROM_CONFIG = {"Facebook Page name": "platforms.facebook.page_name", "What the company does, in one line": "niche",
                       "Who they are (role, industry, country)": "audience_regions",
                       "90-day goal (one number: views, followers, leads or messages)": "goal_90d"}
COMPETITORS_KEY = "competitors.facebook"
EX = TEAM / "examples"
VIDEO_EXT = (".mp4", ".mov", ".m4v")
IMAGE_EXT = (".jpg", ".jpeg", ".png")
AUTOSHARE_Q = "FQ-autoshare"


def _env_has(a, *keys) -> bool:
    e = a.env()
    return all(e.get(k) for k in keys)


def sender(prof: dict) -> str:
    v = str(profile.get(prof, "platforms.facebook.sender", "postiz") or "postiz").strip().lower()
    return "api" if v == "api" else "postiz"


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
    """Media and drafts a current pack file names (a version the owner said no to, or the pack review rejected, does not
    count: it needs a rewrite)."""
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
    """Edited media (the owner's model's output, D-21) that no pack file names yet: the packaging job's input."""
    inbox = Path(_cfg(a).get("edited_inbox", "") or "")
    if not inbox.is_dir():
        return []
    named = _named(a)
    return sorted(v.name for v in inbox.iterdir() if v.is_file() and v.suffix.lower() in VIDEO_EXT + IMAGE_EXT
                  and not v.name.startswith(".") and v.name not in named and not v.stem.endswith(("_cover", "_thumb")))


def unpacked_drafts(a) -> list[str]:
    """Text, card and story drafts (scripts/FB_*_<date>_*.md of the last 7 days) that no pack file names in 'Draft:'."""
    named = _named(a)
    cut = fileio.utcnow().timestamp() - 7 * 86400
    return sorted(f"scripts/{f.name}" for f in (a.ig / "scripts").glob("FB_*.md")
                  if f.stat().st_mtime >= cut and f"scripts/{f.name}" not in named and f.name.startswith(("FB_text_", "FB_card_", "FB_story_")))


def _new_frames(a) -> bool:
    briefs = sorted((a.ig / "designs").glob("FB_covers_*.md"))
    last = briefs[-1].stat().st_mtime if briefs else 0
    return any(i.stat().st_mtime > last for i in (a.ig / "media").glob("*/INDEX.md"))


NEEDS = {
    "FB_TOKEN": (lambda a, s, n: _env_has(a, "FB_PAGE_ID", "FB_PAGE_ACCESS_TOKEN"), L("fb_jobs.token_need")),
    "FB_DATA": (lambda a, s, n: (a.ig / "data" / "FB_posts.csv").exists(), L("fb_jobs.data")),
    "POSTIZ_SENDER": (lambda a, s, n: sender(a.profile) != "api", ""),
    "API_SENDER": (lambda a, s, n: sender(a.profile) == "api", ""),
    "PACK_INPUT": (lambda a, s, n: bool(unpacked_media(a) or unpacked_drafts(a)), ""),
    "NEW_FRAMES": (lambda a, s, n: _new_frames(a), ""),
    "COLLAB_DUE": (lambda a, s, n: bool(collab.due(a.ig, n)), ""),
    "MESSENGER": (lambda a, s, n: str(profile.get(a.profile, "platforms.facebook.messenger", "on") or "on").lower() not in ("off", "no", "false"), ""),
    "REELS_7D": (lambda a, s, n: int(facts(a).get("posts_7d", 0) or 0) > 0, ""),     # named for its job (reels-performance): any
                                                                                      # post in 7 days, reels or not (V3 C-18)
}


# ---------- the owner's side ----------

def autoshare_off(acc) -> bool:
    return _cfg(acc).get("ig_autoshare_off") is True


def owner_todo(acc) -> list[str]:
    """Owner steps only Facebook or Meta can do, and sends that need him (CUE's report, To do)."""
    from fb import sender as api_sender
    out = []
    ig_on = bool(profile.get(acc.profile, "platforms.instagram.enabled", False))
    if ig_on and not autoshare_off(acc):
        out.append(M("fb_jobs.autoshare", p0=AUTOSHARE_Q, p1=acc.name))
    out += [M("fb_jobs.collab_q", p0=q["id"], p1=q["guest"], p2=q["page_id"], p3=acc.name) for q in collab.open_questions(acc.ig)][:6]
    out += [M("fb_jobs.collab_stuck", p0=x) for x in collab.stuck(acc.ig)][:4]
    out += [M("fb_jobs.api_stuck", p0=x) for x in api_sender.stuck(acc.ig)][:4]
    tok = fileio.load_json(acc.ig / "board" / "fb_token.json", {}) or {}
    if tok.get("missing_scopes"):
        out.append(M("fb_jobs.scopes", p0=", ".join(tok["missing_scopes"])))
    return out


def owner_questions(acc, now: datetime | None = None) -> list[dict]:
    """The engine hook for CUE (smm_core.questions): a guest's Collab permission (FC-10) and the auto-share check."""
    out = [{"id": q["id"], "text": M("fb_jobs.collab_text", p0=q["guest"], p1=q["page_id"]), "about": f"Collab invite ({q['post']})",
            "choices": list(YES_NO)} for q in collab.open_questions(acc.ig, now)]
    if bool(profile.get(acc.profile, "platforms.instagram.enabled", False)) and not autoshare_off(acc):
        out.append({"id": AUTOSHARE_Q, "text": M("fb_jobs.autoshare_text"), "about": "Instagram > Facebook auto-share (FD-02)",
                    "choices": list(YES_NO)})
    from fb import sender as api_sender                  # VERIFY_FB R2-H1: a lost answer with no clear lookup: he decides
    out += [{"id": h["qid"], "text": M("fb_jobs.send_held_text", p0=h["path"], p1=h["kind"]), "about": f"Facebook send ({h['path']})",
             "choices": list(api_sender.DECISIONS)} for h in api_sender.held(acc.ig)]
    return out


YES_NO = ("yes", "no")


def exact(text: str, choices) -> str:
    """V3: an owner decision is exactly one of the choices (case-insensitive, trimmed); '' = no decision (ask again).
    Never parsed from free text: "yes, if he agrees", "ok", "don't send it" or "not there" decide nothing."""
    t = (text or "").strip().lower()
    return t if t in choices else ""


def plain_yes(text: str) -> bool:
    """Only the exact word yes grants a guest's Collab (FC-10); every other text, conditional or not, grants nothing."""
    return exact(text, YES_NO) == "yes"


def answer_question(acc, qid: str, text: str = "", by: str = "owner-chat", now: datetime | None = None) -> str:
    """Record the owner's decision: exactly one word from the question's choices (yes|no; posted|resend|drop). Anything
    else raises ValueError: no decision, the question stays open (V3). Raises KeyError for an id this team does not know."""
    if os.environ.get("SMM_AGENT_RUN"):
        raise PermissionError("an agent run cannot answer the owner's questions")
    qid = qid.strip()
    if qid == AUTOSHARE_Q:
        word = exact(text, YES_NO)
        if not word:
            raise ValueError(M("questions.choose", p0=qid, p1="yes | no"))
        cfg = fileio.load_json(acc.ig / "config.json", {}) or {}
        cfg["ig_autoshare_off"] = word == "yes"
        fileio.atomic_write_json(acc.ig / "config.json", cfg)
        acc.cache.clear()
        return M("fb_jobs.autoshare_done" if cfg["ig_autoshare_off"] else "fb_jobs.autoshare_not", p0=qid)
    if qid.startswith("FQ-send-"):
        from fb import sender as api_sender
        h = next((x for x in api_sender.held(acc.ig) if x["qid"] == qid), None)
        if h is None:
            raise KeyError(qid)
        word = exact(text, api_sender.DECISIONS)
        if not word:
            raise ValueError(M("questions.choose", p0=qid, p1=" | ".join(api_sender.DECISIONS)))
        what = api_sender.owner_decides(acc.ig, h["sha256"], word, by, now)
        return M("fb_jobs.send_decided", p0=qid, p1=what, p2=h["path"])
    q = next((x for x in collab.open_questions(acc.ig, now) if x["id"] == qid), None)
    if q is None:
        raise KeyError(qid)
    word = exact(text, YES_NO)
    if not word:
        raise ValueError(M("questions.choose", p0=qid, p1="yes | no"))
    collab.record(acc.ig, q["page_id"], q["guest"], "granted" if word == "yes" else "declined", by, word, now)
    return M("fb_jobs.collab_granted" if word == "yes" else "fb_jobs.collab_declined", p0=qid, p1=q["guest"], p2=q["page_id"])


def prompt_extra(job: dict, acc) -> str:
    """Extra prompt text: the ramp's cap and the link allowance for the writer, the plan's ramp line for the manager,
    the Collab permissions for packaging."""
    jid = job.get("id")
    today = fileio.utcnow().astimezone(profile.TZ).date()
    if jid in ("packaging", "weekly-plan", "pack"):
        from fb import post_check
        used = post_check.links_used(acc.ig)
        perms = collab.permissions(acc.ig)
        granted = [f"{r['guest']} (Page {p})" for p, r in perms.items() if r.get("status") == "granted"]
        text = (f"Today's ramp: {ramp.explain(acc.ig, today)}: write at most that many feed posts for one day (stories do not "
                f"count; FD-01). Link allowance this month: {len(used)} of {post_check.links_per_month()} used (FD-05: only the "
                "episode link, only on a big post). ")
        if jid == "packaging":
            todo_m, todo_d = unpacked_media(acc), unpacked_drafts(acc)
            text += (f"Media waiting for a post file: {', '.join(todo_m[:20]) or 'none'}. Drafts waiting: {', '.join(todo_d[:10]) or 'none'} "
                     "(name each in the post's 'Draft:' header). ")
            text += ("Collab permission recorded for: " + (", ".join(granted) or "nobody yet") +
                     ". 'Guest consent: yes' and 'Collab invite: yes' only for those; otherwise 'Collab invite: no' (FC-10). ")
        return text
    return ""


# ---------- dry-run fixtures ----------

def _fill(text: str, acc, now: datetime, n: int = 1, extra: dict | None = None) -> str:
    prof = acc.profile if acc is not None else profile.current()
    full = (profile.host_full_names(prof) or [prof.get("brand_name") or "the host"])[0]
    vals = {"DATE": now.date().isoformat(), "WEEK": week_of(now), "N": str(n), "GUEST": "Guest Name", "ROLE": "Head of Partnerships",
            "COMPANY": "the company", "HOST_FULL": full, "HOST_KW_TAGS": ", ".join(profile.host_keywords(prof)),
            "HOST_HASHTAGS": " ".join(profile.host_tags(prof)), "EPISODE": "episode", "MEDIA": f"fb_{n}.mp4", "COVER": "none",
            "DRAFT": "none", "COMMENT_ID": "c1", "MESSAGE_ID": "m1", "SENDER_ID": "u1", "RECEIVED": now.isoformat(timespec="seconds"),
            "JOB": "review", **(extra or {})}
    if not profile.hosts(prof):
        text = text.replace("Talent: host + guest", "Talent: guest").replace("Talent: host\n", "Talent: none\n")
    for k, v in vals.items():
        text = text.replace("{" + k + "}", v)
    return text


def _kind_for(name: str) -> str:
    low = name.lower()
    if low.endswith(IMAGE_EXT):
        return "story" if "story" in low else "photo"
    if "story" in low:
        return "story"
    return "video" if ("full" in low or "long" in low or "episode" in low) else "reel"


EXAMPLE = {"reel": "FB-14-reel-captions/good_reel.md", "video": "FB-16-long-video/good_video.md", "text": "FB-15-text-posts/good_text.md",
           "photo": "FB-18-image-cards/good_photo.md", "story": "FB-20-stories/good_story.md"}


def fake_pack_post(n: int, week: str = "", media: str = "", kind: str | None = None, draft: str = "") -> str:
    kind = kind or (_kind_for(media) if media else "reel")
    text = (EX / EXAMPLE[kind]).read_text(encoding="utf-8")
    now = fileio.utcnow()
    return _fill(text, None, now, n, {"WEEK": week or "week", "MEDIA": media or f"fb_{n}.mp4", "DRAFT": draft or "none"})


FAKE_PLAN = (EX / "FB-10-weekly-plan" / "good.md").read_text(encoding="utf-8").replace("{WEEK}", "{week}").replace("{DATE}", "{date}") \
    .replace("{EPISODE}", "episode") if (EX / "FB-10-weekly-plan" / "good.md").exists() else "# Weekly Plan — FB-10 — {week}\n"


def _review(jid: str, date: str) -> str:
    return (f"# {jid} — {date}\nVerdict: PASS\nPREDICTED GOOD: caption line 1 carries the search phrase within 125 characters (FP-04); "
            "one honest question (FP-05).\n")


def fake_output(job: dict, acc: Account, out: Path, now: datetime) -> str:
    jid, date, week = job["id"], now.date().isoformat(), week_of(now)
    _d = re.search(r"\d{4}-\d{2}-\d{2}", Path(out).name)          # a late per-day run is for its slot's day (runner.out_patterns)
    if _d and _d.group(0) < date:
        date = _d.group(0)
    out.parent.mkdir(parents=True, exist_ok=True)
    fb = acc.ig
    if jid == "research-weekly":
        out.write_text(_fill((EX / "FB-01-weekly-research" / "good.md").read_text(encoding="utf-8"), acc, now), encoding="utf-8")
    elif jid == "keyword-monthly":
        out.write_text(_fill((EX / "FB-04-keywords" / "good.md").read_text(encoding="utf-8"), acc, now), encoding="utf-8")
    elif jid == "clips":
        out.write_text(_fill((EX / "FB-13-clip-picks" / "good.md").read_text(encoding="utf-8"), acc, now, extra={"EPISODE": out.stem}), encoding="utf-8")
    elif jid == "weekly-plan":
        plan = FAKE_PLAN.format(week=week, date=date)
        plan = re.sub(r"^Ramp: \d+ a day", f"Ramp: {ramp.cap(fb, now)} a day", plan, flags=re.M)
        out.write_text(plan, encoding="utf-8")
    elif jid in ("plan-review", "first-audit", "audit-90"):
        out.write_text(_review(jid, date) if jid == "plan-review" else
                       f"# Page audit — FB-07 — {date} (dry run)\n## Page fields\n- category, about, action button: see data/FB_page_status.json\n"
                       "## Proposals (owner steps)\n- Set the Page action button to the episode link.\n", encoding="utf-8")
    elif jid == "draft-review":
        out.write_text(fake_review.draft_review(jid, date, fake_review.outputs_of(acc, "scripts", "FB_*.md")), encoding="utf-8")
    elif jid == "scripts":
        (fb / "scripts" / f"FB_text_{date}_tip.md").write_text(_fill((EX / "FB-15-text-posts" / "good_draft.md").read_text(encoding="utf-8"), acc, now),
                                                               encoding="utf-8")
        (fb / "scripts" / f"FB_story_{date}_episode.md").write_text(_fill((EX / "FB-20-stories" / "good_plan.md").read_text(encoding="utf-8"), acc, now),
                                                                    encoding="utf-8")
    elif jid == "cover-briefs":
        out.write_text(_fill((EX / "FB-19-cover-brief" / "good.md").read_text(encoding="utf-8"), acc, now), encoding="utf-8")
    elif jid == "packaging":
        day = fb / "pack" / week / date
        day.mkdir(parents=True, exist_ok=True)
        have = list(day.glob("post_*.md"))
        feed_have = sum(1 for p in have if "Kind: story" not in p.read_text(encoding="utf-8", errors="ignore"))
        room = max(0, ramp.cap(fb, now) - feed_have)
        start = len(have)
        bad = fake_review.bad_wanted(jid) and fake_review.first_time(fb / "checks", jid)
        i = start
        for m in unpacked_media(acc):
            k = _kind_for(m)
            if k != "story":
                if room <= 0:
                    continue
                room -= 1
            i += 1
            text = fake_pack_post(i, f"{week} {date}", m, k)
            if bad and k == "reel":                 # passes post_check; the pack review rejects the stack of asks (RR-05)
                text = text.replace("Which onboarding step do your new accounts skip most?",
                                    "Like, comment, share and follow the Page. Which onboarding step do your new accounts skip most?")
            (day / f"post_{i}.md").write_text(text, encoding="utf-8")
        for d in unpacked_drafts(acc):
            if not Path(d).name.startswith("FB_text_") or room <= 0:
                continue
            room -= 1
            i += 1
            (day / f"post_{i}.md").write_text(fake_pack_post(i, f"{week} {date}", "", "text", draft=d), encoding="utf-8")
        if i == start:
            (day / f"post_{i + 1}.md").write_text(fake_pack_post(i + 1, f"{week} {date}", "", "text", draft="none"), encoding="utf-8")
    elif jid == "pack":
        from smm_core import approval
        posts = [p for p in approval.post_files(fb) if p.parent.name == date or p.parent.parent.name == week]
        out.write_text(f"# Pack review — FB-00 — {date}\n" + "\n".join(fake_review.pack_review(posts, fb / "pack", None)) + "\n", encoding="utf-8")
    elif jid in ("comments", "messenger", "crisis-check"):
        from fb import community
        srcs = community.sources(fb)
        done = community.handled_ids(fb)
        want = "dm" if jid == "messenger" else "comment"
        blocks = [f"# {'Messenger' if jid == 'messenger' else 'Comment'} drafts — {date} (dry run)"]
        if jid == "crisis-check":
            out.write_text(f"# Crisis check — {date} (dry run)\n- none\n", encoding="utf-8")
            return "DONE"
        for iid, src in [(k, v) for k, v in srcs.items() if v["source"] == want and k not in done][:40]:
            kind = "dm" if want == "dm" else "comment_reply"
            blocks.append(f"## item {iid}\nkind: {kind}\ntarget: {src['target']}\nreceived: {src.get('last_received') or src['received']}\n"
                          "label: question\ntemplate: T-01\ndraft: Thanks for the question. The episode answers it in the chapter on "
                          "onboarding; which part is hardest for your team?")
        out.write_text("\n\n".join(blocks) + "\n", encoding="utf-8")
    elif job.get("numbers") and out.exists():
        import analytics
        out.write_text(out.read_text(encoding="utf-8") + analytics.fake_sections(None, "", job["numbers"].get("receivers", [])), encoding="utf-8")
    elif jid == "workflow-build":
        for name in ("WORKFLOW.md", "MILESTONES.md", "ROADMAP.md"):
            (fb / name).write_text(f"# {name[:-3].title()} (dry run) — {date}\nRamp 3 / 6 / up to 16 a day; one full episode per episode.\n",
                                   encoding="utf-8")
    else:
        out.write_text(f"# DRY RUN — {jid} — {date}\nAgent {job.get('agent')} would run skills: {', '.join(job.get('skills', []))}.\n"
                       "No model call and no network in dry-run mode.\n", encoding="utf-8")
    return "DONE"


def fake_py(job: dict, acc: Account, now: datetime) -> str:
    jid = job["id"]
    fb = acc.ig
    if jid == "transcribe":
        inbox = Path(_cfg(acc).get("video_inbox", "") or "")
        n = 0
        for v in sorted(inbox.iterdir()) if inbox.is_dir() else []:
            if v.suffix.lower() in VIDEO_EXT and not (fb / "episodes" / v.stem / "transcript.txt").exists():
                (fb / "episodes" / v.stem).mkdir(parents=True, exist_ok=True)
                (fb / "episodes" / v.stem / "transcript.txt").write_text(
                    "[00:00:01] We were losing a third of new customers in week one.\n[00:15:42] One setting fixed it.\n", encoding="utf-8")
                n += 1
        return f"dry run: {n} fake transcript(s)"
    if jid == "collect-facts":
        (fb / "hive").mkdir(parents=True, exist_ok=True)
        (fb / "data").mkdir(parents=True, exist_ok=True)
        rows = fileio.read_rows(fb / "board" / "published_dryrun.csv")
        posts = fileio.read_rows(fb / "data" / "FB_posts.csv")
        have = {r["post_id"] for r in posts}
        for i, r in enumerate(rows):
            pid = "fake_" + r.get("sha256", "")[:10]
            if pid in have or not r.get("scheduled_at"):
                continue
            posts.append({"post_id": pid, "created_time": r["scheduled_at"], "kind": "reel", "length_s": "38", "permalink": "", "snapshot": "D1",
                          "views": str(400 + 25 * i), "unique_views": "", "engagements": "12", "video_view_time_s": "900", "comments": "2",
                          "shares": "3", "reactions": "7", "pulled_at": now.isoformat(timespec="seconds")})
        fileio.write_rows(fb / "data" / "FB_posts.csv", ["post_id", "created_time", "kind", "length_s", "permalink", "snapshot", "views",
                                                         "unique_views", "engagements", "video_view_time_s", "comments", "shares", "reactions",
                                                         "pulled_at"], posts)
        f = facts(acc)
        f.update(followers=f.get("followers", 40), posts_7d=len(rows), _updated=now.isoformat() + " (dry run)")
        fileio.atomic_write_json(fb / "hive" / "facts.json", f)
        return "dry run: fixture facts and post numbers"
    if jid in ("api-publish", "collab-invite", "community-collect", "community-send", "token-check"):
        return f"dry run: {jid} would call the Graph API (nothing sent)"
    if jid == "cover-frames":
        return "dry run: frames would be taken with ffmpeg"
    return "dry run (no API call)"
