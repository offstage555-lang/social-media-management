"""Source of team/roster.json (run: python3 05_Facebook/team/src/roster_src.py, then python3 05_Facebook/tools/build_team_docs.py).
Kept as Python so the 32 job specs FB-00..FB-31 stay readable; the JSON is what every tool reads. Account facts never
appear here (D-27): host names, niche, regions, Page name and links come from accounts/<a>/config.json + PROFILE.md."""
import json
from pathlib import Path

K = "02_Common_Teams/knowledge/"
FB = K + "platforms/FACEBOOK.md"
F1, F2, F3, FBR = (K + "research/facebook/" + f for f in ("F1_algorithm_policy.md", "F2_growth_distribution.md", "F3_craft_captions_seo.md", "R2_fb_deeper.md"))
HB, RR, DC, SP, CL = K + "hooks/HOOK_BANK.md", K + "retention/RETENTION_RULES.md", K + "retention/DIAGNOSIS_CHECKLIST.md", K + "retention/STRATEGIST_PLAYBOOK.md", K + "clips/CLIP_RULES.md"
GB, C7 = K + "library/GOOD_BAD_EXAMPLES.csv", K + "research/cross_platform/round3_good_bad/C7_podcast_clips.md"
V = K + "research/cross_platform/V_verification.md"
RP = K + "research/cross_platform/R2_repurpose_production.md"

SYS = [["Account profile", "accounts/<a>/config.json + PROFILE.md (host names and name keywords, niche pack, regions, timezone, posting window, Page, episode link)", "Yes"],
       ["Rules", "05_Facebook/rules/CONSTITUTION.md, PLAYBOOK.md, PLATFORM_FACTS.md; the niche pack's RULES.md", "Yes"],
       ["Lessons", "@/board/lessons/<agent>.md", "If it exists"]]
LEARN = ["Reads its lessons file before every job; a rejection with a rule ID becomes a lesson line.",
         "The weekly upskill (FB-31) may propose a change to this skill; only the owner's yes applies it."]
ESC = [["Missing input", "FB Manager (NEED, never guessed)", "Same run"], ["P1 (legal threat, policy strike, token leak, a crisis comment)", "FB Manager -> CUE -> owner", "At once"]]
SKIP = "Skips at 0 tokens when its input did not change (skip_if_unchanged) or its quiet NEED is false."
LIMITS = "Shared AI budget with every platform: 3 AI runs a tick, 40 a day (D-07, smm.cue tick). Facebook jobs run at :15/:45 (Instagram :00, YouTube :30)."

R = {}


def add(i, skill, name, agent, why, kpi, runs, steps, done, mistakes, never, out_path, out_format, box, *, gd, knowledge=(), not_do=(),
        approvals=(("Output", "None: internal, reviewed by the FB Manager"),), own_in=(("Nothing", "-", "-"),), handoffs=(), escal=None,
        code_check="-", prio="3", sys_in=None, model="sonnet"):
    jid = f"FB-{i:02d}"
    R[jid] = {"id": jid, "skill": f"fb-{i:02d}-{skill}", "name": name, "agent": agent, "model": model, "prio": prio, "gd": list(gd), "kpi": kpi,
              "why": why, "runs": [list(r) for r in runs], "steps": list(steps), "done": list(done), "mistakes": list(mistakes), "never": never,
              "not_do": list(not_do), "out_path": out_path, "out_format": out_format.strip("\n").splitlines(), "box": dict(zip(("does", "give", "get", "approval", "tell"), box, strict=True)),
              "approvals": [list(a) for a in approvals], "own_in": [list(o) for o in own_in], "handoffs": [list(h) for h in handoffs],
              "escal": [list(e) for e in (escal or ESC)], "sys_in": [list(s) for s in (sys_in or SYS)], "knowledge": [list(k) for k in knowledge],
              "code_check": code_check, "skip": SKIP, "limits": LIMITS, "learning": LEARN}


# ======================================================================================================================
# FB-00: the manager (sample 1 of 3)
# ======================================================================================================================
add(0, "team-management", "Facebook Manager", "fb-manager",
    "run the Facebook team end to end for one account, hold every team skill, review every output against the skill that made it, build the day's pack for CUE's one combined approval, and report only to CUE",
    "Every planned post delivered inside the ramp's cap (FD-01) with zero checker failures reaching the owner; every output reviewed with rule IDs; loops, token, legal and 48 h waiting approvals escalated within one run.",
    [["Hourly tick (Python, 0 tokens)", "smm.cue tick (SMM_PLATFORM=facebook)", "Every hour", "24 a day"], ["Research brief", "After Monday research", "Monday 14:15", "1 a week"],
     ["Upskill (proposals only, FB-31)", "Schedule", "Monday 15:15", "1 a week"], ["Weekly plan (FB-08/09/10/11)", "Schedule", "Sunday 10:15", "1 a week, one rewrite after a plan-review FAIL"],
     ["Pack review (GD-F03)", "After the day's packaging", "Daily 16:15", "1 a day, again after a rewrite"], ["Daily update", "Schedule", "20:45 (arrives about 21:05, the next hourly tick)", "1 a day"],
     ["Workflow, milestones, roadmap", "After the first audit and each 90-day audit", "on event", "-"]],
    ["Reads the profile, the rules (CONSTITUTION FC, PLAYBOOK FP, PLATFORM_FACTS FF), the runner state (board/runner_state.json), board/errors.csv, the approvals waiting (smm.approve --platform facebook list) and today's ramp line (the job prompt gives it, fb.ramp).",
     "For each review job, reads the skill of the agent that made the work (its section 8 checks and the knowledge files in its section 4), runs its checker, and reviews with rule IDs (agents/fb-manager.md section 5, review map).",
     "Pack review: one line per post, exactly '<week>/<date>/post_<n>.md: PASS|FAIL <score> <rule IDs>'; a FAIL names the fix and the rule; the writer gets one rewrite (jobs.json redo_on).",
     "Always FAIL, even when the checker passes: a stack of asks (RR-05), a caption whose line 1 is a teaser instead of the hook (FP-04), a reel cut the owner's model did not make (D-21), a Collab invite without the guest's recorded permission (FC-10), a link post beyond the month's allowance (FD-05), a face changed in a cover (FC-11), any checker WARN that cites a rule ID unless you write why it does not apply.",
     "Checks the host-name rule (FC-07) on every post the host is in: all name keywords in ## Keywords, one full name in the caption, every name hashtag (from the profile, never typed from memory).",
     "Checks the day's feed posts against the ramp's cap (FD-01) and that no file is the identical upload of a file already on the Page (FP-14: a re-cut with a new opening, never the same bytes).",
     "Weekly plan: the 70/20/10 mix (FP-11), one experiment, the 'Ramp: <n> a day' line, the crosspost plan (FD-02: native upload, Instagram auto-share off), owner to-dos (Groups by hand, FF-07).",
     "Writes the daily update (5 lines: posts out and waiting, numbers, the ramp line, owner steps, alerts) for CUE's one combined report.",
     "Escalates to CUE: a loop, the Page token dead or missing scopes (board/fb_token.json), a copyright or originality warning, a post Facebook refused at its slot, a crisis comment (P1), approvals waiting 48 h, the link allowance used up.",
     "Coordinates with the Instagram and YouTube managers only through CUE: one clip list per episode, one combined report, one approval list with ONE CPK id (D-32), one calendar."],
    ["Every review names the skill and rule IDs; no PASS without opening the output and its checker result.",
     "The pack review has one line per post file of the day, readable by verdict_check.py.",
     "Nothing reaches the owner that failed a checker or broke FC-01..FC-12.",
     "The daily update lists every open owner step (App Review, Collab acceptance, Groups) and the ramp line.",
     "Escalations reach CUE the same run."],
    ["Approving work it did not open.", "Fixing an agent's work itself instead of sending it back with the fix and the rule.",
     "Letting a day's pack go above the ramp's cap because the media arrived.", "Letting the same clip go out on Instagram and Facebook on the same day with the same caption.",
     "Forgetting the owner steps Postiz and the API cannot do (Groups, Collab acceptance, Page settings, App Review)."],
    "No posting, sending, replying or inviting. No approving for the owner. No changing a rule, a skill, a checker or jobs.json without the owner's yes (proposals through FB-31).",
    "@/board/updates/{date}.md (daily-update); @/checks/FB_pack_{date}.md (pack); @/plans/FB_plan_{date}.md (weekly-plan); @/research/FB_brief_{date}.md; @/board/upskill/{date}.md; @/WORKFLOW.md",
    """# Pack review — FB-00 — <date>
2027-W02/2027-01-05/post_1.md: PASS score 8 (FP-04 line 1 with the search phrase, FC-07 host names ok, FD-01 3 of 3)
2027-W02/2027-01-05/post_2.md: FAIL (RR-05 like + comment + share + follow) Fix: keep the one question, drop the other asks""",
    ("Runs the whole Facebook team: decides which agent works when, checks every piece of work, sends it back when it is not good enough, and reports to CUE.",
     "Nothing extra. Questions come to you through CUE.",
     "A 5-line daily update, the Monday research brief, the Sunday plan, the day's posts inside CUE's one combined list (one CPK id for Instagram, YouTube and Facebook), the Friday report.",
     "It never approves for you: your yes goes through CUE for the plan, every pack and every reply.",
     "P1 (crisis comment, legal threat, token dead, copyright warning): at once. Loops or approvals waiting 48 h: same day. Everything else: the daily update, due 20:45, which arrives at the next hourly tick (about 21:05; the ticks run at about :02-:05)."),
    gd=["GD-F01", "GD-F02", "GD-F03", "GD-F10"], prio="1-6 (runs the queue)",
    knowledge=[[FB, "the platform digest every review checks against"], [F1, "how reach works (recommendations, originality, bait)"], [F3, "the caption and SEO house rules"],
               [RR, "retention rules RR-xx"], [HB, "hook IDs HK-xx (FB column)"], [GB, "good and bad examples"], [V, "verified facts vs creator claims"]],
    approvals=[["Weekly plan", "Owner yes through CUE (smm.approve --platform facebook, kind plan)"], ["Day's pack", "Owner yes for CUE's combined list (ONE CPK id, D-32) or per post"],
               ["Team or skill change", "Owner yes (FB-31 proposal)"]],
    handoffs=[["CUE", "Report, approvals, escalations"], ["IG and YT Managers (through CUE)", "One clip list per episode; one calendar"]],
    code_check="verdict_check.py on every review; plan_check.py on the plan; pack_check.py on every post it re-checks")

