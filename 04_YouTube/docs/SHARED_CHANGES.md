# Shared changes the YouTube team needs (outside 04_YouTube/)

**Status (29 Dec 2026): APPLIED** to the engine, onboarding, install, cloud, docs and decisions (D-28..D-30) with the
owner's go-ahead. `src/yt/compat.py` and `tests/_bridge/` are removed. The text below is kept as the record.

Written by the YouTube build (29 Dec 2026). Nothing below was applied: the YouTube agent wrote only inside 04_YouTube/.
Until these land, `04_YouTube/src/yt/compat.py` bridges items 1-4 at run time (feature-detected; each bridge turns
itself off once the engine has the change), so `cd 04_YouTube && python3 -m pytest -q` passes before AND after.
After applying 1-4, run: `cd 04_YouTube && SMM_NO_BRIDGE=1 python3 -m pytest -q` (must still pass) and the
Instagram + engine suites. Then compat.py can be deleted (and its imports in yt/community.py, yt/yt_jobs.py,
tools/postiz_publish.py, tools/yt_upload.py, tests/conftest.py, tests/_bridge/).

## 1. approval.py: platform prefix instead of the hard-coded `IG_` (MUST)
`checks/IG_pack_*`, `checks/IG_plan_review_*`, `plans/IG_plan_*`, `plans/IG_pillars_*`, `community/IG_*-drafts_*` are
hard-coded, so a YouTube plan/pack/review is never listed for approval. Exact patch (applies cleanly to the file as of
29 Dec 2026, `git apply`); `YT_` and `IG_` have the same length, so `plan.stem[8:]` / `p.stem[11:]` keep working:

```diff
--- a/02_Common_Teams/engine/smm_core/approval.py
+++ b/02_Common_Teams/engine/smm_core/approval.py
@@ -39,6 +39,12 @@
 from pathlib import Path
 
 from smm_core import fileio, journal
+
+
+def _pfx() -> str:
+    """The active platform's file prefix (IG, YT, ...): plans/<P>_plan_*, checks/<P>_pack_*, community/<P>_*-drafts_* (D-27)."""
+    from smm_core import platforms
+    return platforms.active().prefix
 
 FIELDS = ["at", "id", "kind", "path", "sha256", "media_sha256", "decision", "by", "expires_at", "why"]
 VALID_FOR = {"post": timedelta(hours=48), "reply": timedelta(hours=48), "pillars": timedelta(days=35)}
@@ -293,7 +299,7 @@
     newest first. A review line names the post at its start: '- 2026-W52/post_1.md: PASS ...'."""
     out: dict[str, list[tuple[float, str]]] = {}
     pat = re.compile(r"^\s*[-*]?\s*\**\s*((?:[\w-]+/){1,2}post_\d+\.md)\s*\**\s*[:\-\u2013\u2014|]\s*(.*)$")
-    files = sorted((Path(ig) / "checks").glob("IG_pack_*.md"), key=lambda f: f.stat().st_mtime, reverse=True)
+    files = sorted((Path(ig) / "checks").glob(f"{_pfx()}_pack_*.md"), key=lambda f: f.stat().st_mtime, reverse=True)
     for f in files[:30]:
         mt = f.stat().st_mtime
         for line in f.read_text(encoding="utf-8", errors="ignore").splitlines():
@@ -314,7 +320,7 @@
 
 
 def _plan_review(ig: Path, newer_than: float) -> str:
-    files = sorted((Path(ig) / "checks").glob("IG_plan_review_*.md"), key=lambda f: f.stat().st_mtime)
+    files = sorted((Path(ig) / "checks").glob(f"{_pfx()}_plan_review_*.md"), key=lambda f: f.stat().st_mtime)
     for f in reversed(files):
         if f.stat().st_mtime + 1 < newer_than:
             break
@@ -336,8 +342,8 @@
 
 
 def _sig(ig: Path, niche: str | None) -> tuple:
-    files = post_files(ig) + sorted(Path(ig).glob("plans/IG_p*_*.md"))[-4:] + sorted((Path(ig) / "checks").glob("IG_p*_*.md"))[-30:]
-    files += sorted((Path(ig) / "community").glob("IG_*-drafts_*.md"))[-200:]
+    files = post_files(ig) + sorted(Path(ig).glob(f"plans/{_pfx()}_p*_*.md"))[-4:] + sorted((Path(ig) / "checks").glob(f"{_pfx()}_p*_*.md"))[-30:]
+    files += sorted((Path(ig) / "community").glob(f"{_pfx()}_*-drafts_*.md"))[-200:]
     files += [Path(ig) / "community" / n for n in ("items_seen.csv", "comments_new.csv", "dms_new.csv")]
     files.append(Path(ig) / "config.json")
     inbox = _cfg(ig).get("edited_inbox", "")
@@ -376,7 +382,7 @@
         out.append({"id": make_id("post", sha), "kind": "post", "path": rel, "sha256": sha, "title": title, "text": text,
                     "problems": problems, "review": review, "missing_media": missing, "pack": pack_keys(rel, text),
                     "ready": not problems and review == "pass"})
-    plans = sorted(ig.glob("plans/IG_plan_*.md"))
+    plans = sorted(ig.glob(f"plans/{_pfx()}_plan_*.md"))
     if plans:
         plan = plans[-1]
         sha = file_hash(plan)
@@ -384,7 +390,7 @@
         out.append({"id": make_id("plan", sha), "kind": "plan", "path": _rel(ig, plan), "sha256": sha,
                     "title": f"Weekly plan {plan.stem[8:]}", "text": plan.read_text(encoding="utf-8"), "pack": [],
                     "problems": [], "review": review, "missing_media": [], "ready": review == "pass"})
-    pillars = sorted(ig.glob("plans/IG_pillars_*.md"))
+    pillars = sorted(ig.glob(f"plans/{_pfx()}_pillars_*.md"))
     if pillars:
         p = pillars[-1]
         sha = file_hash(p)
@@ -393,7 +399,7 @@
                     "text": p.read_text(encoding="utf-8"), "problems": [], "review": "", "missing_media": [], "ready": True})
     srcs = community.sources(ig)
     cut = datetime.now().timestamp() - DRAFT_DAYS * 86400
-    for f in sorted(ig.glob("community/IG_*-drafts_*.md")):
+    for f in sorted(ig.glob(f"community/{_pfx()}_*-drafts_*.md")):
         if f.stat().st_mtime < cut:
             continue
         for d in community.parse_drafts(f.read_text(encoding="utf-8")):
@@ -705,7 +711,7 @@
 def plan_pass(ig: Path, now: datetime | None = None) -> dict | None:
     """The yes for THIS week's plan: the newest plans/IG_plan_*.md at its current sha, still valid. An older plan's yes
     never counts for a newer plan (the Sunday pass is tied to that plan file)."""
-    plans = sorted(Path(ig).glob("plans/IG_plan_*.md"))
+    plans = sorted(Path(ig).glob(f"plans/{_pfx()}_plan_*.md"))
     if not plans:
         return None
     return valid_yes(ig, file_hash(plans[-1]), now)

```

