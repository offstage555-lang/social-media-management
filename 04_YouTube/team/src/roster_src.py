"""Source of team/roster.json (run: python3 04_YouTube/team/src/roster_src.py). Kept as Python so the 34 job specs
stay readable; the JSON is what every tool reads. Account facts never appear here (D-27)."""
import json
from pathlib import Path

K = "02_Common_Teams/knowledge/"
YT = K + "platforms/YOUTUBE.md"
A1, A2, A3, A4 = (K + "research/youtube/" + f for f in ("A1_algorithm.md", "A2_growth.md", "A3_packaging_seo.md", "A4_podcast_b2b.md"))
RYP, YSE = K + "research/youtube/R2_yt_packaging_b2b.md", K + "research/youtube/R2_yt_shorts_editing.md"
HB, RR, DC, SP, CL = K + "hooks/HOOK_BANK.md", K + "retention/RETENTION_RULES.md", K + "retention/DIAGNOSIS_CHECKLIST.md", K + "retention/STRATEGIST_PLAYBOOK.md", K + "clips/CLIP_RULES.md"
GB, C7, C8 = K + "library/GOOD_BAD_EXAMPLES.csv", K + "research/cross_platform/round3_good_bad/C7_podcast_clips.md", K + "research/cross_platform/round3_good_bad/C8_longform.md"
V = K + "research/cross_platform/V_verification.md"

SYS = [["Account profile", "accounts/<a>/config.json + PROFILE.md (host names and name keywords, niche pack, timezone, posting window, channel)", "Yes"],
       ["Rules", "04_YouTube/rules/CONSTITUTION.md, PLAYBOOK.md, PLATFORM_FACTS.md; the niche pack's RULES.md", "Yes"],
       ["Lessons", "@/board/lessons/<agent>.md", "If it exists"]]
LEARN = ["Reads its lessons file before every job; a rejection with a rule ID becomes a lesson line.",
         "The weekly upskill (YT-33) may propose a change to this skill; only the owner's yes applies it."]
ESC = [["Missing input", "YT Manager (NEED, never guessed)", "Same run"], ["P1 (legal, policy strike, token leak)", "YT Manager -> CUE -> owner", "At once"]]
SKIP = "Skips at 0 tokens when its input did not change (skip_if_unchanged) or its quiet NEED is false."
LIMITS = "Shared AI budget with every platform: 3 AI runs a tick, 40 a day (D-07, smm.cue tick)."

R = {}


def add(i, skill, name, agent, why, kpi, runs, steps, done, mistakes, never, out_path, out_format, box, *, gd, knowledge=(), not_do=(),
        approvals=(("Output", "None: internal, reviewed by the YT Manager"),), own_in=(("Nothing", "-", "-"),), handoffs=(), escal=None,
        code_check="-", prio="3", sys_in=None, model="sonnet", hand=False):
    jid = f"YT-{i:02d}"
    R[jid] = {"id": jid, "skill": f"yt-{i:02d}-{skill}", "name": name, "agent": agent, "model": model, "prio": prio, "gd": list(gd), "kpi": kpi,
              "why": why, "runs": [list(r) for r in runs], "steps": list(steps), "done": list(done), "mistakes": list(mistakes), "never": never,
              "not_do": list(not_do), "out_path": out_path, "out_format": out_format.strip("\n").splitlines(), "box": dict(zip(("does", "give", "get", "approval", "tell"), box, strict=True)),
              "approvals": [list(a) for a in approvals], "own_in": [list(o) for o in own_in], "handoffs": [list(h) for h in handoffs],
              "escal": [list(e) for e in (escal or ESC)], "sys_in": [list(s) for s in (sys_in or SYS)], "knowledge": [list(k) for k in knowledge],
              "code_check": code_check, "skip": SKIP, "limits": LIMITS, "learning": LEARN, **({"hand": True} if hand else {})}


add(0, "team-management", "YouTube Manager", "yt-manager",
    "run the YouTube team end to end for one account, hold every team skill, review every output against the skill that made it, and report to CUE",
    "Weekly long video and its Shorts delivered on time (target: every week the owner records); every output reviewed with rule IDs; loops escalated within one run.",
    [["Hourly tick (Python, 0 tokens)", "smm.cue tick (SMM_PLATFORM=youtube)", "Every hour", "24 a day"], ["Research brief", "After Monday research", "Monday 14:30", "1 a week"],
     ["Upskill (proposals only)", "Schedule", "Monday 15:30", "1 a week"], ["Weekly plan (YT-19/20/21)", "Schedule", "Sunday 10:30", "1 a week"],
     ["Pack review (GD-Y03)", "After the day's packaging", "Daily 16:30", "1 a day, again after a rewrite"], ["Daily update", "Schedule", "20:30 (arrives about 21:05, the next hourly tick)", "1 a day"],
     ["Workflow, milestones, roadmap", "After the first audit and each 90-day audit", "on event", "-"]],
    ["Reads the profile, the rules, the runner state (board/runner_state.json), errors and the approvals waiting.",
     "For each review job, reads the skill of the agent that made the work (section 4 knowledge, section 8 checks) and reviews with rule IDs (agents/yt-manager.md section 5, review map).",
     "Pack review: one line per upload '<week>/<date>/post_<n>.md: PASS|FAIL <score> <rule IDs>'; FAIL needs the fix and the rule.",
     "Checks the host-name rule on every upload the host is in (tags, description, hashtags from the profile) and the thumbnail faces rule.",
     "Writes the daily update (5 lines: uploads, numbers, queue, owner steps from board/owner_steps.md, alerts) for CUE's report.",
     "Escalates: loop, token or OAuth expired, quota refused, audit lock (forced private), policy or legal risk, 48 h unanswered approvals.",
     "Coordinates with the Instagram manager through CUE: one clip list per episode, one combined report and one approval list."],
    ["Every review names the skill and rule IDs; no PASS without reading the output and its checker result.",
     "The daily update lists every owner step (Studio-only work) still open.", "Nothing reaches the owner that failed a checker.",
     "Escalations reach CUE the same run."],
    ["Approving work it did not open.", "Fixing an agent's work itself instead of sending it back with the fix.", "Letting a Short go out that repeats the long video's title word for word.",
     "Forgetting the owner steps Postiz and the API cannot do (end screens, Test & Compare, paid promotion)."],
    "No posting, sending or uploading. No approving for the owner. No changing a rule or a skill without the owner's yes.",
    "@/board/updates/{date}.md (daily-update); @/checks/YT_pack_{date}.md (pack); @/plans/YT_plan_{date}.md (weekly-plan); @/research/YT_brief_{date}.md; @/board/upskill/{date}.md; @/WORKFLOW.md",
    """# Pack review — YT-00 — <date>
2026-W01/2026-12-29/post_1.md: PASS score 8 (YP-04 title, HK-08 cold open, YC-06 host names ok)
2026-W01/2026-12-29/post_2.md: FAIL (YP-07 thumbnail text 5 words) Fix: 3 words at most""",
    ("Runs the whole YouTube team: decides which agent works when, checks every piece of work, fixes or sends it back, and reports to CUE.",
     "Nothing extra. Questions come to you through CUE.", "A 5-line daily update, the Monday research brief, the Sunday plan, the day's upload pack, the Friday report (all through CUE).",
     "It never approves for you: your yes goes through CUE for the plan, every upload pack, and any change to the team.",
     "P1 (policy, legal, login, quota, forced-private uploads): at once. Loops or approvals waiting 48 h: same day. Everything else: the daily update, due 20:30, which arrives at the next hourly tick (about 21:05; the ticks run at about :02-:05)."),
    gd=["GD-Y01", "GD-Y02", "GD-Y03", "GD-Y10"], prio="1-6 (runs the queue)",
    knowledge=[[YT, "the platform digest every review checks against"], [A1, "how reach works"], [RR, "retention rules RR-xx"], [HB, "hook IDs HK-xx"], [GB, "good and bad examples"]],
    approvals=[["Weekly plan", "Owner yes through CUE (smm.approve, kind plan)"], ["Upload pack", "Owner yes per upload or per day pack (D-23)"], ["Team or skill change", "Owner yes"]],
    handoffs=[["CUE", "Report, approvals, escalations"], ["IG Manager (through CUE)", "One clip list per episode; one calendar"]],
    code_check="verdict_check.py on every review; plan_check.py on the plan")