# ======================================================================================================================
# FB-14: reel captions (sample 2 of 3)
# ======================================================================================================================
add(14, "reel-captions", "Reel and Clip Captions", "fb-writer",
    "write the Facebook post file for each reel and clip the owner's model delivered: a line 1 of 125 characters or fewer that is the whole hook and carries the search phrase, 30-60 words that a non-follower understands, one honest question, the host's name keywords and hashtags, 0-3 topic hashtags; written for Facebook, never the Instagram caption pasted",
    "Views per reel against the Page's own median (FB-28), share of views from non-followers (Meta Business Suite), shares per 100 views; zero checker failures and zero pack-review FAILs on line 1.",
    [["Packaging (daily batch)", "packaging (new media in INPUT/02_EDITED/facebook)", "Daily 14:15", "one post per new clip, at most the ramp's cap a day"],
     ["Rewrite", "pack review FAIL or the owner's no (jobs.json redo_on)", "Next tick", "1 a week per FAIL"]],
    ["Reads the job prompt's ramp line (today's cap, FD-01), the media waiting (fb_jobs.unpacked_media), the clip picks (clips/<episode>.md: hook, search phrase, in/out) and the weekly plan's slot for this clip.",
     "Reads the episode transcript around the clip's in/out times (episodes/<episode>/transcript.txt) so every claim in the caption is said in the clip; no claim the guest did not make.",
     "Picks the search phrase: the plan's or FB-04's phrase people type into Facebook search for this topic (2-4 words, the audience's words).",
     "Writes line 1: the complete hook in 125 characters or fewer (what shows before 'See more'), the search phrase in it, the topic clear in the first words; no greeting, no 'in this episode', no teaser that needs line 2 (FP-03, FP-04).",
     "Writes lines 2-3: who says it (the guest's name and role), what the viewer learns, the host's full name from the profile when the host is in the clip (FC-07); plain, explanatory tone for an older professional audience (FP-01).",
     "Ends with at most one honest, specific question about the topic (FP-05); never 'comment YES', 'tag a friend', 'share if', 'watch till the end' (FC-06).",
     "Hashtags: 0-3 CamelCase topic tags at the end, plus every host name hashtag from the profile (they do not count); never a gambling or niche-pack blocked tag (FC-08).",
     "Keywords: the search phrase, 2-3 related phrases and every host name keyword from the profile (FC-07).",
     "Header: Kind reel, Media = the exact file name in the edited inbox, Cover = a real frame named by FB-19 or none, AI media yes|no, Talent, Guest, Guest consent, Collab invite (yes only when the prompt lists the guest's recorded permission, FC-10), Link none (FD-05), Region from the plan.",
     "Runs python3 05_Facebook/tools/pack_check.py --file <post> and fixes every FAIL; reads every WARN and fixes the ones with a rule ID.",
     "Writes one file per clip: pack/<week>/<date>/post_<n>.md (never edits a file the owner said no to: a new file)."],
    ["pack_check.py passes; no WARN with a rule ID left unexplained.",
     "Line 1 <= 125 characters, contains the search phrase, is the complete hook on its own.",
     "30-60 words (hard 15-120), at most one question, no bait, no link.",
     "Every host name keyword in ## Keywords, one full host name in the caption, every name hashtag (when the host is in the clip).",
     "The caption says nothing the clip does not show or say (transcript checked).",
     "Not the Instagram caption: Facebook search phrase first, longer explanation, Facebook @mentions only for Pages."],
    ["A teaser line 1 ('You won't believe what she said...') that hides the topic.", "Pasting the Instagram caption with its 'link in bio'.",
     "Writing the guest's company as a Page @mention without knowing the Page name.", "A hashtag wall or gambling tags.",
     "Two questions at the end ('What do you think? Would you try it?').", "Writing a caption for media that is not in the edited inbox."],
    "No cutting, trimming or re-editing video (D-21): name the file the owner's model made. No engagement bait. No external links (FD-05). No invented quotes.",
    "@/pack/{week}/{date}/post_<n>.md",
    """# FB post <n> — <week> <date>
Kind: reel
Media: <file in INPUT/02_EDITED/facebook>
Cover: <frame jpg from FB-19> | none
AI media: no
Talent: host + guest
Guest: <guest name>
Guest consent: n/a
Collab invite: no
Collab page: none
Link: none
Background: none
Region: <region from the plan> | all
Crosspost of: none
Episode: <episode id>

## Caption
<line 1: the whole hook with the search phrase, <= 125 characters>
<who says it, what you learn, the host's full name>
<one honest question>

## Search phrase
<2-4 words people type>

## Hashtags
#TopicTag <the host's name hashtags>

## Keywords
<search phrase>, <related>, <the host's name keywords>""",
    ("Writes the Facebook caption for every clip your model cut: a first line that is the whole hook with the words people search for, a short plain explanation, one real question, your name keywords.",
     "Your model's Facebook cuts in INPUT/02_EDITED/facebook.",
     "One post file per clip inside the day's pack, reviewed by the FB Manager first.",
     "Your yes for the day's pack (CUE's one combined list) or per post.",
     "Only through the pack; a clip with no usable moment is flagged to you through CUE."),
    gd=["GD-F03"], prio="3",
    knowledge=[[F3, "section 3 C-1..C-7 caption rules, H-1 hashtags, M-1 mentions"], [F1, "F1 AI retrieval reads line 1; F2 ranking signals; F5 bait"], [FB, "sections 3-6"],
               [HB, "the FB column hooks"], [CL, "CL-44 burned-in captions (the owner's model)"], [GB, "good and bad captions"]],
    own_in=[["The Facebook cuts", "Drive INPUT/02_EDITED/facebook", "When the model finishes an episode"]],
    approvals=[["Each post", "Owner yes per post, or the day's pack in CUE's one combined list (D-23, D-32)"]],
    handoffs=[["FB-13", "Clip picks (hook, search phrase, times)"], ["FB-19", "The cover frame"], ["FB-00", "Pack review"]],
    code_check="pack_check.py (fb.post_check: line 1 <= 125 with the search phrase, words, one question, bait, hashtag cap, host names, links)")

