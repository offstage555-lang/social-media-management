"""YouTube job handlers for the engine runner (platform.json hook "jobs", D-27).

What only YouTube knows: its NEEDS checks (owner OAuth, sender choice, guest pipeline, YouTube numbers), its secret
names and the dry-run fixtures the runner writes in `--fake` mode (real-format files that pass this team's checkers,
built from examples/ and the ACTIVE account's profile: host names, brand; nothing about one user is in here).
"""
from __future__ import annotations

import os
import re
from datetime import datetime
from pathlib import Path

from smm_core import fake_review, fileio, profile
from smm_core.messages import L, M  # noqa: F401  (owner-facing lines: 02_Common_Teams/messages/catalogue.json, owner_language)
from smm_core.runner import TEAM, Account, _cfg, facts, week_of  # noqa: F401  (loaded after the runner)

from yt import guest, uploads

PLATFORM_LABEL = "YouTube"
SECRET_KEYS = ["YT_CLIENT_SECRET", "YT_REFRESH_TOKEN", "YOUTUBE_API_KEY"]
ENV_PREFIXES = ["YT_", "YOUTUBE_", "GOOGLE_OAUTH_"]
TOKEN_MESSAGE = L("yt_jobs.token")
PROFILE_FROM_CONFIG = {"90-day goal (one number: watch hours, subscribers, leads or guest requests)": "goal_90d", "YouTube channel name": "platforms.youtube.channel_name", "YouTube handle": "platforms.youtube.handle",
                       "What the company does, in one line": "niche", "Who they are (role, industry, country)": "audience_regions"}
COMPETITORS_KEY = "competitors.youtube"
EX = TEAM / "examples"


def _env_has(a, *keys) -> bool:
    e = a.env()
    return all(e.get(k) for k in keys)


def _sender(a) -> str:
    return uploads.sender(a.profile)


def _episode_due(a) -> bool:
    return int(facts(a).get("episodes_due", 0) or 0) > 0


NEEDS = {
    "YT_OAUTH": (lambda a, s, n: _env_has(a, "YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"),
                 L("yt_jobs.oauth")),
    "YT_DATA": (lambda a, s, n: (a.ig / "data" / "YT_videos.csv").exists(),
                L("yt_jobs.data")),
    "POSTIZ_SENDER": (lambda a, s, n: _sender(a) != "api", ""),
    "API_SENDER": (lambda a, s, n: _sender(a) == "api", ""),
    "EXTRAS_DUE": (lambda a, s, n: uploads.extras_due(a.ig), ""),
    "NEW_GUEST": (lambda a, s, n: bool(guest.new_guests(a.ig)), ""),
    "INTERVIEW_TODO": (lambda a, s, n: bool(guest.interviews_todo(a.ig)), ""),
    "INTERVIEW_UNREVIEWED": (lambda a, s, n: bool(guest.reviews_todo(a.ig)), ""),
    "NEW_FRAMES": (lambda a, s, n: any((d / "INDEX.md").exists() and not (a.ig / "designs" / f"YT_thumbs_done_{d.name}").exists()
                                       for d in (a.ig / "media").glob("*") if d.is_dir()) or bool(_cfg(a).get("edited_inbox")), ""),
    "NEW_YT_COMMENTS": (lambda a, s, n: any(r.get("status") == "new" for r in fileio.read_rows(a.ig / "community" / "yt_comments_new.csv")), ""),
    "NEW_EDITED_MEDIA": (lambda a, s, n: bool(unpacked_media(a)), ""),
    "EPISODE_DUE": (lambda a, s, n: _episode_due(a), ""),
    "SHORTS_7D": (lambda a, s, n: int(facts(a).get("shorts_7d", 0) or 0) > 0, ""),
}


VIDEO_EXT = (".mp4", ".mov", ".m4v")


