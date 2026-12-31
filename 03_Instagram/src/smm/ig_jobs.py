"""Instagram job handlers for the engine runner (platform.json hook "jobs", D-27).

The engine's runner is platform-free; what only Instagram knows lives here: its NEEDS checks (Meta token, Instagram
numbers, reels at 72 h, carousels), its secret names, and the dry-run fixtures (fake pack posts, plan, reports,
metrics) the runner writes in `--fake` mode. Another platform gives its own module with the same names
(02_Common_Teams/platform_template; missing = smm_core.null_hooks.jobs)."""
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from smm_core.messages import L, M  # noqa: F401  (owner-facing lines: 02_Common_Teams/messages/catalogue.json)
from smm_core import fake_review, fileio
from smm_core.platforms import hook
from smm_core.runner import TEAM, Account, _cfg, _tzl, facts, week_of  # noqa: F401  (loaded after the runner)

community = hook("community")

PLATFORM_LABEL = "Instagram"
SECRET_KEYS = ["IG_ACCESS_TOKEN", "FACEBOOK_APP_SECRET"]
ENV_PREFIXES = ["IG_", "INSTAGRAM_", "FACEBOOK_"]
TOKEN_MESSAGE = L("ig_jobs.token")
# PROFILE.md (R) labels that onboarding answers in config.json (never asked twice, D-27)
PROFILE_FROM_CONFIG = {"90-day goal (one number, e.g. 1,000 followers or 30 leads)": "goal_90d", "Instagram handle": "platforms.instagram.handle", "Account type, Business or Creator": "platforms.instagram.account_type",
                       "What the company does, in one line": "niche", "Who they are (role, industry, country)": "audience_regions"}
COMPETITORS_KEY = "competitors.instagram"

NEEDS = {
    "IG_TOKEN": (lambda a, s, n: bool(a.env().get("IG_USER_ID") and a.env().get("IG_ACCESS_TOKEN")),
                 L("ig_jobs.14c0f61a")),
    "DATA": (lambda a, s, n: (a.ig / "data" / "IG_metrics.csv").exists(), L("ig_jobs.c78692b4")),
    "S72": (lambda a, s, n: int(facts(a).get("new_reels_s72", 0) or 0) > 0, ""),
    "CAROUSEL_7D": (lambda a, s, n: int(facts(a).get("carousels_s7", facts(a).get("posts_7d", 0)) or 0) > 0, ""),

}


def fake_pack_post(n: int, week: str = "") -> str:
    """Fixture post n of a week. The week goes into the title so each week's post is a new version (new sha256): the
    ledger keys decisions by sha256, so identical files in two weeks would share one yes and one Postiz send."""
    text = (TEAM / "tests" / "fixtures" / "good_post.md").read_text(encoding="utf-8").replace(
        "Media: week-one.mp4", f"Media: post_{n}.mp4").replace("week-one_cover.jpg", f"post_{n}_cover.jpg")
    if not week:
        return text
    text = text.replace("# Reel: why operators lose players in week one", f"# Reel: why operators lose players in week one ({week} #{n})", 1)
    head, sep, rest = text.partition("## Caption\n")          # each fixture post its own caption (real captions differ)
    return head + sep + f"Post {n} of {week.strip()}. " + rest if sep else text


def _with_host_names(text: str) -> str:
    """The fixture post carries the ACTIVE profile's host name keyword and hashtags, as the caption writer must
    (PLAYBOOK §6a, D-25): the dry-run manager review rejects a post without them (smm_core.fake_review)."""
    from smm_core import checker, profile
    prof = profile.current()
    full = profile.host_full_names(prof)
    if not full or not checker.host_appears(text):
        return text
    text = text.replace("Our guest explains the one fix his team uses.", f"Our guest tells {full[0]} the one fix his team uses.", 1)
    tags = " ".join(checker.name_tags())
    import re
    return re.sub(r"^(## Hashtags\n)(.*)$", lambda m: f"{m.group(1)}{m.group(2)} {tags}".rstrip(), text, count=1, flags=re.M) if tags else text


FAKE_PLAN = """# Weekly Plan — IG-19 — {week}
Goal this week: 40 new followers
| Slot | Format | Topic | Source (research/question) | Angle (IG-20) | Owner to-do |
| --- | --- | --- | --- | --- | --- |
| 1 | reel | why banks close licensed operators | research/IG_research_{date}.md | insider | record hook |
| 2 | reel | the week-one retention gap | research/IG_research_{date}.md | number | none |
| 3 | reel | three KYC checks | research/IG_research_{date}.md | mistake | none |
| 4 | carousel | payments glossary | research/IG_research_{date}.md | proof | none |
## Last week's verdicts
| Reel | Verdict | Drop point (s) | Why | Fix | Rule IDs |
| none yet | TOO EARLY | - | no posts | - | - |
## Example to copy / to avoid per slot
Slot 1: GOOD EX-001, BAD EX-002. Slot 2: GOOD EX-003, BAD EX-004. Slot 3: GOOD EX-005, BAD EX-006. Slot 4: GOOD EX-007, BAD EX-008.
Experiment: hook archetype insider vs number on slots 1 and 2, judged by shares per reach at 72 h, Friday
## Owner to-dos
Record slot 1 by Wednesday 20:00
## Counter-point / risk
Research is from Monday; news rounds since then may change slot 2.
"""