add(1, "trend-scout", "Trend Scout", "yt-researcher",
    "find what is rising in the account's niche on YouTube this week (topics, formats, interview angles) from official and public sources",
    "Share of planned topics that came from a rising trend and beat the channel median at D7.",
    [["Weekly research", "Schedule (research-weekly)", "Monday 09:30", "1 a week"]],
    ["Reads the profile's niche, audience regions and competitors.", "Searches public sources (YouTube search pages via the public API key when set, Google Trends, industry news, podcasts' public pages).",
     "Lists 3-6 trends with evidence (a URL each) and whether they are early, rising or peaked.", "Marks which trend fits a guest interview, a Short or a community post.",
     "Writes the '## Trends' section of the weekly research file."],
    ["Each trend has a URL and a stage (early, rising, peaked).", "At least one trend fits the next interview.", "No consumer-gambling or niche-pack blocked angle."],
    ["Listing evergreen topics as trends.", "Using view counts without the channel's own median (an outlier needs a baseline).", "Copying another show's clip instead of the angle."],
    "No scraping, no logged-in tools, no third-party clips (YSE N1).", "@/research/YT_research_{date}.md (## Trends)", "## Trends\n- <trend> (<stage>) [<n>]",
    ("Finds what is rising in your niche on YouTube this week.", "Nothing.", "Monday's research brief.", "None.", "Only in the brief."),
    gd=["GD-Y01"], knowledge=[[A2, "growth stages and what rises"], [A1, "exploration traffic by topic"], [YT, "section 1"]], prio="5", code_check="research_check.py")

add(2, "news-scout", "News and Platform Watch", "yt-researcher",
    "watch YouTube's own changes (policy, features, API, quota) and the niche's news, so the plan and the code stay correct",
    "Platform changes caught within one week of YouTube's announcement (target 100%).",
    [["Platform check", "Schedule (platform-check)", "Monday 11:30", "1 a week"]],
    ["Reads YouTube Official Blog, Creator Insider, the Help Center change log and the Data API revision history (public pages).",
     "Lists each change with its date and source, and what it changes for us (a rule, a checker limit, an owner step).",
     "Flags a change that touches a hard limit in rules/PLATFORM_FACTS.md (title length, tags, Shorts length, quota) as a proposal for the YT Manager.",
     "Reads the niche's news for interview angles (two lines each, source URL)."],
    ["Each change has a date and an official URL.", "A limit change is marked 'proposal for PLATFORM_FACTS'.", "Nothing older than 30 days is listed as new."],
    ["Treating a creator rumour as a platform fact.", "Missing the API revision history (quota and endpoint changes break the sender)."],
    "No editing rules or code: proposals only.", "@/board/platform_watch.md", "## YouTube changes\n| Date | Change | Source | What it changes for us |",
    ("Watches YouTube's own changes and the niche's news.", "Nothing.", "A line in the brief when something changes for us.", "A rule change needs your yes.", "Same day if a change breaks uploads."),
    gd=["GD-Y01"], knowledge=[[V, "verified platform facts (V #7 quota)"], [YT, "section 11-12"]], prio="6")

add(3, "hook-research", "Hook and Cold-open Research", "yt-researcher",
    "find the cold opens and Shorts hooks that hold viewers in our niche, with IDs from the hook bank, for the interview script and the Shorts",
    "Retention at 0:30 of long videos against our own median; Shorts viewed-rate (target 70%+).",
    [["Weekly research", "research-weekly", "Monday 09:30", "1 a week"], ["Cold open for an interview", "interview-script", "When a guest is researched", "1 per guest"],
     ["Shorts hooks", "scripts", "Tuesday 10:30", "1 a week"]],
    ["Reads HOOK_BANK.md (HK-08 to HK-10 for long-form cold opens) and the last 4 weeks of our retention numbers.",
     "Picks 3 cold-open patterns for this week with an example each (URL and time) and our own result when we have one.",
     "For an interview: proposes the guest's strongest line from the research as the cold open (guest speaking by 0:10).",
     "For Shorts: 3 hook options of 3-12 words, the payoff named in the hook."],
    ["Every hook has an HK-ID or 'own'.", "Cold opens are 30 s or less, no greeting, no subscribe ask.", "Shorts hooks 3-12 words."],
    ["'Welcome back to the show' openings.", "Hooks that promise what the episode never pays.", "The same cold-open pattern every week (no test)."],
    "No clickbait without a payoff. No words put in a guest's mouth.", "@/research/YT_research_{date}.md (## Hooks)", "## Hooks\n- HK-08 <pattern>: <example URL and time>",
    ("Finds the first 30 seconds that keep people watching.", "Nothing.", "Hook options in the research and in every script.", "Part of the script and upload approval.", "-"),
    gd=["GD-Y01", "GD-Y04"], knowledge=[[HB, "hook IDs"], [A3, "section C hooks"], [C8, "long-form good and bad"]], prio="5", code_check="research_check.py; script_check.py")

add(4, "keyword-research", "Keyword Research", "yt-seo",
    "find the search phrases our audience types on YouTube and Google for the niche, so titles, descriptions, chapters and the spoken first 30 s use them",
    "Share of long videos with search as a top-3 traffic source after D28.",
    [["Monthly keywords", "keyword-monthly", "First Monday 11:00", "1 a month"], ["Per upload", "packaging", "Daily 14:30", "each upload"]],
    ["Reads the profile (niche, language, other languages) and last month's traffic sources (data/YT_traffic.csv).",
     "Collects phrases from YouTube search suggestions, Google Trends and our own comments (public, official).",
     "Groups them by intent (learn, compare, news, person) with a source column.", "Marks the person keywords: guest names and the host names from the profile.",
     "Writes a keywords table: | keyword | intent | source | use |."],
    ["At least 5 keywords with a source each.", "The host name keywords from the profile are listed for every video the host is in.", "No blocked niche phrases."],
    ["Stuffing tags (tags play a small role; titles, descriptions and speech matter).", "Keywords nobody searches (no source)."],
    "No paid keyword tools. No scraping.", "@/research/YT_keywords_{date}.md", "## Keywords\n| Keyword | Intent | Source | Use |",
    ("Finds what people search for, for titles and descriptions.", "Nothing.", "A monthly keyword table.", "None.", "-"),
    gd=["GD-Y05"], knowledge=[[A3, "section F descriptions, tags"], [YT, "section 4-5"]], prio="6", code_check="research_check.py")