def unpacked_media(a) -> list[str]:
    """Edited videos (the owner's model's output, D-21) that no upload pack file names yet: the packaging job's input.
    A pack the owner said no to (its latest decision, this exact version), or that the pack review rejected, does not
    count: the video needs a rewrite (E2E 29 Dec 2026: after a REJECT or his no the long episode was never packaged again)."""
    inbox = Path(_cfg(a).get("edited_inbox", "") or "")
    if not inbox.is_dir():
        return []
    from smm_core import approval, checker
    last: dict = {}
    for r in approval.rows(a.ig):
        if r.get("kind") == "post":
            last[r.get("sha256", "")] = r.get("decision", "")
    rmap = approval.review_map(a.ig)
    newest: dict = {}                                  # only the newest pack file of a video counts (an older one is superseded)
    for f in list((a.ig / "pack").glob("*/post_*.md")) + list((a.ig / "pack").glob("*/*/post_*.md")):
        m = checker.field(f.read_text(encoding="utf-8", errors="ignore"), "Media").strip()
        if m and (m not in newest or (f.stat().st_mtime, str(f)) > (newest[m].stat().st_mtime, str(newest[m]))):
            newest[m] = f
    named = set()
    for m, f in newest.items():
        if last.get(approval.file_hash(f)) == "no":
            continue                                   # the owner said no to this version: the writer rewrites it
        if approval._review_for(rmap, f.relative_to(a.ig / "pack").as_posix(), f.stat().st_mtime) == "fail":
            continue                                   # the YT Manager's pack review rejected it: the redo needs this video
        named.add(m)
    return sorted(v.name for v in inbox.iterdir() if v.is_file() and v.suffix.lower() in VIDEO_EXT and not v.name.startswith(".") and v.name not in named)


def thumb_steps(acc, now: datetime | None = None) -> int:
    """Each thumbnail brief (designs/YT_thumbs_*.md, YT-24) is an OWNER step: he makes the thumbnail in Studio's "Get
    suggestions" / "Ask something" from the brief's prompt and rechecks both faces. Listed once in board/owner_steps.md."""
    import re
    n = 0
    now = now or fileio.utcnow().astimezone(profile.TZ)
    for f in sorted((acc.ig / "designs").glob("YT_thumbs_*.md"))[-6:]:
        text = f.read_text(encoding="utf-8", errors="ignore")
        if "Studio step (owner)" not in text:
            continue
        video = (re.search(r"^Video:\s*(.+)$", text, re.M) or [None, "the episode"])[1].strip()
        uploads._owner_step(acc.ig, f"thumb:{video}", f"Thumbnail for {video}",                   # one step per video
                            [f"thumbnail in Studio > Thumbnail > Get suggestions / Ask something with the prompt in designs/{f.name} "
                             "(real faces from the frames it names; recheck both faces before saving)"], now)
        n += 1
    return n


def owner_todo(acc) -> list[str]:
    """Owner steps only Studio can do (board/owner_steps.md) and guest scripts that failed review twice: for CUE's
    the report's To do (the shared change asks the runner's report to call this hook)."""
    out = []
    thumb_steps(acc)
    p = acc.ig / "board" / uploads.OWNER_STEPS
    if p.exists():
        out += [ln[6:].strip() for ln in p.read_text(encoding="utf-8").splitlines() if ln.startswith("- [ ] ")][:8]
    out += [f"interview script for {g} failed the review after one rewrite: decide with the YT Manager" for g in guest.escalations(acc.ig)]
    out += guest_questions(acc)
    out += uploads.upload_problems(acc.ig)
    return out


def guest_questions(acc, now: datetime | None = None) -> list[str]:
    """The guest research's "Missing info" (D-30: asked, never guessed) as questions for the owner, each with its own id,
    until he answers or clears it (smm.cue done <id> [answer]) or the recording day has passed."""
    today = (now or fileio.utcnow()).astimezone(profile.TZ).date().isoformat()
    return [M("yt_jobs.guest_question", p0=q["id"], p1=q["slug"], p2=q["question"], p3=acc.name)
            for q in guest.open_questions(acc.ig, today)[:12]]