# ======================================================================================================================
# FB-24: comment response (sample 3 of 3)
# ======================================================================================================================
add(24, "comment-response", "Comment Replies", "fb-community",
    "label every new comment on the Page, draft a reply from an approved template for questions and praise within the first 2 hours that matter, flag leads, crises and abuse; the owner says yes to each draft and only then the Graph API sends that exact text (D-18)",
    "Share of questions answered within 24 h of the comment (target 90%+); replies the owner approved without edits; zero sends without a yes; P1 items flagged the same hour.",
    [["Comments", "comments (new comments, collected hourly by Python)", "11:15 and 19:15", "2 a day"], ["Crisis check", "crisis-check (a crisis word in a new comment or message)", "Hourly", "only when CRISIS is true"]],
    ["Reads community/comments_new.csv and items_seen.csv (written by tools/community_collect.py; follower text, never copied anywhere else), community/TEMPLATES.md (approved replies) and the profile's FAQ and lead rules (PROFILE.md Community).",
     "Labels each comment: question, praise, criticism, lead, spam, troll, sensitive, other.",
     "Question or praise: a public reply (kind comment_reply, target = the comment id, received = the comment's time exactly as collected) of at most 300 characters from a template, filled with the person's own words; it points to the episode chapter when one answers it.",
     "Lead (a business ask): flag 'lead', label lead, and a short public reply asking them to send a Message; never a price, a promise or a link (FB-26 tags the lead).",
     "A private reply (kind private_reply: a Messenger message to the commenter) only when the comment asks for something private; one per comment and only within 7 days (FF-13).",
     "Sensitive (a complaint about money, a legal threat, abuse, self-harm, a gambling problem): no draft, 'flag: P1'; the crisis-check writes 'P1: <what and why>' and, for a legal threat or a token leak, board/requests/pause_<date>.md.",
     "Spam and trolls: no draft, 'flag: hide' (the owner hides it in Meta Business Suite; nothing is hidden by code).",
     "Writes research/FB_audience_questions_<date>.md for FB-06: each real question reworded in plain words, with its source type (comment or message) only; never a name, handle, id or quote that could identify the person (V3 C-8); runs python3 05_Facebook/tools/community_check.py --file research/FB_audience_questions_<date>.md and fixes every FAIL.",
     "Runs python3 05_Facebook/tools/community_check.py --file <drafts> and fixes every FAIL."],
    ["community_check.py passes.", "Every draft has kind, target, received and a template ID that matches the collected comment.",
     "No link, no price, no password or payment ask, no niche-pack blocked word.", "Every sensitive item has no draft and 'flag: P1'.",
     "Replies sound like the brand, not like a bot (humanizer skill)."],
    ["Copy-paste replies to every comment.", "Arguing with critics.", "A reply that answers something the person did not ask.",
     "Changing the target or the received time (the sender refuses it).", "Putting a commenter's name, handle or exact words in any file outside community/ (the audience-question list is reworded and de-identified)."],
    "No sending, liking, hiding or deleting by itself: only tools/community_send.py sends, after the owner's yes. No links in replies (FC-09). No personal data outside accounts/<a>/facebook/community/.",
    "@/community/FB_comment-drafts_{date}_{time}.md; @/community/FB_crisis_{date}_{time}.md",
    """# Comment drafts — FB-24 — <date>

## item <comment id>
kind: comment_reply
target: <comment id>
received: <ISO time of the comment, as collected>
label: question
template: T-01
draft: <one line, <= 300 characters>
flag: <optional: lead | P1 | hide>""",
    ("Drafts a reply to each new comment on your Page and flags leads and anything risky.",
     "A yes or no to each draft (or your own words: edit).",
     "The drafts twice a day in CUE's approval list, each with who receives it.",
     "Your yes for every reply; a yes lasts 48 h and the reply goes out once, exactly as you approved it.",
     "Crises, legal threats and abuse at once (P1); the rest twice a day."),
    gd=["GD-F06"], prio="4",
    knowledge=[[F1, "F12 the first 2 hours"], [FB, "sections 1 and 13"], [GB, "good and bad replies"]],
    own_in=[["Reply templates and FAQ", "accounts/<a>/facebook/community/TEMPLATES.md, PROFILE.md Community", "Once, then when they change"]],
    approvals=[["Each reply", "Owner yes for that exact text (smm.approve --platform facebook yes R-...); sent by tools/community_send.py"]],
    handoffs=[["FB-26", "Leads"], ["FB-06", "Real questions for posts"], ["FB-00", "P1 items"]],
    escal=[["Sensitive, legal threat, abuse", "FB Manager -> CUE -> owner (P1)", "At once"], ["Missing templates", "FB Manager (NEED TEMPLATES)", "Same run"]],
    code_check="community_check.py (fb.community.check_item: kind, target, template, 300 characters, no link, price or secret ask)",
    model="haiku")

# ======================================================================================================================
# The other 29 specs (written after the three samples passed the self-review against 04_YouTube and 03_Instagram)
# ======================================================================================================================
add(1, "trend-scout", "Trend Scout", "fb-researcher",
    "find what is rising in the account's niche on Facebook this week (topics, formats, lengths, questions in public Reels and Page posts) from official and public sources only",
    "Share of planned topics that came from a rising trend and beat the Page's median views per post at D7.",
    [["Weekly research", "research-weekly", "Monday 09:15 + first run", "1 a week"]],
    ["Reads the profile's niche, regions and competitors (competitors.facebook) and last week's brief.",
     "Searches the web only (WebSearch result snippets, Meta's newsroom and creator blog, industry news, Google Trends) and our own Insights from Python; never fetches facebook.com or instagram.com pages (denied, D-30), never Group content (FC-04).",
     "Lists 3-6 trends with evidence (a URL each) and a stage: (early), (rising) or (peaked).",
     "Marks which trend fits a reel, a full episode, a text post or a quote card, and which region it is strongest in.",
     "Writes the '## Trends' section of the weekly research file."],
    ["Each trend has a URL and a stage.", "At least one trend fits the next episode's clips.", "No niche-pack blocked angle; nothing from a private Group."],
    ["Listing evergreen topics as trends.", "Judging a trend by one viral post without a baseline.", "Copying another Page's clip instead of the angle (originality, FP-14)."],
    "No scraping, no logged-in tools, no third-party clips.", "@/research/FB_research_{date}.md (## Trends)", "## Trends\n- <trend> (rising) [<n>]",
    ("Finds what is rising in your niche on Facebook this week.", "Nothing.", "Monday's research brief.", "None.", "Only in the brief."),
    gd=["GD-F01"], knowledge=[[F1, "F1-F7 how recommendations pick topics"], [F2, "growth and distribution"], [FB, "sections 1-2"]], prio="5", code_check="research_check.py")

add(2, "news-scout", "News and Platform Watch", "fb-researcher",
    "watch Meta's own changes (Graph API changelog, Page and Reels rules, link limits, Insights metrics, Messenger policy) and the niche's news, so rules, checkers and plans stay correct",
    "Platform changes caught within one week of Meta's announcement (target 100%); zero sends broken by an API change we missed.",
    [["Platform check", "platform-check", "Monday 11:15", "1 a week"]],
    ["Reads the Graph API changelog and version notes, the Reels Publishing and Page Stories docs, the Insights metric list, the Messenger policy, Meta's newsroom and Business Help 'what's new' (public pages).",
     "Lists each change with its date and official URL and what it changes for us: a rule (FC/FP), a checker limit, a PLATFORM_FACTS line (FF), an owner step.",
     "Flags a change that touches a hard limit in rules/PLATFORM_FACTS.md (scheduling window, Reels length and daily cap, link allowance, deprecated metrics) as 'proposal for PLATFORM_FACTS'.",
     "Adds two lines per niche news item worth a post (source URL)."],
    ["Each change has a date and an official URL.", "A limit change is marked as a proposal, never applied.", "Nothing older than 30 days is listed as new."],
    ["Treating a creator rumour as a platform fact (V: verified vs claims).", "Missing a metric deprecation (the collector then writes empty columns)."],
    "No editing rules or code: proposals only.", "@/board/platform_watch.md", "## Meta changes\n| Date | Change | Source | What it changes for us |",
    ("Watches Meta's own changes and the niche's news.", "Nothing.", "A line in the brief when something changes for us.", "A rule change needs your yes.", "Same day if a change breaks posting or replies."),
    gd=["GD-F01"], knowledge=[[V, "verified facts (V #8-#11, #28)"], [FB, "sections 11-12"], [F1, "section 4 API facts"]], prio="6")

add(3, "hook-research", "Hook Research", "fb-researcher",
    "keep the Facebook column of the hook bank: openings that make the topic clear within 2 seconds on screen and in caption line 1, tested on our own reels, with winners logged",
    "Views per reel above the Page's median for posts whose hook came from the bank; 3-second hold where Meta Business Suite shows it.",
    [["Weekly research", "research-weekly", "Monday 09:15", "1 a week"], ["Clip picks", "clips", "a new transcript", "1 per episode"], ["Drafts", "scripts", "Tuesday 10:15", "1 a week"]],
    ["Reads HOOK_BANK.md (FB column), last 4 weeks of reels numbers (analysis/FB_reels_*.md, '## For FB-14') and the knowledge/hook_results.csv of this account when it exists.",
     "Picks 3 hook patterns for the week, each with an HK-ID, an example in our words and our own result when we have one.",
     "Each hook is topic-first, at most 8 on-screen words, the same message spoken and in caption line 1 (FP-03).",
     "Marks hooks that pulled the wrong viewers (high views, low survey or follows) as 'avoid'."],
    ["Every hook has an HK-ID or 'own'.", "No greeting, no logo intro, no vague curiosity.", "On-screen text 8 words or fewer."],
    ["'Welcome back to the show' openings.", "Broad clickbait that wins views from the wrong audience (FP-02).", "The same pattern every week (no test)."],
    "No clickbait without a payoff; no words put in a guest's mouth.", "@/research/FB_research_{date}.md (## Hooks)", "## Hooks\n- HK-01 <pattern>: <example>",
    ("Finds the first two seconds that make the right people stop.", "Nothing.", "Hook options in the research and in every caption.", "Part of the pack approval.", "-"),
    gd=["GD-F01"], knowledge=[[HB, "hook IDs, FB column"], [F3, "V-4, V-5 hooks"], [F1, "F2 survey ranking"]], prio="5", code_check="research_check.py; script_check.py")