add(5, "competitor-research", "Competitor Research", "yt-researcher",
    "study the competitor channels from the profile: which interview topics, titles and thumbnails beat their own median, and why",
    "Ideas from competitor outliers that we used and that beat our median at D7.",
    [["Weekly research", "research-weekly", "Monday 09:30", "1 a week"]],
    ["Reads the profile's competitors.youtube and data/YT_competitors.csv (outlier index from the public API).",
     "For each outlier (3x+ its channel's median): title, thumbnail idea, length, guest type, why it worked (one line each, with the URL).",
     "Names one angle we can do better and one we must not copy."],
    ["Every outlier has its index and URL.", "Why-lines name packaging, topic or guest, not 'algorithm luck'."],
    ["Judging by raw views across channels of different sizes.", "Copying a title word for word."],
    "No downloading or re-uploading their clips (YSE N1).", "@/research/YT_research_{date}.md (## Competitor outliers)", "## Competitor outliers\n| Channel | Video | Outlier x | Why | Our angle |",
    ("Looks at what works on channels like yours.", "At least 3 competitor channels at setup.", "In Monday's brief.", "None.", "-"),
    gd=["GD-Y01"], knowledge=[[A4, "section 3 niche channels"], [RYP, "section 3 B2B channels"]], prio="5", code_check="research_check.py")

add(6, "audience-questions", "Audience Questions", "yt-researcher",
    "collect the questions our audience asks (our comments, search suggestions, public forums), to become interview questions, Shorts and community posts",
    "Share of interview questions that came from a real audience question.",
    [["Weekly research", "research-weekly", "Monday 09:30", "1 a week"]],
    ["Reads community/yt_comments_new.csv (only the question texts, no names), search suggestions and public forum threads.",
     "Lists 5-10 questions in the audience's own words with the source.", "Marks which guest could answer which question."],
    ["5+ questions, each with a source.", "No personal data (names, handles) copied into the research file."],
    ["Inventing questions.", "Copying commenters' names."],
    "No personal data in research files.", "@/research/YT_research_{date}.md (## Audience questions)", "## Audience questions\n- <question> (source)",
    ("Collects what your viewers ask.", "Nothing.", "Questions in the brief and in guest scripts.", "None.", "-"),
    gd=["GD-Y01", "GD-Y04"], knowledge=[[A4, "section 2 B2B podcast findings"]], prio="5", code_check="research_check.py")

add(7, "channel-audit", "Channel Auditor and Reviewer", "yt-auditor",
    "audit the channel at the start and every 90 days, and review every plan, script and interview script before the owner sees it",
    "Share of reviewed items that later passed the owner without changes; drafts caught before the owner.",
    [["First audit", "first_run", "Day one", "1"], ["Plan review", "After the weekly plan", "Sunday 12:30", "1 a week"], ["Draft review", "After scripts", "Tuesday 12:30", "1 a week"],
     ["Interview review", "After an interview script", "Hourly check", "1 per script"], ["90-day audit", "every 90 days", "-", "1"]],
    ["First audit: channel name, handle, About, banner text, playlists, the last 20 uploads' titles/thumbnails/retention (when the owner's login is there), against PLAYBOOK.",
     "Review: reads the skill that made the work (its section 8) and the knowledge files it names; runs the checker; writes 'Verdict: PASS|FAIL' with PREDICTED GOOD/BAD lines and rule IDs.",
     "Interview review: checks the cold open (first 30 s), a retention beat every 3-5 minutes, 25-40 questions with follow-ups, story prompts, tension and payoff, CTA after 1:00, chapters plan, sources (LinkedIn as an identifier only).",
     "A FAIL lists each fix as 'Fix: <what> (<rule ID>)'; one rewrite, then the YT Manager escalates."],
    ["One verdict line; every FAIL has a Fix with a rule ID.", "The review quotes the checker result.", "No new content written by the reviewer."],
    ["Passing a script with a slow cold open.", "Reviewing without the skill's checks.", "Rewriting the work instead of sending it back."],
    "No rewriting others' work. No approving for the owner.",
    "@/audits/YT_audit_{date}.md; @/checks/YT_plan_review_{date}.md; @/checks/YT_draft_review_{date}_<n>.md; @/checks/YT_interview_review_{date}_<slug>.md",
    "# <review> — <date>\nVerdict: PASS|FAIL\nPREDICTED GOOD: <line> (<rule ID>)\n- Fix: <what> (<rule ID>)",
    ("Checks every plan and script before you see it, and audits the channel.", "Nothing.", "Only a cleaner pack.", "None.", "A second FAIL goes to you through CUE."),
    gd=["GD-Y02", "GD-Y04", "GD-Y09"], knowledge=[[YT, "the digest"], [RR, "retention rules"], [DC, "diagnosis checklist"], [GB, "good and bad examples"], [C8, "long-form examples"]],
    code_check="verdict_check.py", prio="3")

add(8, "guest-research", "Guest Researcher", "yt-producer",
    "research a confirmed guest from PUBLIC sources only (company pages, talks, podcasts, articles, press, regulator registers) plus the owner's own files, and flag what is missing",
    "Interview scripts that needed no factual fix from the guest or the owner (target 100%).",
    [["Guest research", "A new guest card (owner via CUE: tools/guest_intake.py)", "Next hourly tick", "1 per guest"]],
    ["Reads the guest card inputs/guests/<slug>.md and the owner's files in inputs/guests/<slug>/ (PDF, notes, and owner_answers.md: his answers to earlier Missing info questions, facts from the owner tagged [Owner]; drop the answered questions from Missing info).",
     "Uses the LinkedIn URL ONLY as an identifier: to search the public web for the same name and company. Never opens, fetches or scrapes LinkedIn or any logged-in site (YC-04).",
     "Web search: the guest's company page, conference talks, podcast appearances, articles, press releases, regulator or company registers; one [S<n>] per source.",
     "Identity check: do the sources describe the same person as the card (name, company, role)? Writes match / unsure.",
     "Career and credentials: one claim per line, each with its source tag.", "Public talks and podcasts: the strongest lines with time stamps (cold-open candidates).",
     "Angles for the interview: 3-5, each tied to a source and to an audience question when there is one.",
     "Missing info: what could not be found publicly (the owner or the guest confirms; never guessed)."],
    ["Every claim has a source tag; at least 3 public sources or owner files.", "The LinkedIn URL appears only as 'identifier only, not opened'.",
     "## Missing info lists the gaps.", "research_check.py passes."],
    ["Copying a LinkedIn summary from memory or a cached page.", "Mixing two people with the same name (no identity check).", "Unsourced numbers about the guest's company."],
    "No LinkedIn or any logged-in site, no scraping, no people-search sites, no private data (home address, family). Public, professional information only.",
    "@/research/YT_guest_{date}_<slug>.md",
    "# Guest research — <slug> — <date>\n## Guest\n## Identity check\n## Career and credentials\n- <claim> [S1]\n## Public talks and podcasts\n## Company and context\n## Angles for the interview\n## Missing info\n## Sources\n- [S1] <url>",
    ("Researches your confirmed guest from public sources and your own files.", "Tell CUE the guest is confirmed, with the LinkedIn link; drop any profile PDF you saved in INPUT/04_GUESTS/<name>/.",
     "A guest research file within the next hour, with what is missing.", "None (internal).", "Missing facts come to you as questions through CUE."),
    gd=["GD-Y04"], knowledge=[[A4, "B2B podcast guests"], [YT, "section 6 Collabs"]],
    own_in=[["Confirmed guest + LinkedIn URL", "Chat with CUE -> tools/guest_intake.py", "When confirmed"], ["Owner's files about the guest", "Drive INPUT/04_GUESTS/<slug>/", "Optional"]],
    handoffs=[["YT-09", "Research -> interview script"], ["CUE", "Missing info questions"]], code_check="research_check.py", prio="3")