def owner_questions(acc, now: datetime | None = None) -> list[dict]:
    """The engine hook for CUE (smm_core.questions): this team's open owner questions [{id, text, about}]."""
    today = (now or fileio.utcnow()).astimezone(profile.TZ).date().isoformat()
    out = [{"id": q["id"], "text": q["question"], "about": f"guest {q['slug']} (research {q['research']})"}
           for q in guest.open_questions(acc.ig, today)]
    out += [{"id": h["qid"], "text": M("yt_jobs.send_held_text", p0=h["path"]), "about": f"YouTube upload ({h['path']})",
             "choices": list(uploads.LOST_DECISIONS)} for h in uploads.held(acc.ig)]      # V3 H-YT: exact words only
    out += [{"id": h["qid"], "text": M("yt_jobs.retry_text", p0=h["path"], p1=uploads.MAX_TRIES, p2="API upload refused"),
             "about": f"YouTube upload ({h['path']})", "choices": list(uploads.RETRY_DECISIONS)} for h in uploads.gave_up(acc.ig, now)]
    return out


def answer_question(acc, qid: str, text: str = "", by: str = "owner-chat", now: datetime | None = None) -> str:
    """The engine hook: record the owner's answer (or clear the question). Raises KeyError for an id this team does not
    know. An answer reruns the guest research and then the interview script (owner files changed)."""
    if os.environ.get("SMM_AGENT_RUN") or os.environ.get("HIVE_AGENT_RUN"):
        raise PermissionError("an agent run cannot answer the owner's questions")      # V3 R4-L2
    if qid.strip().startswith("YQ-retry-"):
        h = next((x for x in uploads.gave_up(acc.ig, now) if x["qid"] == qid.strip()), None)
        if h is None:
            raise KeyError(qid)
        what = uploads.owner_retry(acc.ig, h["sha256"], text, by, now)
        return M("yt_jobs.send_decided", p0=qid, p1=what, p2=h["path"])
    if qid.strip().startswith("YQ-send-"):
        h = next((x for x in uploads.held(acc.ig) if x["qid"] == qid.strip()), None)
        if h is None:
            raise KeyError(qid)
        what = uploads.owner_decides(acc.ig, h["sha256"], text, by, now)       # ValueError unless exactly one word
        return M("yt_jobs.send_decided", p0=qid, p1=what, p2=h["path"])
    row = guest.answer(acc.ig, qid, text, by, now)
    if row["status"] == "answered":
        return M("yt_jobs.q_answered", p0=qid, p1=row["slug"], p2=guest.ANSWERS_FILE)
    return M("yt_jobs.q_cleared", p0=qid, p1=row["slug"])


def prompt_extra(job: dict, acc) -> str:
    """Extra prompt text for a job (engine hook): the guests whose research reruns because the owner answered."""
    if job.get("id") != "guest-research":
        return ""
    slugs = [s for s in guest.new_guests(acc.ig) if guest.answered_since_research(acc.ig, s)]
    if not slugs:
        return ""
    files = ", ".join(f"accounts/{acc.name}/{acc.platform.data_dir}/inputs/guests/{s}/{guest.ANSWERS_FILE}" for s in slugs)
    return (f"The owner answered earlier Missing info questions ({files}). Redo the research for {', '.join(slugs)} with these "
            "answers as facts from the owner (tag them [Owner], never as a public source) and drop the answered questions "
            "from ## Missing info. ")


# ---------- dry-run fixtures ----------

def _fill(text: str, acc, now: datetime, n: int = 1, slug: str = "guest-name", extra: dict | None = None) -> str:
    prof = acc.profile
    hosts = profile.hosts(prof)
    full = (profile.host_full_names(prof) or [prof.get("brand_name") or acc.name])[0]
    card = guest.cards(acc.ig)
    gname, gf = "Guest Name", {}
    for c in card:
        if c.stem == slug:
            gf = guest.card_fields(c)
            gname = gf.get("name") or gname
    vals = {"DATE": now.date().isoformat(), "WEEK": week_of(now), "N": str(n), "SLUG": slug, "GUEST": gname,
            "ROLE": gf.get("role") or "Head of Partnerships", "PREV_ROLE": "sales", "COMPANY": gf.get("company") or "the company",
            "TOPIC": "customer onboarding", "LINKEDIN_ID": gf.get("linkedin id") or "guest-id", "RECORD_DATE": gf.get("recording date") or now.date().isoformat(),
            "HOST_FULL": full, "HOST_KW_TAGS": ", ".join(profile.host_keywords(prof)), "HOST_HASHTAGS": " ".join(profile.host_tags(prof)),
            "TOPIC_TAG": "#Onboarding", "BRAND": prof.get("brand_name") or acc.name, "EPISODE": "episode", "MEDIA": f"yt_{n}.mp4",
            "COVER": f"yt_{n}_thumb.jpg", "COMMENT_ID": "c1", "VIDEO_ID": "v1", "JOB": "review", **(extra or {})}
    if not hosts:
        text = text.replace("Talent: host + guest", "Talent: guest")
    for k, v in vals.items():
        text = text.replace("{" + k + "}", v)
    return text