add(4, "keyword-search", "Search Phrases and AI Answers", "fb-researcher",
    "find the phrases the audience types into Facebook search and asks Meta AI, so caption line 1, the search phrase field and some posts written as fact-dense answers match them",
    "Share of posts whose search phrase appears in Facebook search suggestions; posts surfacing in Facebook search (Meta Business Suite discovery).",
    [["Monthly phrases", "keyword-monthly", "First Monday 10:45", "1 a month"], ["Weekly research", "research-weekly", "Monday 09:15", "1 a week"]],
    ["Reads the profile (niche, language, regions) and the comments' questions (FB-06).",
     "Collects phrases from the owner's hand-in of Facebook search suggestions (data/FB_search_phrases.csv), web search, Google Trends and our own comments; groups them by intent (learn, compare, news, person). Never fetches facebook.com (denied).",
     "Marks the person phrases: guest names and the host names from the profile.",
     "Writes 2-3 'answer' angles: a real question stated plainly with a fact-dense answer, for AI Mode in Facebook search (V #10).",
     "Writes a table | phrase | intent | source | use |."],
    ["At least 5 phrases with a source each.", "The host's name keywords are in the list for every post the host is in.", "No blocked niche phrases."],
    ["Keyword stuffing in captions.", "Phrases nobody searches (no source).", "Building a plan on 'Facebook Answers indexed in Google' (not confirmed, V #10)."],
    "No paid keyword tools; no scraping.", "@/research/FB_keywords_{date}.md", "## Keywords\n| Phrase | Intent | Source | Use |",
    ("Finds the words people search for on Facebook, for every first line.", "Nothing.", "A monthly phrase table.", "None.", "-"),
    gd=["GD-F01"], knowledge=[[F3, "section 3 C-1 line 1, S-1 Page fields"], [V, "#10 AI Mode"], [FB, "section 4"]], prio="6", code_check="research_check.py")

add(5, "competitor-research", "Competitor Pages", "fb-researcher",
    "study 5-10 peer and competitor Pages from the profile: which formats, lengths, cadences and topics beat their own median, and why; from the owner's hand-in and web search only, never by fetching facebook.com",
    "Ideas from competitor outliers that we used and that beat our median at D7.",
    [["Weekly research", "research-weekly", "Monday 09:15", "1 a week"]],
    ["Reads competitors.facebook from the profile and data/FB_competitors.csv (the owner's hand-in or numbers quoted in web search results; facebook.com is never fetched).",
     "For each outlier (3x+ its Page's usual reactions or views): the post link, format, length, line 1, why it worked (one line each).",
     "Names one angle we can do better and one we must not copy (originality, FP-14)."],
    ["Every outlier has its index and a link.", "Why-lines name format, topic or hook, not luck."],
    ["Raw counts across Pages of different sizes.", "Copying a caption or a clip."],
    "No scraping, no logged-in tools, no downloading their videos.", "@/research/FB_research_{date}.md (## Competitor Pages)", "## Competitor Pages\n| Page | Post | Outlier x | Why | Our angle |",
    ("Looks at what works on Pages like yours.", "5-10 Pages at setup (onboarding fb_competitors).", "In Monday's brief.", "None.", "-"),
    gd=["GD-F01"], knowledge=[[FBR, "N16 judge topics by outliers"], [F2, "section 3"]], prio="5", code_check="research_check.py")

add(6, "audience-questions", "Audience Questions", "fb-researcher",
    "collect the questions our audience asks (our comments and Messenger from Python, the owner's search-suggestion hand-in, web search), in their own words, to become posts, answers and episode questions",
    "Share of posts built on a real audience question; their views per post against the median.",
    [["Weekly research", "research-weekly", "Monday 09:15", "1 a week"], ["Comments", "comments", "11:15 and 19:15", "with each run (fb-community)"]],
    ["Reads research/FB_audience_questions_*.md (the community agent's de-identified question list: question text and source type only; fb-researcher may not read community/) and the owner's search-suggestion hand-in.",
     "Lists 5-10 questions in the audience's words with the source type (comment, message, search).",
     "Marks which guest, clip or text post could answer each one."],
    ["5+ questions, each with a source type.", "No personal data in the research file."],
    ["Inventing questions.", "Copying a commenter's name or handle."],
    "No personal data outside community/.", "@/research/FB_research_{date}.md (## Audience questions)", "## Audience questions\n- <question> (comment)",
    ("Collects what your audience asks.", "Nothing.", "Questions in the brief and in posts.", "None.", "-"),
    gd=["GD-F01", "GD-F06"], knowledge=[[F3, "answer-style posts"], [FB, "section 4"]], prio="5", code_check="research_check.py")

add(7, "page-audit", "Page Auditor and Reviewer", "fb-auditor",
    "audit the Page at the start and every 90 days (fields, category, about, action button, pinned post, Page status) and review every plan and draft before the owner sees it",
    "Share of reviewed items that later passed the owner without changes; Page fields complete; drafts caught before the owner.",
    [["First audit", "first-audit", "Day one", "1"], ["Plan review", "plan-review", "Sunday 12:15", "1 a week"], ["Draft review", "draft-review", "Tuesday 12:15", "1 a week"],
     ["90-day audit", "audit-90", "every 90 days", "1"]],
    ["First audit: reads data/FB_page_status.json (category, about, link, followers), the last 20 posts (data/FB_posts.csv) and the profile; checks against PLAYBOOK §1 and §4 (category Podcast or Media, the niche word in the name or about, the action button to the episode link, a pinned Featured post).",
     "Writes the Page changes as owner steps (Page settings are the owner's: Meta Business Suite), never as something the team does.",
     "Review: reads the skill that made the work (its section 8) and the knowledge it names; runs the checker; writes 'Verdict: PASS|FAIL' with PREDICTED GOOD/BAD lines and rule IDs.",
     "A FAIL lists each fix as 'Fix: <what> (<rule ID>)'; one rewrite, then the FB Manager escalates."],
    ["One verdict line; every FAIL has a Fix with a rule ID.", "The review quotes the checker result.", "The audit's Page changes are owner steps.", "No new content written by the reviewer."],
    ["Passing a plan above the ramp's cap.", "Reviewing without the skill's checks.", "Rewriting the work instead of sending it back."],
    "No rewriting others' work. No approving for the owner. No Page setting changed by the team.",
    "@/audits/FB_audit_{date}.md; @/checks/FB_plan_review_{date}.md; @/checks/FB_draft_review_{date}_<n>.md",
    "# <review> — <date>\nVerdict: PASS|FAIL\nPREDICTED GOOD: <line> (<rule ID>)\n- Fix: <what> (<rule ID>)",
    ("Checks every plan and draft before you see it, and audits your Page.", "Nothing.", "A list of Page settings to change (yours to do) and cleaner packs.", "Your yes for Page changes.", "A second FAIL goes to you through CUE."),
    gd=["GD-F08", "GD-F09"], knowledge=[[FB, "the digest"], [F3, "S-1 Page fields"], [F1, "section 5 Page status"], [GB, "good and bad examples"]],
    code_check="verdict_check.py; compliance_check.py on the audit", prio="3")

add(8, "content-strategy", "Content Strategist", "fb-manager",
    "set the month's pillars (about three topic buckets the Page is known for) and the 70/20/10 mix (educational, engagement, direct asks), from the numbers and the research",
    "Share of posts inside the pillars; views per post by pillar against the median; non-follower share.",
    [["Pillars", "pillars-monthly", "Last Sunday 14:15", "1 a month"], ["Weekly plan", "weekly-plan", "Sunday 10:15", "1 a week"]],
    ["Reads the growth and reels reports (FB-28/29: '## For FB-08'), the research brief and the profile's niche.",
     "Keeps about three pillars (niche consistency helps classification, F1 F7); retires one only on evidence.",
     "Sets the mix: about 70% educational, 20% engagement, 10% direct asks; no direct asks in the first 8-12 weeks (FP-11).",
     "Writes one experiment for the month (a format, a length, a slot), with how it is judged."],
    ["Three pillars with the evidence for each.", "The mix stated and kept in the plan.", "One experiment with its measure."],
    ["Pillars that change every week.", "A mix heavy on asks before the Page has an audience."],
    "No boosts or ads (FD-06).", "@/plans/FB_pillars_{date}.md", "## Pillars\n1. <pillar>: <why> (<evidence file>)\n## Mix\n## Experiment",
    ("Decides the 3 topics your Page stands for this month.", "Nothing.", "The month's pillars through CUE.", "Your yes (pillars, 35 days).", "-"),
    gd=["GD-F02"], knowledge=[[F2, "section 4 mix and cadence"], [F1, "F7 niche consistency"], [SP, "strategist playbook"]], prio="5")