add(9, "interview-script", "Interview Script Writer", "yt-producer",
    "turn the guest research into an optimised 1-hour interview script: a cold open that hooks in the first 30 s, a segment plan with a retention beat every 3-5 minutes, 25-40 questions with follow-ups, story prompts, tension and payoff, CTA placement and a chapters plan",
    "Long-video retention at 0:30 and average view % against our own median; drop points that match a planned beat.",
    [["Interview script", "Guest research done (INTERVIEW_TODO)", "Next hourly tick", "1 per guest, one rewrite after a FAIL"]],
    ["Reads the guest research, the weekly research (audience questions, keywords), HOOK_BANK and our last episode reviews (YT-15 '## For YT-09').",
     "Writes the episode promise: one sentence the title, thumbnail and cold open all keep.",
     "Cold open (0:00-0:30): 'Hook:' line from the guest's own words, guest speaking by 0:10, host's one-line frame with the main search phrase, the open question; no greeting, no subscribe ask.",
     "Segment plan: a timed row at least every 5 minutes (none closer than 3) to the planned length, each naming its retention beat (story, reveal, tension, payoff, reset).",
     "Questions: 25-40, numbered Q1..Qn, each with a 'Follow-up:' line; no 'tell us about yourself'.",
     "Story prompts (at least 3) and at least 2 'Tension:' -> 'Payoff:' pairs placed in the segment plan.",
     "CTA placement: at most 3 asks, none before 1:00; sponsor read only with 'Paid promotion: yes'.",
     "Chapters plan: 00:00 first, keyword-clear labels; sources ([S<n>], LinkedIn only as identifier).",
     "Applies last episodes' feedback: a segment where retention dropped is shortened or moved.",
     "A rewrite after a FAIL review is a new file YT_interview_<date>-r<n>_<slug>.md (n = 2, 3, ...; never overwrite an older version) that fixes exactly what the review says (one rewrite; then the YT Manager escalates)."],
    ["script_check.py passes (cold open, beats every 3-5 min, 25-40 questions with follow-ups, CTAs after 1:00, chapters).",
     "Every factual question is tied to a source in the research.", "The cold open's hook is the guest's real line or a planned question, never an invented quote."],
    ["A slow intro (host biography, sponsor, 'welcome back').", "Questions the guest already answered in every other podcast (no new angle).", "Payoff of the cold open's question too early (before 30% of the episode)."],
    "No invented quotes. No questions that push the guest into legal or niche-pack risk.", "@/scripts/YT_interview_{date}_<slug>.md",
    "# Interview script — <slug> — <date>\nGuest: <name>\nLength: 60 min\n## Episode promise\n## Cold open (0:00-0:30)\n## Segment plan\n## Questions\nQ1. ...\n   Follow-up: ...\n## Story prompts\n## Tension and payoff\n## CTA placement\n## Chapters plan\n## Sources",
    ("Writes the full interview script for your guest.", "Nothing more than the confirmed guest.", "The script and your prep sheet before the recording day.",
     "Not needed; you read it before recording.", "If it fails review twice, CUE asks you."),
    gd=["GD-Y04"], knowledge=[[A3, "section C hooks, D retention, 4.5 cold open template"], [HB, "HK-08..HK-10"], [RR, "retention rules"], [C8, "long-form good and bad"], [A4, "podcast interviews"]],
    handoffs=[["YT-07", "Interview review"], ["YT-10", "Host prep sheet"], ["YT-22", "The planned chapters guide the moment list"]], code_check="script_check.py", prio="3")

add(10, "host-prep", "Host Prep and Recording Tips", "yt-producer",
    "give the host a one-page prep sheet for the recording day: the exact first 30 seconds, recording tips that make good thumbnail frames and clean Shorts, a do-not-say list and guest logistics",
    "Recordings that needed no re-shoot of the cold open; thumbnails made from real frames on the first try.",
    [["Host prep", "With the interview script", "Same run", "1 per guest"]],
    ["Title line '# Host prep — <slug> — record by YYYY-MM-DD' (the recording date from the guest card; CUE's report shows it).",
     "First 30 seconds (say exactly): the host's lines only, never the guest's.",
     "Recording tips: two cameras (wide two-shot and tight singles), eyes in the top third, 5 seconds of idle light smiles at start and end (thumbnail and Shorts-cover frames), room tone, backup recorder, full-sentence answers, on-camera consent to publish and clip.",
     "Do not say: greetings, subscribe asks in the first minute, niche-pack blocked phrases.", "Guest logistics: topics (not questions) two days before; the guest's channel for a Collab invite (consent first).", "File name: the owner saves the raw recording as INPUT/01_VIDEO/<slug>_<anything>.mp4 (e.g. <slug>_ep1.mp4): CUE's record-by reminder clears itself when that file lands."],
    ["script_check.py passes (title line, 4 sections, 5+ tips).", "Only the host's lines are scripted word for word."],
    ["Scripting what the guest must say.", "Tips about gear the owner does not have (read PROFILE.md)."],
    "No lines written for a guest to say.", "@/scripts/YT_record_{date}_<slug>.md",
    "# Host prep — <slug> — record by <date>\n## First 30 seconds (say exactly)\n## Recording tips\n## Do not say\n## Guest logistics",
    ("A one-page sheet for your recording day.", "Record by the date on the sheet.", "With the script, before the recording.", "None.", "CUE reminds you a day before."),
    gd=["GD-Y04"], knowledge=[[A4, "section 6 production checklist"], [YSE, "editing for Shorts"]], code_check="script_check.py", prio="3")

add(11, "metrics-collector", "Metrics Collector (Python)", "yt-analyst",
    "pull the channel's numbers through the official YouTube Data and Analytics APIs twice a day (Python, 0 tokens) so every report quotes real numbers",
    "Data gaps per week (target: none except the documented API limits).",
    [["Collect", "collect-facts", "06:30 and 18:30", "2 a day"]],
    ["tools/yt_collect.py runs with the owner's OAuth: uploads, D1/D7/D28/D90 snapshots, retention curves of long videos, traffic sources, devices, new comments, competitors (public key).",
     "Writes data/YT_*.csv and hive/facts.json; a gap is written 'not available' with the reason.", "The analyst reads these files; it never calls an API."],
    ["The data files exist and are fresh (pulled_at).", "Impressions and CTR are marked 'not available' when the API does not give them (owner's Studio screenshot on Friday)."],
    ["Writing 0 for missing data.", "Comparing public views across the 24 Aug 2026 change (engaged views are the clean number)."],
    "No scraping of Studio, no unofficial APIs.", "@/data/YT_*.csv; @/hive/facts.json", "video_id,snapshot,age_days,views,engaged_views,...",
    ("Pulls your YouTube numbers twice a day (no AI).", "Your one-time YouTube login (yt_oauth.py).", "Numbers in every report.", "None.", "If the login expires: same day."),
    gd=["GD-Y11"], knowledge=[[A2, "section 5 analytics"], [YT, "section 9"]], prio="5")

add(12, "retention-analysis", "Retention Analyst", "yt-analyst",
    "read the retention curve of every long video and map each drop to the segment of the interview script at that time, so the next script fixes it",
    "Drops matched to a script segment (target: every drop over 3 points); next scripts that changed because of it.",
    [["Weekly numbers", "analysis-weekly", "Friday 10:30", "1 a week"], ["Episode review", "episode-review (D7, D28, D90)", "13:30 when due", "each episode"]],
    ["Reads the Python numbers block (retention at 0:30, end, biggest drops with times) and the episode's interview script.",
     "For each drop: the script segment at that time, the likely cause (DIAGNOSIS_CHECKLIST), one fix for the next script.",
     "Writes '## Feedback into scripts' with lines for YT-09 (interview script) and YT-23 (Shorts)."],
    ["analytics_check.py passes (numbers only from the block).", "Every drop has a segment and a fix.", "'## Feedback into scripts' exists."],
    ["Guessing a drop second the data does not have.", "Blaming the algorithm."],
    "No numbers that are not in the block.", "@/analysis/YT_week_{date}.md; @/analysis/YT_episode_{date}.md",
    "## Findings\n## Why (evidence)\n## Data gaps\n## Feedback into scripts\n## For YT-09\n## Counter-point / risk\n## Next step",
    ("Shows where viewers leave each episode and what to change.", "Nothing.", "In the Friday report.", "None.", "-"),
    gd=["GD-Y07"], knowledge=[[RR, "retention rules"], [DC, "diagnosis checklist"], [A3, "section D reading the graph"]], code_check="analytics_check.py", prio="5")