def fake_pack_post(n: int, week: str = "", media: str = "", short: bool | None = None) -> str:
    """Fixture upload n (the week in the title: each week's file is a new version, a new sha256). media: the edited
    file it is for (a name with 'short' in it is a Short; a long video's thumbnail is <stem>_thumb.png)."""
    short = (n != 1) if short is None else short
    text = (EX / "YT-26-upload-pack" / ("good_short.md" if short else "good_long.md")).read_text(encoding="utf-8")
    prof = profile.current()
    full = (profile.host_full_names(prof) or [prof.get("brand_name") or "the host"])[0]
    med = media or f"yt_{n}.mp4"
    vals = {"WEEK": week or "week", "N": str(n), "GUEST": "Guest Name", "ROLE": "Head of Partnerships", "HOST_FULL": full,
            "HOST_KW_TAGS": ", ".join(profile.host_keywords(prof)), "HOST_HASHTAGS": " ".join(profile.host_tags(prof)),
            "TOPIC_TAG": "#Onboarding", "EPISODE": "episode", "MEDIA": med, "COVER": Path(med).stem + "_thumb.png"}
    if not profile.hosts(prof):
        text = text.replace("Talent: host + guest", "Talent: guest")
    for k, v in vals.items():
        text = text.replace("{" + k + "}", v)
    return text


FAKE_PLAN = (EX / "YT-19-weekly-plan" / "good.md").read_text(encoding="utf-8").replace("{WEEK}", "{week}").replace("{DATE}", "{date}") \
    .replace("{EPISODE}", "episode") if (EX / "YT-19-weekly-plan" / "good.md").exists() else "# Weekly Plan — YT-19 — {week}\n"


def _review(jid: str, date: str) -> str:
    return (f"# {jid} — {date}\nVerdict: PASS\nPREDICTED GOOD: the hook names the number in the first 10 seconds (HK-08); "
            "a retention beat every 4 minutes (YP-12).\n")