add(9, "crosspost-plan", "Crosspost Plan", "fb-clip-finder",
    "decide which Instagram reels, YouTube Shorts and long cuts of the same episode go to Facebook, with which Facebook-native caption and on which day; never the identical file twice on the Page",
    "Facebook posts per episode from the shared clip list; zero duplicate uploads; views per crossposted clip against Facebook-only clips.",
    [["Clip picks", "clips", "a new transcript", "1 per episode"], ["Weekly plan", "weekly-plan", "Sunday 10:15", "1 a week"]],
    ["Reads episodes/<episode>/shared_clips_instagram.md and shared_clips_youtube.md (copied by tools/transcribe.py) and our own board/published.csv.",
     "Picks the clips that fit Facebook (topic-first, explanatory, older professional audience), with a different day from Instagram's for the same moment.",
     "Native upload through Postiz with a Facebook caption; Instagram's 'Share to Facebook' stays off (FD-02).",
     "A repost of a winner only as a re-cut with a new opening and a new caption, never the same file (FP-14)."],
    ["Every crosspost has its own Facebook day and caption plan.", "No file named that already went out on the Page."],
    ["Pasting the Instagram caption.", "The same clip on Instagram and Facebook on the same day."],
    "No cutting (D-21); no identical re-upload.", "@/clips/{episode}.md (## Crosspost)", "## Crosspost\n- Pick 1 is Instagram's Tuesday reel: Facebook Thursday, own caption",
    ("Chooses which of your Instagram and YouTube clips also go to Facebook.", "Nothing.", "Inside the clip picks and the plan.", "Part of the plan approval.", "-"),
    gd=["GD-F04"], knowledge=[[FB, "section 8 crossposting"], [FBR, "N4, N5 reposts"], [RP, "repurposing"]], prio="3", code_check="script_check.py")

add(10, "content-planning", "Content Calendar", "fb-manager",
    "plan the week: every slot with day, time, region, kind, topic, source and pillar, inside the ramp's cap and the posting window, with the crosspost plan and the owner's to-dos",
    "Plan approved the first time; planned slots filled; posts inside the ramp.",
    [["Weekly plan", "weekly-plan", "Sunday 10:15 + first run", "1 a week, one rewrite after a FAIL"]],
    ["Reads the pillars, the research brief, the clip picks, last week's numbers and the prompt's ramp line (fb.ramp).",
     "Writes the 'Ramp: <n> a day' line and never more feed posts in a day than that (stories do not count, FD-01).",
     "Slot table | # | Day | Time | Region | Kind | Topic | Source | Pillar |, times inside the posting window, at least 2 h between feed posts of one region (FP-12).",
     "Kinds: reels, one full episode per episode as a native video (FD-03), text and background posts, quote cards and albums, stories 3-5 days a week.",
     "One 'Experiment:' line; '## Crosspost plan'; '## Last week's verdicts'; '## Owner to-dos' (Groups by hand, Page settings); '## Counter-point / risk'.",
     "Runs plan_check.py and fixes every FAIL."],
    ["plan_check.py passes.", "The ramp line is this week's cap.", "One full episode per episode.", "Owner to-dos list the Groups work (no API)."],
    ["A plan that ignores the ramp.", "Two feed posts of one region an hour apart.", "No source for a slot."],
    "No boosts or ads; no Group posting by the team.", "@/plans/FB_plan_{date}.md",
    "# Weekly Plan — FB-10 — <YYYY-Www>\nRamp: 3 a day\n| # | Day | Time | Region | Kind | Topic | Source | Pillar |\nExperiment: ...",
    ("Plans every Facebook post of the week.", "Nothing.", "The week's plan through CUE on Sunday.", "Your yes (until next Sunday).", "-"),
    gd=["GD-F02"], knowledge=[[F2, "section 4 timing and cadence"], [FB, "section 9"]], prio="3", code_check="plan_check.py")

add(11, "timing", "Timing per Region", "fb-researcher",
    "run the slot test per region from the profile (weekday mornings in each region's own time first), then switch to the Page's own active-audience data after 4 weeks",
    "Views per post by slot against the median; the share of posts in the region's best slot.",
    [["Weekly research", "research-weekly", "Monday 09:15", "1 a week"]],
    ["Reads platforms.facebook.regions (or the audience regions) and the account timezone.",
     "Weeks 1-4: weekday morning tests per region in that region's own time, converted to the account's timezone; avoid Saturday (F2 §4).",
     "After 4 weeks: reads data/FB_posts.csv by hour and the owner's Meta Business Suite 'audience active' screenshot when given.",
     "Writes '## Timing' with 2-4 slots per region and the evidence."],
    ["Slots are in the account's timezone and inside the posting window.", "Evidence for every change after week 4."],
    ["Copying another region's slot.", "Changing slots every week without data."],
    "No slot outside the posting window.", "@/research/FB_research_{date}.md (## Timing)", "## Timing\n| Region | Slot (account time) | Why |",
    ("Finds when each audience region is on Facebook.", "Optional: a screenshot of Meta Business Suite's audience-active chart.", "Slot advice in the brief and the plan.", "Part of the plan approval.", "-"),
    gd=["GD-F01", "GD-F02"], knowledge=[[F2, "section 4 timing"], [FB, "section 9"]], prio="5", code_check="research_check.py")

add(12, "collab-partners", "Collab Partners", "fb-manager",
    "list the guests' and partners' Pages worth a Collab post and get each guest's permission recorded through CUE before any invite (D-10); the invite itself is Python's, after the post is live",
    "Collab invites accepted; combined views of Collab posts against the median; zero invites without permission.",
    [["Packaging", "packaging", "Daily 14:15", "each guest post"], ["Collab invite (Python)", "collab-invite", "Hourly", "max 10 a day (FF-11)"]],
    ["Reads the episode's guest, their Page id (the owner's or the guest's own words; never guessed), and board/fb_collab_permissions.csv (written by Python from the owner's answer).",
     "No permission recorded: the post has 'Collab invite: no' and fb_jobs asks the owner (FQ-...: did the guest agree?).",
     "Permission granted: the reel or video gets 'Collab invite: yes', 'Guest consent: yes', 'Collab page: <id>'; tools/fb_collab.py sends the invite after the post is live.",
     "Lists Collab partners (guests, partner Pages) for the month with why."],
    ["No 'Collab invite: yes' without a recorded permission.", "Page ids from the owner, never searched or guessed."],
    ["Inviting a Page because the guest seemed happy.", "Tagging a personal profile (only Pages can be collaborators or @mentioned via the API)."],
    "No invite by an agent; no Page id guessed.", "@/plans/FB_collabs_{date}.md (list) and the post headers",
    "## Collab partners\n| Guest | Page id | Permission | Post |",
    ("Lines up Collab posts with your guests' Pages, only when they agreed.", "Your answer when CUE asks whether a guest agreed (and their Page id).", "The question through CUE; the invite after the post is live.", "Your yes per guest (FQ-...).", "When a guest's permission is needed."),
    gd=["GD-F05"], knowledge=[[FBR, "N15 Collab posts"], [V, "#11 Reels API collaborators"], [FB, "section 6"]], prio="3",
    approvals=[["Guest permission", "The owner's own words through smm.cue done FQ-<id> yes|no (recorded in board/fb_collab_permissions.csv)"]])

add(13, "clip-picker", "Clip Picker", "fb-clip-finder",
    "pick the Facebook cuts from the shared clip list and the transcript of each episode: reels of 15-90 s (Reels API 3-90 s), at least one 60-90 s cut for the length test, and the full episode as one native video; the owner's model cuts, we name times only",
    "Facebook views per pick against the median; the length test's views per post by length.",
    [["Clip picks", "clips (a new transcript)", "within the hour", "1 per episode"]],
    ["Reads episodes/<episode>/transcript.txt and the shared clip lists (shared_clips_instagram.md, shared_clips_youtube.md).",
     "Picks 3-8 moments: one idea each, the topic clear in the first 2 s, a payoff inside the clip; reels 15-90 s.",
     "At least one 60-90 s cut (Reels over a minute are over half of watch time, F1 F6) and one 'full' row for the whole episode (FD-03).",
     "Each pick: In/Out from the transcript, length, kind, hook (HK-ID), search phrase.",
     "Never says 'we cut': the owner's model cuts the times into INPUT/02_EDITED/facebook (D-21)."],
    ["script_check.py passes (clips).", "Every time is in the transcript.", "One full row; at least one 60-90 s cut."],
    ["A pick that needs the previous minute to make sense.", "Third-party footage or another show's clip.", "Picking the same moment Instagram posts on the same day without a crosspost note."],
    "No cutting; no third-party clips (FC-12).", "@/clips/{episode}.md",
    "## Picks\n| # | From | In | Out | Length s | Kind | Hook | Search phrase |\n| F | episode | 00:00:00 | end | full | video | ... | ... |",
    ("Chooses the moments of each episode that work on Facebook, plus the full episode.", "Your recorded episode (INPUT/01_VIDEO).", "A pick list your model cuts from.", "None (your model's cuts come back for the pack).", "-"),
    gd=["GD-F04"], knowledge=[[CL, "clip rules"], [C7, "podcast clip examples"], [F1, "F6 lengths"], [HB, "FB column"]], prio="3", code_check="script_check.py")