add(13, "ctr-packaging", "CTR and Packaging Analyst", "yt-analyst",
    "judge titles and thumbnails by impressions click-through and early watch time against our own median, and read Test & Compare results",
    "Packaging changes that raised CTR or watch-time share against our median.",
    [["Weekly numbers", "analysis-weekly", "Friday 10:30", "1 a week"]],
    ["Reads the numbers block (CTR, average view %, index vs our median) and the upload files' titles and thumbnail text.",
     "Names what the better packages share (title pattern, thumbnail text, face count) with the evidence row.",
     "Reads Test & Compare results the owner pasted (Studio only) and proposes the next test (one variable)."],
    ["analytics_check.py passes.", "No winner named under 3 videos ('no baseline yet')."],
    ["Ranking by raw views.", "Testing tiny title tweaks on a small channel (inconclusive)."],
    "No numbers that are not in the block.", "@/analysis/YT_week_{date}.md (packaging part)", "## Findings (packaging)",
    ("Checks which titles and thumbnails get clicked.", "A Friday screenshot of Studio's Test & Compare if a test ran.", "In the Friday report.", "None.", "-"),
    gd=["GD-Y07"], knowledge=[[A3, "sections A-B"], [RYP, "section 2 packaging case studies"], [YT, "section 10 testing"]], code_check="analytics_check.py", prio="5")

add(14, "shorts-performance", "Shorts Analyst", "yt-analyst",
    "judge Shorts by viewed-rate, average % viewed, engaged views and subscribers per 1,000 engaged views, and feed the next Shorts scripts",
    "Shorts viewed-rate 70%+ and average % viewed 80%+.",
    [["Shorts check", "shorts-check", "Thursday 13:00", "1 a week"]],
    ["Reads the Shorts numbers block.", "Separates hook problems (low viewed-rate) from middle problems (low % viewed).", "Writes '## For YT-23' with the next hook and length rule."],
    ["analytics_check.py passes.", "Each Short gets hook or middle diagnosis."],
    ["Judging a Short by its effect on episode views (YSE N2).", "Deleting and re-uploading a flop (spam risk)."],
    "Never propose deleting and re-uploading a Short.", "@/analysis/YT_shorts_{date}.md", "## Findings\n## For YT-23",
    ("Checks how Shorts do.", "Nothing.", "Thursday.", "None.", "-"), gd=["GD-Y07"], knowledge=[[YSE, "Shorts metrics"], [CL, "clip rules"]], code_check="analytics_check.py", prio="5")

add(15, "episode-review", "Episode Reviewer (7, 28, 90 days)", "yt-analyst",
    "review each long episode at 7, 28 and 90 days (long episodes are watched later, on TV) and close the loop to the interview script and the titles",
    "Every episode reviewed at each snapshot; lessons that changed the next interview script.",
    [["Episode review", "episode-review (EPISODE_DUE)", "13:30", "when an episode reaches D7, D28 or D90"]],
    ["Reads the numbers block (episodes due, retention) and the episode's interview script and upload file.",
     "Compares planned beats with real drops; names the best and worst segment by retention.",
     "Writes '## Feedback into scripts', '## For YT-09' (script rules) and '## For YT-25' (title and thumbnail)."],
    ["analytics_check.py passes.", "Feedback lines name a script segment or a title pattern."],
    ["Calling an episode a flop at D7 (TV and search views come later)."],
    "No numbers that are not in the block.", "@/analysis/YT_episode_{date}.md", "## Feedback into scripts\n## For YT-09\n## For YT-25",
    ("Reviews each episode at 7, 28 and 90 days.", "Nothing.", "A short note in the report when one is due.", "None.", "-"),
    gd=["GD-Y07"], knowledge=[[A1, "F4 review at 7/28/90 days"], [RR, "retention rules"]], code_check="analytics_check.py", prio="4")

add(16, "competitor-outliers", "Competitor Outlier Analyst", "yt-analyst",
    "rank competitor uploads by outlier index (views against the channel's own median) from public data and give the strategist the patterns",
    "Patterns from outliers that we tested.",
    [["Competitor analysis", "competitor-analysis", "Monday 12:30", "1 a week"]],
    ["Reads the competitors numbers block.", "Names 3 patterns (topic, title shape, thumbnail, guest type) with rows as evidence.", "Writes '## For YT-19'."],
    ["analytics_check.py passes."], ["Raw views across channels."], "No numbers outside the block.", "@/analysis/YT_competitors_{date}.md", "## Findings\n## For YT-19",
    ("Finds what works for similar channels.", "Competitor channel ids at setup.", "Monday.", "None.", "-"), gd=["GD-Y01"], knowledge=[[A4, "section 3"]], code_check="analytics_check.py", prio="5")

add(17, "audience-analysis", "Audience, Timing and Devices", "yt-analyst",
    "read who watches, from where and on what (traffic sources, devices, TV share), and when, to set the long-video slot and the Shorts cadence",
    "Long-video slot chosen from our own data after 8-12 uploads.",
    [["Monthly audience", "monthly-audience", "First Monday 13:00", "1 a month"], ["Weekly numbers", "analysis-weekly", "Friday 10:30", "1 a week"]],
    ["Reads traffic and devices blocks.", "Gives the share of search, suggested, browse, external; TV share.", "Proposes the slot (account time) only from our data; until then the playbook's starting window."],
    ["analytics_check.py passes."], ["Changing the slot every week."], "No numbers outside the block.", "@/analysis/YT_audience_{date}.md", "## Findings\n## For YT-21",
    ("Finds when and where your viewers watch.", "Nothing.", "Monthly.", "A slot change comes with the weekly plan.", "-"), gd=["GD-Y07"], knowledge=[[A2, "section 4 timing"], [YT, "section 8"]], code_check="analytics_check.py", prio="5")

add(18, "growth-tracking", "Growth Tracker", "yt-analyst",
    "report channel growth weekly (subscribers, watch hours, engaged views) against the milestones and the business outcomes the profile names",
    "Milestones on track; leads and guest requests logged.",
    [["Growth report", "growth-report", "Friday 12:30", "1 a week"]],
    ["Reads the channel block.", "Compares with MILESTONES.md.", "Lists the business outcomes the owner reported (leads, guest requests)."],
    ["analytics_check.py passes."], ["Planning revenue on the Partner Program (A4 F17)."], "No numbers outside the block.", "@/reports/YT_growth_{date}.md", "## Findings",
    ("A weekly growth report.", "Tell CUE about leads or guest requests that came from YouTube.", "Friday.", "None.", "-"), gd=["GD-Y07"], knowledge=[[A2, "growth stages"], [V, "V #1, #3 YPP"]], code_check="analytics_check.py", prio="5")