def fake_output(job: dict, acc: Account, out: Path, now: datetime) -> str:
    jid, date, week = job["id"], now.date().isoformat(), week_of(now)
    _d = re.search(r"\d{4}-\d{2}-\d{2}", Path(out).name)          # a late per-day run is for its slot's day (runner.out_patterns)
    if _d and _d.group(0) < date:
        date = _d.group(0)
    out.parent.mkdir(parents=True, exist_ok=True)
    ig = acc.ig
    if jid == "research-weekly":
        out.write_text(_fill((EX / "YT-01-weekly-research" / "good.md").read_text(encoding="utf-8"), acc, now), encoding="utf-8")
    elif jid == "keyword-monthly":
        out.write_text("# Keywords — YT-04 — " + date + "\n\n## Keywords\n| Keyword | Intent | Source | Use |\n| --- | --- | --- | --- |\n"
                       + "".join(f"| kw {i} | how-to | search suggest | title |\n" for i in range(1, 7))
                       + "\n## Sources\n- https://example.com/suggest\n", encoding="utf-8")
    elif jid == "guest-research":
        slug = guest.new_guests(ig)[0]
        p = ig / "research" / f"YT_guest_{date}_{slug}.md"
        p.write_text(_fill((EX / "YT-08-guest-research" / "good.md").read_text(encoding="utf-8"), acc, now, slug=slug), encoding="utf-8")
    elif jid == "interview-script":
        slug = guest.interviews_todo(ig)[0]
        (ig / "scripts" / guest.script_name(ig, slug, date)).write_text(
            _fill((EX / "YT-09-interview-script" / "good.md").read_text(encoding="utf-8"), acc, now, slug=slug), encoding="utf-8")
        (ig / "scripts" / f"YT_record_{date}_{slug}.md").write_text(
            _fill((EX / "YT-10-host-prep" / "good.md").read_text(encoding="utf-8"), acc, now, slug=slug), encoding="utf-8")
    elif jid == "interview-review":                     # the dry-run reviewer can FAIL (smm_core.fake_review)
        slug = guest.reviews_todo(ig)[0]
        verdict = os.environ.get("SMM_FAKE_INTERVIEW_VERDICT", "")
        body = (_review(jid, date) if verdict == "PASS" else
                fake_review.draft_review(jid, date, guest.scripts_for(ig, slug)[-1:]) if not verdict else
                (f"# {jid} — {date}\nVerdict: FAIL\n- Fix: the cold open runs long (HK-08); move Q6's answer to 0:00 (YT-09).\n"))
        (ig / "checks" / f"YT_interview_review_{date}_{slug}.md").write_text(body, encoding="utf-8")
    elif jid == "clips":
        ep = out.stem
        out.write_text(_fill((EX / "YT-22-moment-finder" / "good.md").read_text(encoding="utf-8"), acc, now, extra={"EPISODE": ep}), encoding="utf-8")
    elif jid == "weekly-plan":
        out.write_text(FAKE_PLAN.format(week=week, date=date), encoding="utf-8")
    elif jid == "plan-review":
        out.write_text(_review(jid, date), encoding="utf-8")
    elif jid == "draft-review":                          # the dry-run reviewer can FAIL (smm_core.fake_review)
        out.write_text(fake_review.draft_review(jid, date, fake_review.outputs_of(acc, "scripts", "YT_short_*.md")), encoding="utf-8")
    elif jid == "scripts":
        short = _fill((EX / "YT-23-shorts-scripts" / "good.md").read_text(encoding="utf-8"), acc, now)
        if fake_review.bad_wanted(jid) and fake_review.first_time(ig / "checks", jid):   # script_check passes it
            short = short.replace("\n\n## On-screen text", "\n[host] Like, comment, share and subscribe for part two!\n\n## On-screen text", 1)
        (ig / "scripts" / f"YT_short_{date}_one-setting.md").write_text(short, encoding="utf-8")
        (ig / "scripts" / f"YT_community_{date}_poll.md").write_text(
            _fill((EX / "YT-31-community-posts" / "good.md").read_text(encoding="utf-8"), acc, now), encoding="utf-8")
    elif jid == "packaging":
        day = ig / "pack" / week / date
        day.mkdir(parents=True, exist_ok=True)
        todo = unpacked_media(acc) or [f"yt_{i}.mp4" for i in range(1, max(1, min(16, int(os.environ.get("SMM_FAKE_POSTS_PER_DAY") or 2))) + 1)]
        start = len(list(day.glob("post_*.md")))
        bad = fake_review.bad_wanted(jid) and fake_review.first_time(ig / "checks", jid)   # post_check passes it
        for i, m in enumerate(todo, start + 1):
            low = m.lower()
            short = ("short" in low) if ("short" in low or "long" in low) else None
            text = fake_pack_post(i, f"{week} {date}", m, short=short)
            if bad:                                      # the title opens with the guest's name (RR-07: only a checker WARN)
                text = re.sub(r"^## Title\n", "## Title\nGuest Name on ", text, count=1, flags=re.M)
            (day / f"post_{i}.md").write_text(text, encoding="utf-8")
    elif jid == "pack":                                  # the dry-run manager review can REJECT (smm_core.fake_review)
        from smm_core import approval
        from smm_core import checker
        posts, newest = [p for p in approval.post_files(ig) if p.parent.name == date or p.parent.parent.name == week], {}
        for p in posts:                                  # a rewritten upload supersedes the older file of the same video
            m = checker.field(p.read_text(encoding="utf-8", errors="ignore"), "Media").strip() or p.name
            if m not in newest or (p.stat().st_mtime, str(p)) > (newest[m].stat().st_mtime, str(newest[m])):
                newest[m] = p
        posts = sorted(newest.values())
        out.write_text(f"# Pack review — YT-00 — {date}\n" + "\n".join(fake_review.pack_review(posts, ig / "pack", None)) + "\n",
                       encoding="utf-8")
    elif jid == "thumbnails":
        out.write_text(_fill((EX / "YT-24-thumbnail-brief" / "good.md").read_text(encoding="utf-8"), acc, now), encoding="utf-8")
    elif jid == "comments":
        rows = [r for r in fileio.read_rows(ig / "community" / "yt_comments_new.csv") if r.get("status") == "new"]
        blocks = [f"# Comment drafts — {date} (dry run)"]
        for r in rows[:20]:
            blocks.append(f"## item {r['comment_id']}\nvideo: {r.get('video_id', '')}\nlabel: question\n"
                          "draft: Good question. The episode answers it in the chapter on onboarding; which part is hardest for you?")
        out.write_text("\n\n".join(blocks) + "\n", encoding="utf-8")
    elif job.get("numbers") and out.exists():
        import analytics
        out.write_text(out.read_text(encoding="utf-8") + analytics.fake_sections(None, "", job["numbers"].get("receivers", [])), encoding="utf-8")
    elif jid == "workflow-build":
        for name in ("WORKFLOW.md", "MILESTONES.md", "ROADMAP.md"):
            (ig / name).write_text(f"# {name[:-3].title()} (dry run) — {date}\nOne long interview a week, Shorts from it, account time.\n", encoding="utf-8")
    elif jid == "channel-seo":
        out.write_text(f"# Channel SEO — YT-28 — {date}\n## About\nWhat the channel is, for whom, how often.\n## Channel keywords\n- keyword one\n", encoding="utf-8")
    else:
        out.write_text(f"# DRY RUN — {jid} — {date}\nAgent {job.get('agent')} would run skills: {', '.join(job.get('skills', []))}.\n"
                       "No model call and no network in dry-run mode.\n", encoding="utf-8")
    return "DONE"