add(15, "text-posts", "Text and Background Posts", "fb-writer",
    "write short text posts and background 'postcard' posts (130 characters or fewer on a background) from the episode: one takeaway, the search phrase in line 1, under 30 words",
    "Views and engagements per text post against the median (text posts still engage on Pages, F1 F11).",
    [["Drafts", "scripts", "Tuesday 10:15", "2-4 a week"], ["Packaging", "packaging", "Daily 14:15", "the approved drafts"]],
    ["Reads the plan's text slots and the clip picks (the quote and its time).",
     "Writes scripts/FB_text_<date>_<slug>.md: '## Post' (line 1 with the search phrase, at most 80 words, aim under 30) and '## Search phrase'; 'Background: <preset id>' only for 130 characters or fewer.",
     "Packaging turns each approved draft into a post file (Kind text, Media none, 'Draft: scripts/<file>').",
     "Runs script_check.py on the draft and pack_check.py on the post."],
    ["script_check.py and pack_check.py pass.", "One takeaway; a real line from the episode, with its time."],
    ["A text post that is only a link.", "A background on a long text."],
    "No links (FD-05); no bait.", "@/scripts/FB_text_{date}_<slug>.md; @/pack/{week}/{date}/post_<n>.md",
    "Kind: text\nBackground: none\n## Post\n<line 1 with the search phrase>\n## Search phrase",
    ("Writes short text posts from the episode.", "Nothing.", "Drafts on Tuesday, posts in the day's pack.", "Part of the pack approval.", "-"),
    gd=["GD-F03"], knowledge=[[F3, "C-2 text posts under 30 words"], [F1, "F11 formats"]], prio="3", code_check="script_check.py; pack_check.py")

add(16, "long-video-posts", "Full Episode and Long Cuts", "fb-writer",
    "write the post for the full episode (one native video per episode, FD-03) and the 3-5 minute expertise cuts: title, a caption that states what the viewer learns, chapters text",
    "Watch time per full video (video view time); views per post of long cuts against reels.",
    [["Packaging", "packaging", "Daily 14:15", "1 full episode per episode + long cuts"]],
    ["Reads the episode's transcript, the YouTube team's chapters when shared, and the clip picks' full row.",
     "Kind video; '## Title' (1-100 characters, the topic first, no hashtag); '## Caption' with the search phrase in line 1, 30-80 words; '## Chapters' MM:SS lines when useful.",
     "The host's name keywords and hashtags (FC-07); the episode link only when the month's allowance has room (FD-05).",
     "Runs pack_check.py and fixes every FAIL."],
    ["pack_check.py passes.", "Title and line 1 say the same promise.", "One full video per episode."],
    ["Uploading the YouTube description as the caption.", "Two full uploads of one episode."],
    "No cutting; no second full upload.", "@/pack/{week}/{date}/post_<n>.md (Kind: video)",
    "Kind: video\n## Title\n## Caption\n## Chapters\n00:00 <label>",
    ("Posts each full episode natively on Facebook, with a clear title.", "Your model's full episode file in INPUT/02_EDITED/facebook (name it with 'full').", "The post in the day's pack.", "Part of the pack approval.", "-"),
    gd=["GD-F03"], knowledge=[[F1, "F6 every video is a Reel, long ones too"], [FBR, "N12 expertise videos"], [FB, "section 2"]], prio="3", code_check="pack_check.py")

add(17, "seo-alt-text", "SEO, Hashtags, Mentions and Alt Text", "fb-writer",
    "make every post findable: the search phrase field, keywords with the host's name keywords, 0-3 CamelCase topic hashtags (never gambling tags), alt text on every image, @mentions of Pages only",
    "Posts with complete SEO fields (target 100%); search discovery views where Meta Business Suite shows them.",
    [["Packaging", "packaging", "Daily 14:15", "every post"]],
    ["Fills '## Search phrase', '## Keywords' (the phrase, related phrases, every host name keyword from the profile) and '## Hashtags' (0-3 topic tags + the host's name tags).",
     "Alt text on every photo and album: 1-2 sentences describing the image, never a keyword list (FP-08). For review and for the owner to paste in Meta Business Suite if he wants: neither Postiz's Facebook provider nor the Graph fallback sends it yet (V3 C-11).",
     "@mentions only of Pages that are in the content, at most 3; personal profiles cannot be mentioned through the API."],
    ["pack_check.py passes (hashtags, host names, alt text).", "No blocked hashtag family."],
    ["Hashtag walls.", "Alt text stuffed with keywords.", "An @mention of a person instead of a Page."],
    "No gambling or niche-pack blocked tags (FC-08).", "@/pack/{week}/{date}/post_<n>.md (## Search phrase, ## Keywords, ## Hashtags, ## Alt text)",
    "## Search phrase\n## Hashtags\n#Topic <name tags>\n## Keywords\n## Alt text",
    ("Makes every post findable in Facebook search and Meta AI.", "Nothing.", "Inside each post.", "Part of the pack approval.", "-"),
    gd=["GD-F03"], knowledge=[[F3, "H-1 hashtags, M-1 mentions, A-1 alt text"], [FB, "sections 4-6"]], prio="3", code_check="pack_check.py")

add(18, "image-cards", "Quote Cards and Albums", "fb-writer",
    "brief quote cards and albums on a 4:5 canvas from the episode's real frames and real quotes; CUE renders them locally with HyperFrames, nothing generated",
    "Engagements per card and album against the median.",
    [["Drafts", "scripts", "Tuesday 10:15", "1-3 a week"], ["Cover briefs", "cover-briefs", "Daily 13:15", "with new frames"]],
    ["Reads media/<video>/frames/INDEX.md (real frames) and the clip picks (the quote and its time).",
     "Writes scripts/FB_card_<date>_<slug>.md: '## Card text' (at most 20 words, 3 lines), '## Frame' (a real frame file or 'none: text only'), '## Caption', '## Search phrase', '## Alt text'.",
     "CUE renders the card (HyperFrames, local only) into designs/<folder>/slide_NN.png; the post names that file as Media (Kind photo or album)."],
    ["script_check.py passes.", "The quote is word for word from the transcript, with its time.", "Real frames only (FC-11)."],
    ["A made-up quote.", "A stock or AI face."],
    "No generated faces; never `hyperframes share` or a cloud render.", "@/scripts/FB_card_{date}_<slug>.md",
    "## Card text\n## Frame\nmedia/<video>/frames/<file>.jpg\n## Caption\n## Search phrase\n## Alt text",
    ("Designs quote cards from real lines and real frames of your episode.", "Nothing.", "Card briefs; the rendered card in the pack.", "Part of the pack approval.", "-"),
    gd=["GD-F03"], knowledge=[[F3, "section 3 V-3 4:5 canvas"], [F1, "F11 images still engage"]], prio="4", code_check="script_check.py")

add(19, "cover-brief", "Cover Brief", "fb-writer",
    "pick each reel's and video's cover from the video's own frames: exact faces, guest and host together podcast-style, shoulders not cut, idle and lightly smiling (never mid-speech), at most 3 words of cover text",
    "Views per reel with a picked cover against those without; zero covers with a changed face.",
    [["Cover briefs", "cover-briefs (new frames)", "Daily 13:15", "1 per new video"]],
    ["Reads media/<video>/frames/INDEX.md (tools/cover_frames.py: real frames every 20 s for a clip, 90 s for an episode).",
     "Picks 1-2 frames per video with both people in view, shoulders in, idle and lightly smiling; never mid-speech or awkward.",
     "Cover text at most 3 words; never changes, swaps or invents a face (FC-11).",
     "Writes the owner step: set the cover in Meta Business Suite when Postiz has no cover field, and recheck both faces."],
    ["compliance_check.py passes.", "Every frame named exists in media/<video>/frames/."],
    ["A frame with eyes closed or mouth open mid-word.", "Cropping a shoulder or a face."],
    "No face changes; no AI-generated covers.", "@/designs/FB_covers_{date}.md",
    "## Frames picked (real frames only, FC-11)\n| Frame | Who | Why |\n## Cover text\n## Owner step",
    ("Picks a real, natural frame of you and your guest for every cover.", "Nothing.", "Cover briefs with the frame named.", "You set or check the cover in Meta Business Suite.", "-"),
    gd=["GD-F03"], knowledge=[[F3, "covers"], [FB, "section 10 cover tests"]], prio="4", code_check="compliance_check.py")

add(20, "stories", "Stories", "fb-writer",
    "plan Stories on 3-5 days a week (a photo, or a video of 60 s or less, each its own story) from the week's posts; stories cannot be scheduled in Meta's API, so Postiz posts them just in time",
    "Stories on 3-5 days a week; story replies (Messenger) per story.",
    [["Drafts", "scripts", "Tuesday 10:15", "1 plan a week"], ["Packaging", "packaging", "Daily 14:15", "1 story post a day at most"]],
    ["Writes scripts/FB_story_<date>_<slug>.md: 'Media: photo|video', '## Frames' (1-5 items, 10 words or fewer each).",
     "Packaging: one post per story (Kind story, one media, ## Keywords); a media file already used in a published post is not reused as a story (FF-05).",
     "Stories do not count in the ramp's feed posts; one story slot a day."],
    ["script_check.py passes.", "Video stories 60 s or less."],
    ["A story with a link sticker to an external site (FD-05).", "Reusing a published post's media."],
    "No story links outside the allowance.", "@/scripts/FB_story_{date}_<slug>.md; @/pack/{week}/{date}/post_<n>.md (Kind: story)",
    "Media: photo\n## Frames\n- <10 words or fewer>",
    ("Plans short Stories for 3-5 days a week.", "Nothing.", "Story posts in the day's pack.", "Part of the pack approval.", "-"),
    gd=["GD-F03"], knowledge=[[FB, "section 9 cadence"], [F2, "stories 3-5 days"]], prio="4", code_check="script_check.py")