## 2. checker.check: the platform's own upload checker (MUST)
YouTube uploads have Title/Description/Chapters/Tags, not Hooks/On-screen text/Caption. At the top of `check()` in
`02_Common_Teams/engine/smm_core/checker.py`:

```python
def check(text: str, regulated: str | None = ACTIVE) -> list[str]:
    p = platforms.active()
    if p.hooks.get("post_check"):                       # the platform's own upload checker (platform.json hook)
        return platforms._import(p, p.hooks["post_check"]).check(text, regulated)
    ...                                                 # (unchanged Instagram rules below)
```
Also `name_warnings()`: return `platforms._import(p, p.hooks["post_check"]).warnings(text)` when the hook exists.

## 3. publisher.py: active platform + sender fields + extra media (MUST)
- `PLATFORM = "instagram"` -> a function `_platform() = platforms.active().id`, used for `postiz_cfg(...)["slots"]`.
- In `prepare()`, after `paths` is built and the spec check, before the return, add (hooks: post_check, postiz_settings, media_spec):
```python
    p = platforms.active()
    fields = platforms._import(p, p.hooks["post_check"]).sender_fields(text) if p.hooks.get("post_check") else {}
    if p.hooks.get("postiz_settings"):
        for n in platforms._import(p, p.hooks["postiz_settings"]).extra_media(text):      # YouTube: the thumbnail
            f, why = approval.media_file(inbox, n, account)
            if f is None:
                return Result(False, f"media {n}: {why}")
            paths[n] = f; names = names + [n]
    if spec and hasattr(media_spec, "check_post"):
        fails, w2 = media_spec.check_post(text, paths, strict=strict_media)              # YouTube: Short <= 180 s, vertical
        if fails:
            return Result(False, "media spec: " + "; ".join(fails[:3]))
        warns += w2
```
  and in the returned payload: `"platform_fields": fields, "post_file": str(post)`, `"caption": fields.get("description") or s.get("Caption", "")`,
  `"media_files": [str(paths[n]) for n in names]`; the "cover image is not sent to Instagram" warning only when the platform is instagram.