def fake_py(job: dict, acc: Account, now: datetime) -> str:
    jid = job["id"]
    ig = acc.ig
    if jid == "transcribe":
        inbox = Path(_cfg(acc).get("video_inbox", "") or "")
        n = 0
        for v in sorted(inbox.iterdir()) if inbox.is_dir() else []:
            if v.suffix.lower() in (".mp4", ".mov", ".m4v") and not (ig / "episodes" / v.stem / "transcript.txt").exists():
                (ig / "episodes" / v.stem).mkdir(parents=True, exist_ok=True)
                (ig / "episodes" / v.stem / "transcript.txt").write_text(
                    "[00:00:01] We were losing a third of new customers in week one.\n[00:15:42] One setting fixed it.\n", encoding="utf-8")
                n += 1
        return f"dry run: {n} fake transcript(s)"
    if jid == "collect-facts":
        (ig / "hive").mkdir(parents=True, exist_ok=True)
        f = facts(acc)
        f.update({"followers": f.get("followers", 40), "_updated": now.isoformat() + " (dry run)"})
        fileio.atomic_write_json(ig / "hive" / "facts.json", f)
        d = ig / "data"
        d.mkdir(parents=True, exist_ok=True)
        if not (d / "YT_videos.csv").exists():
            (d / "YT_videos.csv").write_text("video_id,title,kind,published_at,duration_s,privacy\nfake1,Fixture episode,long,2026-12-01T13:00:00Z,3600,public\n",
                                             encoding="utf-8")
            (d / "YT_metrics.csv").write_text("video_id,snapshot,age_days,views,engaged_views,impressions,ctr_pct,avg_view_s,avg_view_pct,likes,comments,"
                                              "shares,subs_gained,watch_min,pulled_at\nfake1,D7,7,420,380,5100,4.2,610,17.1,22,5,3,6,4270,fixture\n",
                                              encoding="utf-8")
        return "dry run: fixture facts and metrics"
    if jid in ("api-upload", "upload-extras"):
        return f"dry run: {jid} would call the YouTube Data API (nothing sent)"
    if jid == "thumb-frames":
        return "dry run: frames would be taken with ffmpeg"
    return "dry run (no API call)"