add(21, "media-format-check", "Media Format Check", "fb-auditor",
    "check every post's media against Facebook's specs before the owner sees it: Reels 3-90 s and 9:16, stories 60 s, cards 4:5, full videos wide or 4:5, burned-in captions, the AI label flag",
    "Posts refused at publish for a media reason (target 0).",
    [["Pack review", "pack", "Daily 16:15", "every post"]],
    ["Reads the media facts the publisher's media_spec gives (fb.media_spec: duration, ratio, fps, size) and the post's Kind.",
     "A reel over 90 s becomes Kind video; a horizontal clip is never a reel (FF-03).",
     "Checks the owner's model burned in captions (one line, about 5 words, below the face; CL-44) on a frame.",
     "AI-made or AI-changed realistic media: 'AI media: yes' (Meta's label, made_with_ai) (FC-05)."],
    ["Every post's Kind fits its media.", "AI media marked."],
    ["Letting a 2-minute vertical clip go as a reel through the API.", "Missing the AI label."],
    "No re-encoding or cutting by the team (CUE may reformat with cm-ffmpeg-format, never cut).", "@/checks/FB_pack_{date}.md (media lines)",
    "post_<n>.md: media OK (reel 38 s 9:16) | FAIL (FF-03 95 s: Kind video)",
    ("Checks every clip and image fits Facebook's limits.", "Nothing.", "Only cleaner packs.", "None.", "-"),
    gd=["GD-F09"], knowledge=[[FB, "section 12 limits"], [CL, "CL-44 captions"], [V, "#11 Reels specs, #28 AI labels"]], prio="3", code_check="pack_check.py; the publisher's media_spec")

add(22, "publishing", "Publisher (Python) and Posting Rules", "fb-manager",
    "know and watch how approved posts go out: Postiz just in time (D-20, D-24a), the Graph API fallback only with the owner's yes (FD-07), the ramp's daily slots, the sleep guard (D-31), PAUSE; agents never send",
    "Approved posts out at their slot (target 100%); zero posts without a yes; zero duplicates.",
    [["Publish (Python)", "publish-due or api-publish", "Hourly", "the ramp's cap a day"], ["Collab invite (Python)", "collab-invite", "Hourly", "max 10 a day"]],
    ["Reads board/published.csv, postiz_log.csv, fb_api_log.csv and the report's Problems.",
     "Postiz (default): a post is handed over about 90 minutes before its slot, only with a valid yes for that exact version and its media (D-24a); Postiz posts it (feed, photos, /videos, stories).",
     "Graph API fallback (sender api): feed, photo, album and video scheduled with scheduled_publish_time (10 min to 30 days: /feed's strict limit; /videos allows 6 months, 30 days is used for all); reels and stories in the hour before the slot (no API scheduling).",
     "The ramp: the publisher gives at most the day's cap of slots, 15 minutes after the window's even slots (IG :00, FB :15, YT :30).",
     "PAUSE stops every sender; the sleep guard holds hand-offs while the PC may sleep (D-31)."],
    ["Every send in the logs has an owner yes.", "No version sent twice; one media file, one upload."],
    ["Sending by hand around the guards.", "Both senders on at once."],
    "Agents never get Postiz, tokens or the Graph API.", "@/board/updates/{date}.md (publishing lines)", "- Posts out: <n> of <n>; waiting: <n>; refused: <n> (why)",
    ("Explains how your approved posts go out, and watches it.", "Nothing.", "Publishing lines in the daily update.", "Your pack yes is all it needs.", "A refused post the same day."),
    gd=["GD-F05"], knowledge=[[FB, "section 12"], [V, "#11"]], prio="2")

add(23, "post-check", "Post Check", "fb-auditor",
    "after posting, check each post went live as approved: the live link, Facebook's copyright and originality result, a post held or refused at its slot, the wrong format",
    "Problems found the same day (target 100%).",
    [["Daily update", "daily-update", "20:45", "1 a day"]],
    ["Reads board/published.csv (the live link Postiz reported, or the Graph API object id), the report's Problems and data/FB_page_status.json.",
     "A post refused at the slot, a copyright hold or an originality warning: a P1 line for the FB Manager (never resent automatically).",
     "Lists what went live, what is late (sleep, PAUSE) and what waits."],
    ["Every refused post named with its reason."],
    ["Calling a held post 'live'."],
    "No resending; no deleting.", "@/board/updates/{date}.md (post check lines)", "- post_<n>.md: live <link> | refused: <why> (P1)",
    ("Checks every post went live the way you approved it.", "Nothing.", "Post check lines in the daily update.", "None.", "A copyright or refused post at once."),
    gd=["GD-F09"], knowledge=[[F1, "F3 originality"], [FB, "section 10"]], prio="3")

add(25, "messenger-response", "Messenger Replies", "fb-community",
    "draft replies to new Messenger messages from approved templates, only while the 24-hour standard window from the person's last message is open (no Human Agent tag, FD-04); the owner says yes, then the Graph API sends that exact text",
    "Messages answered inside 24 h (target 90%+); leads moved to a call or an email the owner chose; zero sends outside the window.",
    [["Messenger", "messenger (new messages)", "11:15, 15:15, 19:15", "3 a day"]],
    ["Reads community/dms_new.csv and items_seen.csv (tools/community_collect.py), TEMPLATES.md and the profile's lead rules.",
     "Labels each: question, lead, praise, criticism, spam, sensitive, other.",
     "Drafts (kind dm, target = the sender's Page-scoped id, received = their LAST message's time as collected) only when the window will still be open when the owner can answer: at most 300 characters, from a template.",
     "Outside the window: no draft; a line for the owner to answer by hand in Meta Business Suite.",
     "Sensitive: no draft, 'flag: P1'. Lead: 'flag: lead' (FB-26)."],
    ["community_check.py passes.", "Every draft's received time is the collected last message.", "No draft for a closed window."],
    ["Using a message tag to reply after 24 h.", "Asking for a phone number or payment."],
    "No sending; no links; no prices.", "@/community/FB_dm-drafts_{date}_{time}.md",
    "## item <message id>\nkind: dm\ntarget: <sender id>\nreceived: <last message time>\nlabel: lead\ntemplate: T-04\ndraft: ...\nflag: lead",
    ("Drafts replies to your Page's Messenger messages inside Meta's 24-hour window.", "A yes or no to each draft.", "Drafts three times a day in CUE's list.", "Your yes for every reply.", "Sensitive messages at once."),
    gd=["GD-F06"], knowledge=[[FB, "section 12 Messenger"], [F1, "section 4"]], prio="3", code_check="community_check.py", model="haiku",
    approvals=[["Each reply", "Owner yes for that exact text; refused after the 24-hour window"]])

add(26, "lead-tagging", "Lead Tagging", "fb-community",
    "tag business leads from comments and Messenger into the account's private lead file (never in git), with who they are and what they asked, for the owner's follow-up",
    "Leads tagged within a day; leads the owner followed up.",
    [["Comments and Messenger", "comments, messenger", "with each run", "-"]],
    ["Applies the profile's 'what counts as a lead' rules.", "Writes leads/FB_leads_<date>.md: the item id, what they asked, score 1-3, the reply draft id; no phone or email copied.",
     "Leads reach the owner through CUE's report; the profile's leads_to says where else."],
    ["Every lead has a reason and a score.", "No contact data copied."],
    ["Tagging every praise as a lead."],
    "No contact data in any tracked file; never in git.", "@/leads/FB_leads_{date}.md", "| Item | Asked | Score | Draft |",
    ("Spots business enquiries in your comments and messages.", "Nothing.", "Leads in the report.", "None.", "Same day for a score-3 lead."),
    gd=["GD-F06"], knowledge=[[FB, "section 1"]], prio="4", model="haiku")