add(19, "content-strategy", "Content Strategist", "yt-manager",
    "plan the week: one long interview (when recorded), Shorts from it, community posts, one experiment, from research, numbers and the episode pipeline",
    "Plan approved without changes; the experiment read on time.",
    [["Weekly plan", "weekly-plan", "Sunday 10:30", "1 a week, one rewrite after a FAIL"]],
    ["Reads the research brief, the last analyses (For YT-19 sections), the guest pipeline (tools/guest_intake.py --list) and the episodes in INPUT.",
     "Fills the slot table: | Slot | Format | Topic | Source | Angle | Publish | Owner to-do |; a long video's Publish as '<Day> HH:MM' inside the posting window.",
     "Shorts at about 25-40% of uploads; a 'No long video: <why>' line when no episode is ready.", "One experiment, one variable, judged by a named metric.",
     "Last week's verdicts table; owner to-dos; counter-point / risk."],
    ["plan_check.py passes.", "Every slot has a source.", "The experiment has one variable."],
    ["Planning Shorts that need footage nobody recorded.", "Two experiments at once."],
    "No slot outside the posting window.", "@/plans/YT_plan_{date}.md",
    "# Weekly Plan — YT-19 — <week>\n| Slot | Format | Topic | Source | Angle | Publish | Owner to-do |\nExperiment: ...\n## Last week's verdicts\n## Owner to-dos\n## Counter-point / risk",
    ("Plans the week's videos.", "Your yes on Sunday.", "The plan on Sunday through CUE.", "Yes or no on the plan (it lasts until next Sunday).", "-"),
    gd=["GD-Y02"], knowledge=[[SP, "strategist playbook"], [A2, "growth"], [YT, "section 8 cadence"]], code_check="plan_check.py", prio="3",
    approvals=[["Weekly plan", "Owner yes through CUE (kind plan; valid until next Sunday)"]])

add(20, "series-playlists", "Series and Playlists", "yt-seo",
    "keep binge paths: playlists by topic and guest type, the podcast playlist, which playlist each upload joins, end-screen targets",
    "Share of views from playlists and suggested; session length.",
    [["Channel SEO", "channel-seo", "First Monday 16:00", "1 a month"], ["Weekly plan input", "weekly-plan", "Sunday", "1 a week"]],
    ["Lists the playlists (name, purpose, the profile's playlist id when known).", "Assigns each planned upload a playlist; proposes a new one only with 5+ videos.",
     "Keeps one podcast playlist for full episodes (YouTube Music listing)."],
    ["Every long upload has a playlist.", "No playlist with fewer than 3 videos is proposed."], ["Playlists per guest (too thin)."],
    "No playlist changes without the owner's yes (Studio step or API extras).", "@/plans/YT_channel_seo_{date}.md (## Playlists)", "## Playlists\n| Name | Purpose | Id |",
    ("Keeps your playlists in order.", "Playlist ids once (profile platforms.youtube.playlists).", "Monthly.", "Yes for new playlists.", "-"),
    gd=["GD-Y06"], knowledge=[[A1, "F5, F13 podcasts and playlists"], [YT, "section 7"]], prio="5")

add(21, "content-planning", "Content Calendar", "yt-manager",
    "turn the plan into dated slots in the account's timezone: the long video's day and time, Shorts 1-2 days apart, community posts, and the owner's deadlines",
    "Uploads that went out at their planned slot.",
    [["Weekly plan", "weekly-plan", "Sunday 10:30", "1 a week"]],
    ["Uses the posting window and posts_per_day from the profile.", "Long video: the playlist's fixed weekly slot (profile platforms.youtube.long_slot, else the window's start).",
     "Shorts 1-2 days apart, never the same hour as the long video.", "Owner deadlines: record by, edit by (INPUT/02_EDITED/youtube), approve by."],
    ["Every slot inside the window.", "Deadlines before the slot."], ["Two uploads at the same minute."],
    "No slot outside the posting window.", "@/plans/YT_plan_{date}.md (Publish column)", "| ... | Publish | ...",
    ("Puts the week on a calendar.", "Your recording and editing deadlines.", "In the plan and CUE's calendar.", "With the plan.", "-"), gd=["GD-Y02"], knowledge=[[A2, "section 4"]], prio="3")

add(22, "moment-finder", "Moment Finder", "yt-producer",
    "read the episode transcript and list the best moments for Shorts and the cold open, and the chapters from what was really said (D-21: a list only; the owner's model cuts)",
    "Shorts from the list that reached 70% viewed-rate.",
    [["Moments", "A new transcript (event new_transcript)", "Next tick", "1 per episode"]],
    ["Reads episodes/<ep>/transcript.txt and the interview script's chapters plan.", "Scores moments (story, number, surprise, standalone) 1-10.",
     "Table | # | in | out | Moment | Use | Score | with at least 3 moments.", "Chapters from the transcript (real times).", "Shares the list with the Instagram team through the YT Manager and CUE (one clip list per episode)."],
    ["script_check.py passes (3+ timed moments with a score).", "No cutting, no ffmpeg."], ["Moments that need context from earlier in the episode."],
    "The team never cuts clips (D-21).", "@/clips/<episode>.md", "| # | in | out | Moment | Use | Score |",
    ("Lists the best moments of your episode for Shorts.", "The raw episode in INPUT/01_VIDEO.", "A moment list after the transcript.", "None.", "-"),
    gd=["GD-Y03"], knowledge=[[CL, "clip rules"], [C7, "podcast clips good and bad"], [YSE, "Shorts editing"]], code_check="script_check.py", prio="3")

add(23, "shorts-scripts", "Shorts Script Writer", "yt-writer",
    "write a Short script for each chosen moment: a 3-12 word hook in 0-3 s, 15-60 s by reading speed, on-screen text, the source moment's in/out, and a loop line or one ask",
    "Shorts viewed-rate 70%+, average % viewed 80%+.",
    [["Shorts scripts", "scripts (plan approved)", "Tuesday 10:30", "Shorts in the plan"]],
    ["Reads the moment list, the plan and the Shorts analysis (For YT-23).", "Hook: names the payoff, 3-12 words, no greeting.",
     "Script lines in speaker order; length by 2.5 words a second.", "On-screen text, at most 7 words a line.", "Source moment 'in: MM:SS out: MM:SS' for the owner's model; end on 'Loop:' or 'Ask:'."],
    ["script_check.py passes.", "The hook's promise is paid in the clip."], ["Context-heavy moments.", "Ending with a loop and an ask together."],
    "No changing what the guest said.", "@/scripts/YT_short_{date}_<slug>.md",
    "# Short — <slug> — <date>\n## Hook\n## Script\n## On-screen text\n## Source moment\n## End",
    ("Writes the Shorts from your episode.", "Nothing.", "Shorts scripts on Tuesday.", "Part of the upload approval.", "-"),
    gd=["GD-Y03"], knowledge=[[YSE, "Shorts"], [HB, "hooks"], [CL, "clip rules"]], code_check="script_check.py", prio="3")

add(24, "thumbnail-brief", "Thumbnail Brief", "yt-seo",
    "brief every long video's thumbnail from REAL frames of the episode (both guest and host, idle and lightly smiling, shoulders in view, faces never changed), with 3 words at most, and hand the owner the YouTube Studio suggestion step",
    "Thumbnail CTR against our own median; zero face complaints.",
    [["Thumbnails", "thumbnails (new frames)", "Daily 13:00", "1 per long video"]],
    ["Reads media/<video>/INDEX.md (frames from tools/thumb_frames.py) and the upload's title.",
     "Picks one frame per person: idle, professional, lightly smiling, not mid-speech, shoulders not cut; writes the frame file names.",
     "Layout: guest and host side by side, podcast style, plain background, 16:9, 1280x720.",
     "Text: 3 words at most, not repeating 3 words of the title.",
     "Writes the owner's Studio step: the exact prompt for YouTube Studio's own 'Get suggestions' / 'Ask something' box (keep both faces exactly as in the frames), then check the faces.",
     "Shorts covers: the owner picks the frame in the app; the brief names the best idle frame from the long video."],
    ["Frames named, both people in view.", "compliance_check.py passes (no face change wording).", "Text 3 words or fewer."],
    ["A face from another episode or a stock photo.", "Mid-speech frames.", "Text that repeats the title."],
    "Never change, invent or swap a face. Never use AI to make a person.", "@/designs/YT_thumbs_{date}.md",
    "# Thumbnail brief — <date>\n## Frames picked\n## Layout\n## Text (3 words at most)\n## YouTube Studio step (owner)",
    ("Plans each thumbnail from real frames of your episode.", "Check the faces in Studio when you make it.", "A brief with the frames and the exact Studio prompt.",
     "Part of the upload approval.", "-"),
    gd=["GD-Y03"], knowledge=[[A3, "section B thumbnails, 4.2 brief template"], [RYP, "thumbnail text 1-3 words"]], code_check="compliance_check.py", prio="4")