def fake_output(job: dict, acc: Account, out: Path, now: datetime) -> str:
    """Dry-run fixtures. Real-format files (they pass the checkers) for the jobs whose output drives the chain."""
    ex = TEAM / "examples"
    out.parent.mkdir(parents=True, exist_ok=True)
    jid, date, week = job["id"], now.date().isoformat(), week_of(now)
    _d = re.search(r"\d{4}-\d{2}-\d{2}", Path(out).name)          # a late per-day run is for its slot's day (runner.out_patterns)
    if _d and _d.group(0) < date:
        date = _d.group(0)
    if jid == "scripts":
        shutil.copy(ex / "IG-22-script-writer" / "good_reel.md", out)
        if fake_review.bad_wanted(jid) and fake_review.first_time(acc.ig / "checks", jid):     # passes script_check, the review rejects it
            good = '"Licensed, yet the bank closed your account."'
            out.write_text(out.read_text(encoding="utf-8").replace(f"| HOOK | {good}", '| HOOK | "So, hi everyone, quick one about bank accounts."'),
                           encoding="utf-8")
        import script_check
        script_check.write_brief_for(out, out.parent / f"IG_record_{date}_{script_check.slug_of(out)}.md", date)
    elif jid == "draft-review":                                 # the dry-run reviewer can FAIL (smm_core.fake_review)
        import script_check
        scripts = [f for f in fake_review.outputs_of(acc, "scripts", "IG_*.md") if not f.name.startswith("IG_record_")]
        out.write_text(fake_review.draft_review(jid, date, scripts, lambda f, t: script_check.check(t, acc.name, str(acc.root))[1]),
                       encoding="utf-8")
    elif jid == "research-weekly":                                # the real format (passes research_check), like the other teams
        out.write_text((ex / "IG-01-trend-scout" / "good.md").read_text(encoding="utf-8").replace("2026-12-21", date), encoding="utf-8")
    elif jid == "plan-review":
        out.write_text(f"# {jid} — {date}\nVerdict: PASS\nPREDICTED GOOD: hook names the topic by 0:02 (HK-06); payoff at 55% (RR-68).\n", encoding="utf-8")
    elif jid == "weekly-plan":
        out.write_text(FAKE_PLAN.format(week=week, date=date), encoding="utf-8")
    elif jid == "captions":
        day = acc.ig / "pack" / week / date                      # the day's batch (D-23)
        day.mkdir(parents=True, exist_ok=True)
        bad = fake_review.bad_wanted(jid) and fake_review.first_time(acc.ig / "checks", jid)   # passes pack_check, the review rejects it
        for n in range(1, max(1, min(17, int(os.environ.get("SMM_FAKE_POSTS_PER_DAY") or 2))) + 1):   # volume tests: up to 17 a day
            text = _with_host_names(fake_pack_post(n, f"{week} {date}"))
            if bad:
                text = text.replace("## Caption\n", "## Caption\n" + fake_review.BAD_OPENER, 1)
            (day / f"post_{n}.md").write_text(text, encoding="utf-8")
    elif jid == "pack":                                         # the dry-run manager review can REJECT (smm_core.fake_review)
        import verdict_check
        from smm_core.runner import niche_of
        lines = fake_review.pack_review(verdict_check.pack_posts(acc.ig), acc.ig / "pack", niche_of(acc))
        out.write_text(f"# Pack review — IG-00 — {date}\n" + "\n".join(lines) + "\n", encoding="utf-8")
    elif jid in ("comments", "dms", "crisis-check"):
        src = "comments_new.csv" if jid != "dms" else "dms_new.csv"
        done = community.handled_ids(acc.ig)
        blocks = [f"# {jid} drafts — {date} (dry run)"]
        p = acc.ig / "community" / src
        rows = fileio.read_rows(p)
        for r in rows:
            iid = r.get("comment_id") or r.get("message_id")
            if iid in done:
                continue
            crisis = bool(community.CRISIS.search(r.get("text", "")))
            if (jid == "crisis-check") != crisis:
                continue
            if jid == "dms":
                blocks.append(f"## item {iid}\nkind: dm\ntarget: {r['from_id']}\nreceived: {r['received_at']}\nlabel: question\n"
                              "template: T-03\ndraft: Thanks for writing to us. The full episode answers this; which part do you want first?")
            elif crisis:
                blocks.append(f"## item {iid}\nkind: comment_reply\ntarget: {iid}\nreceived: {r['timestamp']}\nlabel: sensitive\ntemplate:\ndraft:\nflag: P1")
            else:
                blocks.append(f"## item {iid}\nkind: comment_reply\ntarget: {iid}\nreceived: {r['timestamp']}\nlabel: question\n"
                              "template: T-01\ndraft: Good question. We cover it in the full episode; what is your biggest blocker today?")
        out.write_text("\n\n".join(blocks) + "\n", encoding="utf-8")
    elif job.get("numbers") and out.exists():
        import analytics
        text = out.read_text(encoding="utf-8")
        out.write_text(text + analytics.fake_sections(None, text, job["numbers"].get("receivers", [])), encoding="utf-8")
    elif jid == "workflow-build":
        for name in ("WORKFLOW.md", "MILESTONES.md", "ROADMAP.md"):
            (acc.ig / name).write_text(f"# {name[:-3].title()} (dry run) — {date}\n3 reels + 1 carousel a week, evenings {_tzl()}.\n", encoding="utf-8")
    else:
        out.write_text(f"# DRY RUN — {jid} — {date}\n"
                       f"Agent {job.get('agent')} would run skills: {', '.join(job.get('skills', []))}.\n"
                       "No model call and no network in dry-run mode.\n", encoding="utf-8")
    return "DONE"