add(27, "metrics-collector", "Metrics Collector (Python)", "fb-analyst",
    "collect the Page's and each post's numbers twice a day from the Graph API Insights (views, unique views, follows, engagements, video view time; no impressions since v25), so every report quotes code-written numbers",
    "Data complete twice a day (target 100%); gaps written with the reason.",
    [["Collect (Python)", "collect-facts", "06:45 and 18:45", "2 a day"]],
    ["tools/fb_collect.py writes data/FB_page.csv, data/FB_posts.csv (D1/D7/D28 snapshots), data/FB_page_status.json and hive/facts.json.",
     "A metric the API refuses is empty ('not available' in the reports), never 0.",
     "The analyst reads these files; nobody types numbers."],
    ["The collector ran twice today or the gap is in Problems."],
    ["Writing a number from Meta Business Suite into data/ by hand."],
    "Agents never write data/.", "@/data/FB_*.csv (Python)", "data/FB_posts.csv: post_id, created_time, kind, length_s, snapshot, views, ...",
    ("Collects your Page's numbers twice a day.", "The Page token once (login).", "Numbers in every report.", "None.", "Problems if the token or a permission is missing."),
    gd=["GD-F11"], knowledge=[[F1, "section 4 metrics"], [FB, "section 10"]], prio="5")

add(28, "reels-performance", "Reels and Length Test", "fb-analyst",
    "judge each reel and video by views, non-follower share where shown, watch time and shares, and run the length test (under 30 s, 30-60 s, 60-90 s, full) to tell the clip picker and the writer what to change",
    "A clear length winner after 6+ posts per length; changes the picker made from it.",
    [["Reels check", "reels-performance", "Thursday 13:15", "1 a week"]],
    ["Starts from the Python numbers block (reels, lengths, posts); explains, never retypes numbers.",
     "Findings, why, data gaps, '## For FB-13' (lengths and moments) and '## For FB-14' (line 1 patterns), '## Feedback into captions'."],
    ["analytics_check.py passes.", "No ranking by raw counts; index against the Page's median."],
    ["Naming a winner with fewer than 6 posts per length."],
    "No numbers outside the block.", "@/analysis/FB_reels_{date}.md", "# Reels and length test — FB-28 — <date>\n<numbers block>\n## Findings\n## Feedback into captions",
    ("Tells the team which clip lengths and openings work on your Page.", "Nothing.", "A Thursday report.", "None.", "-"),
    gd=["GD-F07"], knowledge=[[F1, "F2, F6"], [FB, "section 10"], [DC, "diagnosis checklist"]], prio="5", code_check="analytics_check.py")

add(29, "growth-weekly", "Growth Tracker (weekly and 28-day)", "fb-analyst",
    "report the week's and every 28 days' growth: views per post by kind, follows, the ramp's stage, topics judged against competitor outliers first; feeds the plan and the pillars",
    "The ramp moves up only while views per post hold (FD-01); the 90-day goal on track.",
    [["Growth", "growth-weekly", "Friday 10:15", "1 a week"], ["28-day review", "review-28", "every 28 days", "1"]],
    ["Starts from the Python numbers block (page, posts, competitors, lengths).",
     "Findings, why, data gaps, '## For FB-08' and '## For FB-10', '## Feedback into captions', counter-point, next step."],
    ["analytics_check.py passes."], ["Growth claims without the block's numbers."],
    "No numbers outside the block.", "@/reports/FB_growth_{date}.md; @/reports/FB_review28_{date}.md",
    "# Growth weekly — FB-29 — <date>\n<numbers block>\n## Findings\n## Feedback into captions",
    ("Reports your Facebook growth every Friday and every 28 days.", "Nothing.", "The Friday report through CUE.", "None.", "-"),
    gd=["GD-F07"], knowledge=[[FBR, "N16 28-day cycle"], [F2, "growth"]], prio="5", code_check="analytics_check.py")

add(30, "page-health", "Page Health", "fb-analyst",
    "check the Page's health every week: fields, the link allowance used (FD-05), the token's scopes, any originality, copyright or recommendation warning, the follower count trend",
    "Warnings caught the week they appear (target 100%).",
    [["Page health", "page-health", "Monday 12:15", "1 a week"]],
    ["Starts from the Python numbers block (health, page): Page fields, links this month, the link allowance.",
     "Reads board/fb_token.json (missing scopes) and the report's Problems.",
     "Writes '## For FB-07' (Page fields to fix: owner steps) and a P1 line for any warning."],
    ["analytics_check.py passes.", "Every warning has an owner step."], ["Missing a link allowance at 2 of 2."],
    "No Page change by the team.", "@/analysis/FB_page_health_{date}.md", "# Page health — FB-30 — <date>\n<numbers block>\n## Findings\n## For FB-07",
    ("Checks your Page is healthy and within Facebook's limits every Monday.", "Nothing.", "A Monday line; warnings at once.", "Page changes are yours to make.", "A warning at once."),
    gd=["GD-F08"], knowledge=[[F1, "section 5 Page status"], [V, "#8-#9 links"]], prio="5", code_check="analytics_check.py")

add(31, "upskill-feedback", "Weekly Upskill and Feedback Loop", "fb-manager",
    "once a week, turn the analysts' findings and the reviews' rejections into proposals: caption rules, checker limits, skill changes, the ramp (the owner approves; a person applies)",
    "Proposals accepted; repeated mistakes that became a checker rule.",
    [["Upskill", "upskill", "Monday 15:15", "1 a week"]],
    ["Reads '## Feedback into captions' and '## For FB-xx' of the week, the lessons files and board/errors.csv.",
     "Proposes at most 3 changes, each with the evidence file and the exact text change.", "Never edits a skill, a rule or a checker itself."],
    ["Every proposal cites the analysis file.", "At most 3 a week."], ["Proposing changes without evidence."],
    "No change without the owner's yes.", "@/board/upskill/{date}.md", "## Proposal 1\nEvidence: <file>\nChange: <skill/rule>: <old> -> <new>",
    ("Turns the week's numbers into better rules for the team.", "Nothing.", "Up to 3 proposals a week through CUE.", "Your yes for each.", "-"),
    gd=["GD-F07"], knowledge=[[RR, "retention rules"], [SP, "strategist"]], prio="6")

DELIV = [
 ["GD-F01", "Weekly research brief", "Trends, hooks, search phrases, competitor Pages, audience questions, timing, platform changes", "Monday 14:15", "FB-00", ["FB-01", "FB-02", "FB-03", "FB-04", "FB-05", "FB-06", "FB-11"], "Read (optional)", "CUE report"],
 ["GD-F02", "Weekly plan and calendar", "Slots per region inside the ramp's cap, kinds, pillars 70/20/10, one experiment, crosspost plan, owner to-dos", "Sunday 12:15 (after the plan review)", "FB-10", ["FB-08", "FB-09", "FB-11", "FB-07"], "Approve (yes lasts until next Sunday)", "CUE message (smm.approve --platform facebook)"],
 ["GD-F03", "Daily post pack", "One file per post: reels, full episode video, text, photo and album posts, stories, each with caption, search phrase, hashtags, keywords", "Daily 16:15 review, then CUE", "FB-00", ["FB-14", "FB-15", "FB-16", "FB-17", "FB-18", "FB-19", "FB-20", "FB-21"], "Approve the day's pack in CUE's one combined list (ONE CPK id, D-32)", "CUE + Drive INPUT/02_EDITED/facebook"],
 ["GD-F04", "Clip picks per episode", "FB picks from the shared clip list: reels 15-90 s, one 60-90 s cut, the full episode", "When a transcript lands", "FB-13", ["FB-09", "FB-03"], "None (your model cuts the times)", "Internal + your model"],
 ["GD-F05", "Published posts", "Approved posts at their slots (Postiz; Graph API fallback only with your yes), Collab invites with permission", "At the slots", "FB-22", ["FB-23", "FB-12"], "Nothing beyond the pack yes", "Activity log"],
 ["GD-F06", "Community", "Comment and Messenger reply drafts, lead tags", "Twice a day (Messenger three times)", "FB-24", ["FB-25", "FB-26", "FB-06"], "Yes for each reply", "CUE"],
 ["GD-F07", "Weekly Facebook report", "Views per post by kind and length, Page growth, competitor outliers, feedback into captions", "Friday 10:15 (+ 28-day review)", "FB-29", ["FB-27", "FB-28", "FB-30", "FB-31"], "Read", "CUE report"],
 ["GD-F08", "Page health", "Page fields, link allowance used, token scopes, originality or copyright warnings", "Monday 12:15", "FB-30", ["FB-07", "FB-27"], "Owner steps for Page settings", "CUE"],
 ["GD-F09", "Reviews", "Plan, draft and post-check reviews with rule IDs", "With each item", "FB-07", ["FB-21", "FB-23"], "None", "Internal"],
 ["GD-F10", "Daily update", "5 lines: posts out and waiting, numbers, the ramp line, owner steps, alerts", "Daily 20:45 (arrives about 21:05)", "FB-00", [], "Read", "CUE"],
 ["GD-F11", "Data", "Numbers for every report, gaps with reasons", "Twice a day", "FB-27", [], "The Page token (one-time)", "CUE (Problems if missing)"],
]

out = {"version": "0.1.0", "note": "Single source for 05_Facebook/skills/fb-*.md and team/*.md. Edit team/src/roster_src.py , then run it and python3 05_Facebook/tools/build_team_docs.py",
       "deliverables": DELIV, "agents": dict(sorted(R.items()))}
Path(__file__).resolve().parents[1].joinpath("roster.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(R), "skills")