## 4. postiz_publish.py: YouTube settings + default platform (MUST)
- `build_payload(...)`: when the platform has a `postiz_settings` hook:
```python
    pf = platforms.discover().get(platform)
    if pf and pf.hooks.get("postiz_settings"):
        ps = platforms._import(pf, pf.hooks["postiz_settings"])
        settings, images = ps.settings(prep, media)
        settings["__type"] = ptype
        return {"type": "schedule", "date": utc_z(when), "shortLink": False, "tags": [],
                "posts": [{"integration": {"id": cid}, "value": [{"content": ps.caption(prep), "image": images}], "settings": settings}]}
```
- `main()`: every `--platform` default `"instagram"` -> `platforms.active_id()`.
- `runner._postiz()`: pass `--platform acc.platform.id` after the sub-command (04_YouTube/tools/postiz_publish.py adds it today).
- `channel()` already maps youtube -> `youtube`; `PULL_PLATFORMS` must NOT get youtube (Postiz uploads the file itself).

## 5. runner.py (SHOULD)
- `allowed_tools()` deny list, for every agent (YC-04, no scraping of logged-in sites): add
  `"WebFetch(domain:linkedin.com)", "WebFetch(domain:www.linkedin.com)"` (the producer agent has WebFetch for public pages).
- `report()` "Karna hai": `todo += getattr(jobs_hook, "owner_todo", lambda a: [])(acc)` — YouTube's Studio-only owner
  steps (end screens, cards, Test & Compare, paid promotion, pin, audit lock) and guest scripts that failed review twice.
- `profile_missing()`: union the `PROFILE_FROM_CONFIG` of every discovered platform (PROFILE.md is shared; today the
  YouTube runner would ask for the Instagram (R) lines if the Instagram team made PROFILE.md first; yt_jobs maps both meanwhile).
- `approval.media_names()`: also hash a platform's extra files (YouTube `Captions:`) into the yes (`media_sha256`), via an
  optional `post_check.extra_media_fields = ("Captions",)`; uploads.py already checks it when present.

## 6. setup_tools.py / install.py / cloud.py (SHOULD)
- setup_tools: `Ctx.ig` = `acc_dir / platforms.active().data_dir` (hard-coded "instagram"); `SMM_PLATFORMS` default from
  the profile's enabled platforms; `{team}` placeholder = the active team folder; probes for 04_YouTube/team/tools.json ids
  (`yt-oauth`: `04_YouTube/tools/yt_oauth.py --check`, `postiz-channel-youtube`: channels has a youtube id, `google-cloud-project`,
  `youtube-verified` (owner yes), `drive-folders-youtube`: youtube/config.json inboxes incl. `guest_inbox`); edited inbox
  default `INPUT/02_EDITED/youtube` for the youtube team; guest inbox `INPUT/04_GUESTS`.
- install.py: when youtube is enabled, `python -m smm_core.install 04_YouTube` (agents yt-*, skills yt-*) and
  `setup_tools --platform youtube`.
- cloud.py `SECRET_ENV`: add `YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN, YOUTUBE_API_KEY`; the
  `secret_update_needed.json` paths "instagram" -> per platform data_dir.

## 7. Onboarding (02_Common_Teams/onboarding/questions.json + profile.schema.json + profile.DEFAULTS) (SHOULD)
Add (platform "youtube"):
```json
{"id": "yt_sender", "platform": "youtube", "question": "Who uploads to YouTube: 'postiz' (default, D-20) or 'api' (YouTube Data API with publishAt; your yes needed, D-29)?", "hint_hinglish": "YouTube par upload kaun kare: 'postiz' (default) ya 'api'?", "type": "choice", "choices": ["postiz", "api"], "default": "postiz", "store": "config:platforms.youtube.sender", "sheet": {"tab": "Account Brief", "section": "0. Platform: youtube", "field": "YouTube sender"}, "required": false},
{"id": "yt_long_slot", "platform": "youtube", "question": "Fixed weekly slot for the long episode, e.g. 'Tue 18:30' (your timezone)?", "hint_hinglish": "Lambi episode har hafte kis din aur time? jaise 'Tue 18:30'", "type": "text", "store": "config:platforms.youtube.long_slot", "sheet": {"tab": "Account Brief", "section": "0. Platform: youtube", "field": "Long video slot"}, "required": false},
{"id": "yt_default_privacy", "platform": "youtube", "question": "Default privacy for new uploads: public, unlisted or private?", "hint_hinglish": "Naye video by default: public, unlisted ya private?", "type": "choice", "choices": ["public", "unlisted", "private"], "default": "public", "store": "config:platforms.youtube.default_privacy", "sheet": {"tab": "Account Brief", "section": "0. Platform: youtube", "field": "Default privacy"}, "required": false},
{"id": "yt_channel_id", "platform": "youtube", "question": "YouTube channel id (UC..., Studio > Settings > Channel > Advanced), or Enter to fill later.", "hint_hinglish": "YouTube channel id (UC...), ya Enter.", "type": "text", "store": "config:platforms.youtube.channel_id", "sheet": {"tab": "Account Brief", "section": "0. Platform: youtube", "field": "Channel id"}, "required": false}
```
Change `yt_competitors`: "competitor channel ids (UC..., from each channel's About > Share > Copy channel ID), comma separated" (the outlier collector needs ids).
Schema/DEFAULTS `platforms.youtube`: `sender` ("postiz"), `long_slot`, `default_privacy`, `channel_id`, `playlists` ({name: PL id}), `category_id` (22).