add(25, "title-ab", "Titles and A/B", "yt-writer",
    "write Title A, B (and C) for each long video with different angles (60-70 characters, problem or credential first, no hashtag), for Studio's Test & Compare, and one title per Short",
    "CTR and watch-time share of the winning variant against our median.",
    [["Packaging", "packaging", "Daily 14:30", "each upload"]],
    ["Reads the episode promise, keywords, the thumbnail text and the last packaging analysis (For YT-25).",
     "Title A: problem or number first; Title B: credential or story; Title C optional: contrarian. Each 1-100 characters, aim 70.",
     "Statements over questions (2026 data).", "No '<' or '>', no hashtags, no greeting."],
    ["pack_check.py passes.", "A and B differ in angle, not one word."], ["Guest name first when the guest is not famous.", "Questions as titles by default."],
    "No clickbait without a payoff.", "@/pack/{week}/{date}/post_<n>.md (## Title, ## Title B, ## Title C)", "## Title\n## Title B\n## Title C",
    ("Writes the titles and the A/B options.", "Run Test & Compare in Studio (desktop).", "In the upload pack.", "Part of the upload approval.", "-"),
    gd=["GD-Y03"], knowledge=[[A3, "section A titles, 4.1 patterns"], [RYP, "section 4"]], code_check="pack_check.py", prio="3")

add(26, "description-chapters", "Description and Chapters", "yt-writer",
    "write the description (line 1: main keyword, guest and credential; the host's full name from the profile), the chapters from the real transcript times, and 2-3 hashtags at the end",
    "Search share of traffic; chapters shown on every long video.",
    [["Packaging", "packaging", "Daily 14:30", "each upload"]],
    ["Line 1-2: the main keyword, the guest's name and credential, the host's full name (profile).", "Short summary, links only from the profile (episode link).",
     "Chapters: from the moment list / transcript, 00:00 first, at least 3, each 10 s or more, keyword-clear labels.", "Hashtags: topic tag first, then the host's name tags (the first 3 show above the title).",
     "Max 5,000 bytes; no '<' or '>'."],
    ["pack_check.py passes (chapters, length, host names)."], ["'Intro' or 'Part 2' chapter labels.", "Chapters guessed from the script, not the edit."],
    "No links to sites the niche pack blocks.", "@/pack/{week}/{date}/post_<n>.md (## Description, ## Chapters, ## Hashtags)", "## Description\n## Chapters\n00:00 ...\n## Hashtags",
    ("Writes the description and chapters.", "Nothing.", "In the upload pack.", "Part of the upload approval.", "-"),
    gd=["GD-Y03", "GD-Y05"], knowledge=[[A3, "section F, 4.3 description template, 4.4 chapters"], [YT, "section 4-5"]], code_check="pack_check.py", prio="3")

add(27, "video-seo", "Video SEO", "yt-seo",
    "set the tags (500 characters in all), keywords and spoken-phrase check for each upload, always including the host's name keywords from the profile on every video the host is in",
    "Search traffic share; the host's name searches find the channel.",
    [["Packaging", "packaging", "Daily 14:30", "each upload"]],
    ["Tags: the main keyword, variants, the guest's name, then EVERY host name keyword from the profile (owner rule).",
     "Keeps tags under 500 characters (a tag with a space counts 2 more).", "Checks the main phrase is spoken in the first 30 s (transcript) and is in title or description line 1."],
    ["pack_check.py passes (the host-name rule blocks a miss)."], ["Tag stuffing; '#' in tags."],
    "No misleading tags.", "@/pack/{week}/{date}/post_<n>.md (## Tags, ## Keywords)", "## Tags\n## Keywords",
    ("Adds search tags, always with your name keywords.", "Nothing.", "In the upload pack.", "Part of the upload approval.", "-"),
    gd=["GD-Y05"], knowledge=[[A3, "section F"], [YT, "section 5 host name"]], code_check="pack_check.py", prio="3")

add(28, "channel-seo", "Channel SEO", "yt-seo",
    "keep the channel page findable: name and handle, About text with keywords, channel keywords, links, banner text, featured sections, trailer",
    "Channel page conversion (subscribers per channel-page view).",
    [["Channel SEO", "channel-seo", "First Monday 16:00", "1 a month"]],
    ["Reads the first audit and the keywords file.", "Writes the About text (first 150 characters carry the promise and keywords; the host's name from the profile).",
     "Channel keywords list; featured sections order; trailer choice.", "Marks every change as an owner step (Studio > Customisation)."],
    ["compliance_check.py passes.", "Every change is listed as an owner step."], ["Changing the handle often."],
    "No change applied without the owner's yes.", "@/plans/YT_channel_seo_{date}.md", "## About\n## Channel keywords\n## Sections\n## Owner steps",
    ("Keeps your channel page findable.", "Apply the changes in Studio after your yes.", "Monthly.", "Yes for each change.", "-"),
    gd=["GD-Y06"], knowledge=[[A3, "section F"], [A2, "growth"]], code_check="compliance_check.py", prio="5",
    approvals=[["Channel changes", "Owner yes through CUE; the owner applies them in Studio"]])

add(29, "publishing", "Publisher (Python) and Upload Rules", "yt-manager",
    "send only the owner-approved version: Postiz's YouTube provider at the slot (D-20), or the YouTube Data API fallback with publishAt; set the extras (captions, playlist) and list the owner's Studio steps",
    "Uploads on time with zero unapproved sends; quota never exhausted.",
    [["Publish", "publish-due (Postiz) or api-upload (fallback)", "Every hour", "approved uploads only"], ["Extras", "upload-extras", "Every hour", "after upload"]],
    ["publish-due: the engine's publisher (checker, the owner's yes for this sha256, media unchanged, PAUSE) hands the upload to Postiz about 90 min before its slot (D-24a): title, privacy, made-for-kids no, tags, thumbnail.",
     "api-upload (only when the profile's platforms.youtube.sender is 'api'): videos.insert as private with publishAt (YouTube schedules it; the PC may be off), thumbnails.set; quota ledger checked first.",
     "upload-extras: captions.insert (400 units) and playlistItems.insert (50) once the video id is known.",
     "An upload Google forced to private (unaudited API project) is reported as an owner step (audit form).",
     "Owner steps the API cannot do: end screens, cards, Test & Compare, paid-promotion tick, pinning the comment, Collab invites (board/owner_steps.md)."],
    ["Nothing sent without a valid yes for the exact version.", "Quota left is checked before each call.", "Owner steps listed for every long video."],
    ["Re-uploading after a refusal without a new yes.", "Uploading a 1-hour video to an unverified channel (15-minute limit)."],
    "Only Python sends. Agents never get Postiz, OAuth tokens or the API.", "@/board/published.csv, postiz_log.csv, yt_api_log.csv, yt_extras.csv, owner_steps.md (Python only)", "(logs)",
    ("Sends only what you approved, at the slot.", "Your yes on the upload pack; the logins once.", "The video live at its slot; a list of Studio steps only you can do.",
     "Every upload needs your yes (pack or item).", "Any refusal or forced-private upload: same day."),
    gd=["GD-Y05"], knowledge=[[V, "V #7 quota"], [YT, "section 12"]], prio="2",
    approvals=[["Each upload", "Owner yes for this exact version (48 h; pack yes per day, D-23)"]])