def fake_py(job: dict, acc: Account, now: datetime) -> str:
    jid = job["id"]
    if jid == "transcribe":
        inbox = Path(_cfg(acc).get("video_inbox", ""))
        n = 0
        for v in sorted(inbox.iterdir()) if inbox.is_dir() else []:
            if v.suffix.lower() in (".mp4", ".mov", ".m4v") and not (acc.ig / "episodes" / v.stem / "transcript.txt").exists():
                (acc.ig / "episodes" / v.stem).mkdir(parents=True, exist_ok=True)
                (acc.ig / "episodes" / v.stem / "transcript.txt").write_text(
                    "[00:00:01] Licensed operator, and the bank still closed the account.\n[00:00:06] Here are the three checks banks run.\n", encoding="utf-8")
                n += 1
        return f"dry run: {n} fake transcript(s)"
    if jid == "collect-facts":
        (acc.ig / "hive").mkdir(parents=True, exist_ok=True)
        f = facts(acc)
        f.update({"followers": f.get("followers", 50), "posts_7d": f.get("posts_7d", 0), "_updated": now.isoformat() + " (dry run)"})
        (acc.ig / "hive" / "facts.json").write_text(json.dumps(f, indent=1), encoding="utf-8")
        m = acc.ig / "data" / "IG_metrics.csv"
        if not m.exists():
            m.parent.mkdir(parents=True, exist_ok=True)
            m.write_text("post_id,permalink,published_at,format,snapshot,age_hours,reach,views,likes,comments,shares,saves,reposts,"
                         "profile_visits,follows,avg_watch_s,skip_rate,crossposted_views,facebook_views,boosted,source,note,pulled_at\n"
                         "fake1,https://example.invalid/p/1,2026-12-20T15:00:00,reel,S72,72,1200,1500,60,4,9,12,0,30,6,11.2,0.41,"
                         "not available,not available,check,fixture,,2026-12-23T15:00Z\n", encoding="utf-8")
        return "dry run: fixture facts and metrics"
    if jid in ("render", "photo-inbox", "media-frames"):          # local files only: the real tool runs in a dry run too
        args = ["--max", "2"] if jid == "media-frames" else []
        env = dict(os.environ, SMM_ROOT=str(acc.root), SMM_HIDE_MODULES="faster_whisper", SMM_OFFLINE="1")   # no model download in dry runs
        p = subprocess.run([sys.executable, str(TEAM / job["cmd"][0]), "--account", acc.name, *args], cwd=acc.root,
                           capture_output=True, text=True, timeout=900, env=env)
        out = (p.stdout.strip().splitlines() or [""])[-1]
        return "dry run: " + (out if p.returncode == 0 or out.startswith("NEED") else f"{jid} failed: {(p.stderr.strip().splitlines() or [''])[-1][:150]}")
    if jid in ("hashtag-search", "news-pull", "youtube-search"):
        return f"dry run: {jid} would read official sources (no network in dry runs)"
    if jid == "community-send":
        r = community.send(acc.root, acc.name, dry_run=True, now=now)
        return f"dry run: would send {r['sent']} reply(ies)" + (f"; skipped: {'; '.join(r['skipped'])}" if r["skipped"] else "")
    return "dry run (no API call)"