## 8. Docs and decisions (SHOULD)
- DECISIONS: **D-28** YouTube team built (04_YouTube, 7 agents, 34 skills, owner's go-ahead 28-29 Dec 2026).
  **D-29** YouTube Data API v3 fallback sender (`tools/yt_upload.py`): an exception to D-20 used only when the profile's
  `platforms.youtube.sender` is "api" (owner's yes), plus API "extras" Postiz cannot do (captions.insert, playlistItems.insert)
  after his yes for that upload. **D-30** Guest research rule (YC-04): the LinkedIn URL is an identifier only; public web +
  owner files; missing info asked, never guessed.
- Correct the brief's quota line everywhere: uploads are 1 unit in their own 100/day bucket (Google quota calculator,
  updated 3 Dec 2026, read 28 Dec 2026); 10,000 units/day for the rest; captions.insert 400, thumbnails.set 50 (V #7).
  `SMM_YT_UPLOAD_COST=1600` restores the old cost in our ledger if Google changes back.
- INSTALL_GUIDE: a "YouTube" part = 04_YouTube/team/tools.json logins in order: Google Cloud project (Data API v3 +
  Analytics API, consent screen External, publish to "In production" after the first sign-in: Testing tokens expire in
  7 days), Desktop OAuth client -> set_secret YT_CLIENT_ID/YT_CLIENT_SECRET -> `python3 04_YouTube/tools/yt_oauth.py --account <a>`
  in his own terminal; Web OAuth client for Postiz (redirect `<Postiz URL>/integrations/social/youtube`, stack.env
  YOUTUBE_CLIENT_ID/SECRET); connect the channel in Postiz and `04_YouTube/tools/postiz_publish.py --account <a> channels --save youtube=<id>`;
  phone-verify the channel (1-hour videos and custom thumbnails); the YouTube API Services compliance audit form (weeks;
  unaudited projects may get uploads locked private); Drive `INPUT/02_EDITED/youtube` and `INPUT/04_GUESTS`.
- 01_Main_Manager/CLAUDE.md: in "The team", the YT Manager line is now real (04_YouTube/agents/yt-manager.md); add the
  guest command (`04_YouTube/tools/guest_intake.py ...`, owner says "guest confirmed: <name>, <LinkedIn URL>") and
  "Owner steps only Studio can do" under Karna hai; add `--platform youtube` to the smm.approve lines. Root CLAUDE.md:
  "04_YouTube/ is built (YouTube part: 04_YouTube/CLAUDE.md)".
- 02_Common_Teams/knowledge/platforms/YOUTUBE.md: "(not built yet)" -> built; section 12 already has the right quota.
- skills.lock.json: no new third-party skill needed. Optional later (owner's yes, D-26): none proposed.

## 9. Tests outside 04_YouTube that the build changes
- `02_Common_Teams/engine/tests/test_e2e_cue.py::test_cue_names_enabled_platforms_that_have_no_team_yet` expects
  "YouTube" in the not-built list; YouTube is built now: expect `['LinkedIn']` (or switch the test to LinkedIn only).
- `03_Instagram/tests/test_host_cloud.py::test_systemd_units_cron_and_schtasks_are_complete` failed in my run on an
  `ExecStart ... smm.runner tick` expectation; that is the concurrent host.py edit, not the YouTube team (nothing in 04_YouTube touches host.py).