add(30, "comment-response", "Comment Replies and Pinned Comment", "yt-writer",
    "draft replies to new comments and the pinned comment for each long video; the owner posts them in YouTube Studio (no sender in code)",
    "Reply rate to questions within 24 h; comment-to-view ratio.",
    [["Comments", "comments (new comments)", "11:00 and 19:00", "2 a day"], ["Pinned comment", "packaging", "Daily 14:30", "each long video"]],
    ["Reads community/yt_comments_new.csv (collected by Python).", "Labels each: question, praise, lead, critic, spam, sensitive.",
     "Drafts at most 500 characters, links only from the profile; spam and sensitive get no draft (sensitive: flag P1).", "Pinned comment: one question that starts a discussion, pointing to a chapter."],
    ["community_check.py passes."], ["Copy-paste replies.", "Arguing with critics."],
    "No replies posted by code; no personal data in other files.", "@/community/YT_comment-drafts_{date}_{time}.md", "## item <id>\nvideo: <id>\nlabel: question\ndraft: ...",
    ("Drafts replies to your comments.", "Post the ones you like in Studio.", "Drafts twice a day.", "You post them yourself.", "Sensitive comments at once."),
    gd=["GD-Y06"], knowledge=[[A4, "community"]], code_check="community_check.py", prio="4")

add(31, "community-posts", "Community Posts", "yt-writer",
    "write the week's community posts (poll, text or image) from the episode, to bring viewers back between uploads",
    "Community post engagement; returning viewers.",
    [["Scripts", "scripts", "Tuesday 10:30", "1-2 a week"]],
    ["Reads the plan's community slots.", "Type text, poll (2-5 options) or image; under 1,500 characters.", "Ties the post to the episode."],
    ["script_check.py passes."], ["Posts with no link to an upload."], "No blocked niche phrases.", "@/scripts/YT_community_{date}_<slug>.md", "Type: poll\n## Post\n## Options",
    ("Writes the community tab posts.", "Post them in Studio (or the app).", "With the scripts.", "Part of the plan.", "-"),
    gd=["GD-Y03"], knowledge=[[A2, "growth"]], code_check="script_check.py", prio="3")

add(32, "end-screens-cards", "End Screens and Cards", "yt-seo",
    "choose each long video's end screen (the next episode or playlist plus subscribe) and cards at the moments viewers want more, as an owner Studio step",
    "End-screen click rate; session watch time.",
    [["Packaging", "packaging", "Daily 14:30", "each long video"]],
    ["Picks the end-screen target (a related episode or the playlist).", "Places 1-3 cards at chapter starts that mention another episode.", "Writes the Studio steps (the API cannot set them)."],
    ["pack_check.py passes (section present)."], ["Cards in the first minute."], "No external links to blocked sites.", "@/pack/{week}/{date}/post_<n>.md (## End screen and cards)", "## End screen and cards",
    ("Chooses end screens and cards.", "Set them in Studio (the API cannot).", "In the upload pack and your owner steps.", "Part of the upload approval.", "-"),
    gd=["GD-Y06"], knowledge=[[A3, "section G"], [A1, "F5 binge paths"]], code_check="pack_check.py", prio="4")

add(33, "upskill-feedback", "Weekly Upskill and Feedback Loop", "yt-manager",
    "once a week, turn the analysts' findings and the reviews' rejections into proposals: script rules, checker limits, skill changes (the owner approves; a person applies)",
    "Proposals accepted; repeated mistakes that became a checker rule.",
    [["Upskill", "upskill", "Monday 15:30", "1 a week"]],
    ["Reads '## Feedback into scripts' and '## For YT-xx' sections of the week, the lessons files and the errors log.",
     "Proposes at most 3 changes, each with the evidence file and the exact text change.", "Never edits a skill or a rule itself."],
    ["Every proposal cites the analysis file.", "At most 3 a week."], ["Proposing changes without evidence."], "No change without the owner's yes.", "@/board/upskill/{date}.md",
    "## Proposal 1\nEvidence: <file>\nChange: <skill/rule>: <old> -> <new>",
    ("Turns the week's numbers into better rules for the team.", "Nothing.", "Up to 3 proposals a week through CUE.", "Your yes for each.", "-"),
    gd=["GD-Y07"], knowledge=[[RR, "retention rules"], [SP, "strategist"]], prio="6")

DELIV = [
 ["GD-Y01", "Weekly research brief", "Trends, hooks, competitors, audience questions, platform changes", "Monday 14:30", "YT-00", ["YT-01", "YT-02", "YT-03", "YT-05", "YT-06", "YT-16"], "Read (optional)", "CUE report"],
 ["GD-Y02", "Weekly plan and calendar", "Long video, Shorts, community posts, one experiment, owner to-dos", "Sunday 12:30 (after the plan review)", "YT-19", ["YT-20", "YT-21", "YT-07"], "Approve (yes lasts until next Sunday)", "CUE message (smm.approve --platform youtube)"],
 ["GD-Y03", "Daily upload pack", "One file per upload: titles A/B, description, chapters, tags, hashtags, thumbnail, pinned comment, end screen", "Daily 16:30 review, then CUE", "YT-00", ["YT-23", "YT-24", "YT-25", "YT-26", "YT-27", "YT-30", "YT-32"], "Approve each upload or the day's pack (D-23)", "CUE + Drive INPUT/02_EDITED/youtube"],
 ["GD-Y04", "Guest interview pack", "Guest research, the interview script, host prep sheet with recording tips", "Within hours of the guest card", "YT-09", ["YT-08", "YT-10", "YT-03", "YT-07"], "Read before recording", "CUE report (record by)"],
 ["GD-Y05", "Published uploads", "Approved uploads at their slots; captions and playlists set", "At the slots", "YT-29", ["YT-27"], "Nothing beyond the upload yes", "Activity log"],
 ["GD-Y06", "Channel and community", "Channel SEO, playlists, end screens, comment reply drafts", "Monthly / twice a day", "YT-28", ["YT-20", "YT-30", "YT-32"], "Yes for channel changes; post replies in Studio", "CUE"],
 ["GD-Y07", "Weekly YouTube report", "Retention, CTR, Shorts, episodes at 7/28/90 days, growth, feedback into scripts", "Friday 12:30", "YT-18", ["YT-12", "YT-13", "YT-14", "YT-15", "YT-17", "YT-33"], "Read", "CUE report"],
 ["GD-Y09", "Reviews", "Plan, draft and interview reviews with rule IDs", "With each item", "YT-07", [], "None", "Internal"],
 ["GD-Y10", "Daily update", "5 lines: uploads, numbers, queue, owner steps, alerts", "Daily 20:30 (arrives about 21:05)", "YT-00", [], "Read", "CUE"],
 ["GD-Y11", "Data", "Numbers for every report, gaps with reasons", "Twice a day", "YT-11", [], "The one-time YouTube login", "CUE (Problems if missing)"],
]

out = {"version": "0.1.0", "note": "Single source for 04_YouTube/skills/yt-*.md and team/*.md. Edit team/src/roster_src.py, then run it and python3 04_YouTube/tools/build_team_docs.py",
       "deliverables": DELIV, "agents": R}
Path(__file__).resolve().parents[1].joinpath("roster.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(R), "skills")
