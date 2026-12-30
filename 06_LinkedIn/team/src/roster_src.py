"""Source of team/roster.json (run: python3 06_LinkedIn/team/src/roster_src.py, then python3 06_LinkedIn/tools/build_team_docs.py).
Kept as Python so the 32 job specs LI-00..LI-31 stay readable; the JSON is what every tool reads. Account facts never
appear here (D-27): host names, niche, regions, the Page name and links come from accounts/<a>/config.json + PROFILE.md."""
import json
from pathlib import Path

K = "02_Common_Teams/knowledge/"
LI = K + "platforms/LINKEDIN.md"
L1, L2, L3, RLI = (K + "research/linkedin/" + f for f in ("L1_algorithm_policy_api.md", "L2_growth_distribution.md", "L3_craft_seo.md", "R2_li_deeper.md"))
HB, RR, SP, CL = K + "hooks/HOOK_BANK.md", K + "retention/RETENTION_RULES.md", K + "retention/STRATEGIST_PLAYBOOK.md", K + "clips/CLIP_RULES.md"
GB = K + "library/GOOD_BAD_EXAMPLES.csv"
V = K + "research/cross_platform/V_verification.md"
R3D = K + "research/cross_platform/round3_good_bad/R3_D_clips_longform.md"
PF = "06_LinkedIn/rules/PLATFORM_FACTS.md"

SYS = [["Account profile", "accounts/<a>/config.json + PROFILE.md (host names and name keywords, niche pack, regions, timezone, posting window, platforms.linkedin: lead profile, Page, senders, cadence, host approval, newsletter; episode link)", "Yes"],
       ["Rules", "06_LinkedIn/rules/CONSTITUTION.md, PLAYBOOK.md, PLATFORM_FACTS.md; the niche pack's RULES.md", "Yes"],
       ["Lessons", "@/board/lessons/<agent>.md", "If it exists"]]
LEARN = ["Reads its lessons file before every job; a rejection with a rule ID becomes a lesson line.",
         "The weekly upskill (LI-31) may propose a change to this skill; only the owner's yes applies it."]
ESC = [["Missing input", "LI Manager (NEED, never guessed)", "Same run"], ["P1 (legal threat, policy notice, token leak, a crisis comment)", "LI Manager -> CUE -> owner", "At once"]]
SKIP = "Skips at 0 tokens when its input did not change (skip_if_unchanged) or its quiet NEED is false."
LIMITS = ("Shared AI budget with every platform: 3 AI runs a clock hour, 40 a day (D-07, D-36, smm.cue tick). The times are the earliest start: "
          "the hourly tick fires at about :02, so a :05 or :35 job runs at the next hour's tick (about (HH+1):02). LinkedIn posts sit on the "
          ":45 lane, one slot per author a day (LD-02).")

R = {}


def add(i, skill, name, agent, why, kpi, runs, steps, done, mistakes, never, out_path, out_format, box, *, gd, knowledge=(), not_do=(),
        approvals=(("Output", "None: internal, reviewed by the LI Manager"),), own_in=(("Nothing", "-", "-"),), handoffs=(), escal=None,
        code_check="-", prio="3", sys_in=None, model="sonnet"):
    jid = f"LI-{i:02d}"
    R[jid] = {"id": jid, "skill": f"li-{i:02d}-{skill}", "name": name, "agent": agent, "model": model, "prio": prio, "gd": list(gd), "kpi": kpi,
              "why": why, "runs": [list(r) for r in runs], "steps": list(steps), "done": list(done), "mistakes": list(mistakes), "never": never,
              "not_do": list(not_do), "out_path": out_path, "out_format": out_format.strip("\n").splitlines(), "box": dict(zip(("does", "give", "get", "approval", "tell"), box, strict=True)),
              "approvals": [list(a) for a in approvals], "own_in": [list(o) for o in own_in], "handoffs": [list(h) for h in handoffs],
              "escal": [list(e) for e in (escal or ESC)], "sys_in": [list(s) for s in (sys_in or SYS)], "knowledge": [list(k) for k in knowledge],
              "code_check": code_check, "skip": SKIP, "limits": LIMITS, "learning": LEARN}


# ======================================================================================================================
# LI-00: the manager (sample 1 of 4)
# ======================================================================================================================
add(0, "team-management", "LinkedIn Manager", "li-manager",
    "run the LinkedIn team end to end for one account, hold every team skill, review every output against the skill that made it, keep the two authors (HOST and PAGE) apart, build the day's pack for CUE's one combined approval, and report only to CUE",
    "Every planned post delivered inside the week's cadence (LD-02) with zero checker failures reaching the owner and zero items without an Author line; every output reviewed with rule IDs; loops, tokens, policy notices, held sends and approvals waiting 48 h escalated within one run.",
    [["Hourly tick (Python, 0 tokens)", "smm.cue tick (SMM_PLATFORM=linkedin)", "Every hour", "24 a day"], ["Research brief", "After Monday research", "Monday 14:05", "1 a week"],
     ["Upskill (proposals only, LI-31)", "Schedule", "Monday 15:05", "1 a week"], ["Weekly plan (LI-08/09/10/11/12)", "Schedule", "Sunday 10:05", "1 a week, one rewrite after a plan-review FAIL"],
     ["Pack review (GD-L03)", "After the day's packaging", "Daily 16:35", "1 a day, again after a rewrite"], ["Daily update", "Schedule (fixed slot, D-36)", "20:50 (runs at about 21:02, the next hourly tick)", "1 a day"],
     ["Workflow, milestones, roadmap", "After the first audit and each 90-day audit", "on event", "-"]],
    ["Reads the profile, the rules (CONSTITUTION LC, PLAYBOOK LP, PLATFORM_FACTS LF), docs/DECISIONS.md (LD), the runner state (board/runner_state.json), board/errors.csv, the approvals waiting (smm.approve --platform linkedin list) and the week's cadence line (the job prompt gives it, li.cadence).",
     "For each review job, reads the skill of the agent that made the work (its section 8 checks and the knowledge files in its section 4), runs its checker, and reviews with rule IDs (agents/li-manager.md section 5, review map).",
     "Pack review: one line per post, exactly '<week>/<date>/post_<n>.md: PASS|FAIL <score> <rule IDs>'; a FAIL names the fix and the rule; the writer gets one rewrite (jobs.json redo_on).",
     "Checks the author first: every item has 'Author: HOST' or 'Author: PAGE' (LD-01); a HOST post is in the host's voice with his own point of view (## Host line, LP-14); a PAGE post speaks as the brand; never the same text on both.",
     "Always FAIL, even when the checker passes: a generic or AI-sounding post with no first-hand specific from the transcript (LP-14, LC-12), a line 1 that hides the claim (LP-03), a guest mention without the guest's recorded permission (LC-10), a link in a HOST post (LD-06), a 9:16 file or a clip the owner's model did not cut (LP-11, D-21), a poll on a sensitive topic (LF-05), a changed face (LC-11), any checker WARN that cites a rule ID unless you write why it does not apply.",
     "Checks the host-name rule (LC-07) on every HOST post and every post the host is in: all name keywords in ## Keywords, one full name in the post, every name hashtag (from the profile, never typed from memory).",
     "Checks the day against the cadence (LD-02): at most one post per author a day, the host's and the Page's weekly counts, no two posts by one author within 24 h; the newsletter only in its week and only by HOST.",
     "Weekly plan: the cadence line, about 80% of posts in the topic lane (LP-02), about 4 HOST to 1 PAGE in reach terms (LD-01), one experiment, the crosspost plan (never a reused IG/YT caption), the comment plan (LI-27), owner to-dos (CMA application, newsletter, person tags, Collab invites, profile edits).",
     "Writes the daily update (5 lines: posts out and waiting per author, numbers, the cadence line, owner steps including posts and replies by hand and today's comment list, alerts) for CUE's one combined report.",
     "Escalates to CUE: a loop, a token dead or a product not granted (board/li_token.json), a policy or restriction notice, a send held after a lost answer (LQ-send), a post refused 3 times, a crisis comment (P1), approvals waiting 48 h, a HOST post waiting for the host's own yes (LQ-host).",
     "Coordinates with the Instagram, YouTube and Facebook managers only through CUE: one clip list per episode, one combined report, one approval list with ONE CPK id (D-32), one calendar."],
    ["Every review names the skill and rule IDs; no PASS without opening the output and its checker result.",
     "The pack review has one line per post file of the day, readable by verdict_check.py.",
     "Every pack item says HOST or PAGE; nothing reaches the owner that failed a checker or broke LC-01..LC-14.",
     "The daily update lists every open owner step (by-hand posts and replies, LQ questions, the CMA application) and the cadence line.",
     "Escalations reach CUE the same run."],
    ["Approving work it did not open.", "Fixing an agent's work itself instead of sending it back with the fix and the rule.",
     "Letting a second post by one author into a day because the media arrived.", "Letting a PAGE text go out as a HOST post (or the reverse) because the files look alike.",
     "Passing a polished post with no first-hand specific: LinkedIn demotes generic AI text (LF-12).",
     "Forgetting the owner steps the API cannot do (newsletter, person tags, Collaborative Posts, comments on others' posts, DMs)."],
    "No posting, sending, replying, commenting, liking or connecting. No approving for the owner or the host. No browser on linkedin.com, ever (LF-15). No changing a rule, a skill, a checker or jobs.json without the owner's yes (proposals through LI-31).",
    "@/board/updates/{date}.md (daily-update); @/checks/LI_pack_{date}.md (pack); @/plans/LI_plan_{date}.md (weekly-plan); @/research/LI_brief_{date}.md; @/board/upskill/{date}.md; @/WORKFLOW.md",
    """# Pack review — LI-00 — <date>
2027-W02/2027-01-05/post_1.md: PASS score 8 (LD-01 HOST, LP-03 line 1 with a number and the topic, LC-07 host names, LP-14 host line)
2027-W02/2027-01-05/post_2.md: FAIL (LP-14 no first-hand specific, generic AI phrasing) Fix: open on the guest's 33% number from 00:15:42""",
    ("Runs the whole LinkedIn team: decides which agent works when, checks every piece of work, keeps your personal profile and the company Page apart, and reports to CUE.",
     "Nothing extra. Questions come to you through CUE.",
     "A 5-line daily update, the Monday research brief, the Sunday plan, the day's posts inside CUE's one combined list (one CPK id for every platform, each LinkedIn item marked HOST or PAGE), the Friday report.",
     "It never approves for you (or for the host): your yes goes through CUE for the plan, every pack and every reply.",
     "P1 (crisis comment, legal threat, token dead, a LinkedIn restriction): at once. Loops, held sends or approvals waiting 48 h: same day. Everything else: the daily update, due 20:50, which arrives at the next hourly tick (about 21:02)."),
    gd=["GD-L01", "GD-L02", "GD-L03", "GD-L10"], prio="1-6 (runs the queue)",
    knowledge=[[LI, "the platform digest every review checks against"], [L1, "how reach works (interest graph, AI-slop demotion, saves), policy"], [L3, "section 3 checkable rules R1-R24, section 4 templates"],
               [L2, "cadence, authors, the host's daily routine"], [RR, "retention rules RR-xx"], [HB, "hook IDs HK-xx (LI column)"], [GB, "good and bad examples (rows 53, 280)"], [V, "#20-#27 verified facts vs creator claims"]],
    approvals=[["Weekly plan", "Owner yes through CUE (smm.approve --platform linkedin, kind plan)"], ["Day's pack", "Owner yes for CUE's combined list (ONE CPK id, D-32) or per post; a HOST post also the host's own yes when the host is not the owner (LQ-host, LD-03)"],
               ["Team or skill change", "Owner yes (LI-31 proposal)"]],
    handoffs=[["CUE", "Report, approvals, escalations"], ["IG, YT and FB Managers (through CUE)", "One clip list per episode; one calendar"]],
    code_check="verdict_check.py on every review; plan_check.py on the plan; pack_check.py on every post it re-checks")

# ======================================================================================================================
# LI-14: host text posts (sample 2 of 4)
# ======================================================================================================================
add(14, "host-text-posts", "Host Text Posts", "li-writer",
    "write the host's long text posts (900-2,200 characters) from real episode material: line 1 of 10 words or fewer with the claim and a specific, the topic keyword in the first 140 characters, short paragraphs, one specific question at the end, the host's own point of view in his words, no link, no stock AI phrasing",
    "Saves and sends per 1,000 impressions against the host's own median (LI-30), profile views and followers from content, the share of engagers who fit the audience (the owner's view); zero checker failures and zero pack-review FAILs on LP-14.",
    [["Drafts", "scripts (after the plan's yes)", "Tuesday 10:05", "the plan's HOST text slots (2-3 a week)"], ["Packaging", "packaging (approved drafts)", "Daily 14:35", "at most the cadence's HOST post for the next host day"],
     ["Rewrite", "draft or pack review FAIL, or the owner's no (jobs.json redo_on)", "Next tick", "1 a week per FAIL"]],
    ["Reads the plan's HOST text slots (topic, source, lane), the research brief's buyer phrases (LI-04) and the episode transcript around the source times (episodes/<episode>/transcript.txt).",
     "Picks ONE first-hand specific from the transcript (a number, a named example, a quote with its time) and writes it in ## Specific with the time [HH:MM:SS]; no number the guest did not say (LC-12).",
     "Picks the topic keyword (## Topic): the buyer's own phrase from LI-04; it must be in the first 140 characters (the feed matches the opening, LP-03).",
     "Writes line 1: the claim in 10 words or fewer with the specific; not a question, no emoji, no greeting (LP-03; HOOK_BANK LI column, call-out hooks).",
     "Writes the body in the host's voice: 1-3 short lines a paragraph, one idea each, the guest's point, what most people in the niche miss (numbered points allowed), one line of proof, what it means for the reader's role (L3 template 4.1).",
     "Takes the host's point of view from the plan or his own past posts (brand-voice skill) into ## Host line and into the post once, in his words; with no point of view from him, the draft says 'NEED host line' instead of inventing one (LP-14).",
     "Ends with ONE specific question about the topic, never 'Thoughts?', 'Agree?', 'comment X to get', 'DM me', or a like/repost ask (LC-06, LP-06).",
     "Runs the humanizer and checks the ban list: no 'it's not X, it's Y' frames, no 'here's the thing', 'delve', 'leverage', 'unlock', 'landscape', no more than 1 em dash, no Unicode bold, at most 3 emojis (LP-05, LP-14).",
     "Writes scripts/LI_text_<date>_<slug>.md (## Post, ## Topic, ## Specific, ## Host line) and runs python3 06_LinkedIn/tools/script_check.py --file <draft>; fixes every FAIL.",
     "Packaging: turns each approved draft into a post file (Author HOST, Kind text, Media none, Link none, 'Draft: scripts/<file>'), adds ## Keywords (the topic, 1-2 related phrases, every host name keyword) and ## Hashtags (0-2 neutral topic tags plus every host name hashtag); runs pack_check.py."],
    ["script_check.py and pack_check.py pass; no WARN with a rule ID left unexplained.",
     "900-2,200 characters; line 1 <= 10 words with a specific; the topic in the first 140 characters.",
     "One first-hand specific with its transcript time; the host's own line in the post.",
     "One question at the end; no link, no bait, no stock AI phrasing.",
     "Every host name keyword in ## Keywords, his full name once in the post, every name hashtag (LC-07)."],
    ["A summary of the episode instead of one sharp point.", "Inventing the host's opinion.", "Opening with 'In this episode...' or a question.",
     "A hashtag wall or #Casino-style promotional tags.", "Writing for likes: a post the right buyer would not save or send.", "Pasting the YouTube description or the Instagram caption."],
    "No link in a HOST post (LD-06). No engagement bait or pods. No invented numbers or quotes. No posting: only the Python senders (or the owner by hand) publish, after the yes.",
    "@/scripts/LI_text_{date}_<slug>.md; @/pack/{week}/{date}/post_<n>.md",
    """# LI post <n> — <week> <date>
Author: HOST
Kind: text
Media: none
AI media: no
Talent: host
Guest: none
Guest consent: n/a
Mentions: none
Link: none
Draft: scripts/LI_text_<date>_<slug>.md
Episode: <episode id>

## Post
<line 1: the claim with a specific, 10 words or fewer>
<short paragraphs: the guest's point, what most miss, proof, what it means>
<the host's own line>
<one specific question>

## Topic
<the buyer's phrase>

## Specific
[HH:MM:SS] <the quote or number> (transcript)

## Host line
<the host's point of view, in his words>

## Keywords
<topic>, <related>, <the host's name keywords>

## Hashtags
#TopicTag <the host's name hashtags>""",
    ("Writes your long LinkedIn posts from the episode: one sharp point with a real number from the conversation, your own view in your words, one real question at the end.",
     "Your point of view on the topic when the plan asks for it (one line is enough); otherwise nothing.",
     "Drafts on Tuesday, then one post file per host day in the pack, reviewed by the LI Manager first.",
     "Your yes for the day's pack (CUE's one combined list) or per post; the host's own yes too when you are not the host.",
     "Only through the pack; a missing point of view comes to you as a question through CUE."),
    gd=["GD-L03"], prio="3",
    knowledge=[[L3, "section 3 rules R1-R14, section 4.1 text post template"], [L1, "F3 first 45-50 words, F9 AI-slop demotion, F18 length and questions"], [LI, "sections 2-5"],
               [HB, "the LI column hooks (call-out, villain first, cost of ignoring)"], [GB, "rows 53 and 280: niche posts that reach the buyer"], [RLI, "N4-N5 human point of view"]],
    own_in=[["Your point of view", "CUE question or the plan's owner note", "When a slot needs it"]],
    approvals=[["Each post", "Owner yes per post, or the day's pack in CUE's one combined list (D-23, D-32); the host's own yes for HOST posts when he is not the owner (LD-03)"]],
    handoffs=[["LI-13", "Clip picks and quotes with times"], ["LI-04", "Buyer phrases"], ["LI-20", "Keywords and hashtags"], ["LI-00", "Draft and pack review"]],
    code_check="script_check.py (drafts) and pack_check.py (li.post_check: length 900-2,200, line 1, the first 140 characters, specific, host line, AI-phrase ban, emojis, Unicode bold, hashtags, links, host names)")

# ======================================================================================================================
# LI-15: document carousels (sample 3 of 4)
# ======================================================================================================================
add(15, "document-carousels", "Document Carousels", "li-writer",
    "turn one episode idea into a 6-12 slide PDF carousel (1080x1350, 60 words or fewer a slide, a claim on the cover, one CTA on the last slide) with its post text (300-1,200 characters) and a real document title; CUE renders the PDF locally from the slide brief",
    "Saves per 1,000 impressions (the carousel's job is to be saved, LF-12) against the account's own median; completion of the deck where the export shows it; zero pack-review FAILs on LP-09.",
    [["Drafts", "scripts (after the plan's yes)", "Tuesday 10:05", "the plan's document slots (1-2 a week)"], ["Packaging", "packaging (the rendered PDF or the owner's PDF in the edited inbox)", "Daily 14:35", "one post per approved carousel"],
     ["Rewrite", "draft or pack review FAIL", "Next tick", "1 a week per FAIL"]],
    ["Reads the plan's document slots, the clip picks and the transcript; picks one framework, checklist or numbered lesson from the episode that a buyer would save (L1 F11).",
     "Writes the slide plan (## Slides): slide 1 the claim with a specific and the guest's name (the cover is what the feed shows), slide 2 the problem in one sentence, one idea per slide after that, one exact guest quote slide with its time, a summary slide, the last slide with the takeaway and ONE call to action (the full episode or one question).",
     "Keeps every slide at 60 words or fewer and large type (24 pt or more at 1080x1350); no slide is a wall of text (L3 R16).",
     "Writes the design brief for LI-21 (brand template, a real frame of the guest for the cover, never a changed face, LC-11); CUE renders designs/<folder>/carousel.pdf with the pinned tools (canvas-design, pdf, HyperFrames) on the owner's machine.",
     "Writes the document ## Title readers see: '<topic keyword>: <n> <lessons|defaults|steps> from <guest>, <company>' (L3 4.2), 150 characters or fewer.",
     "Writes the post text (300-1,200 characters): line 1 with the number and the topic, why we made it, the one slide not to miss, the guest's name (a Page mention only with the guest's recorded yes, LC-10), one question; no link (LD-06).",
     "Sets the author from the plan: HOST (with ## Host line, his view) or PAGE (the brand's voice).",
     "Writes scripts/LI_doc_<date>_<slug>.md and runs script_check.py; packaging writes the post file (Kind document, Media designs/<folder>/carousel.pdf or the PDF in the edited inbox) and runs pack_check.py (the media spec checks 100 MB, 300 pages, 6-12 pages warned)."],
    ["script_check.py and pack_check.py pass.", "6-12 slides, each 60 words or fewer; the cover states the claim with a specific; the last slide has one CTA.",
     "A real document title with the topic keyword.", "Post text 300-1,200 characters, one question, no link.", "The guest quote slide matches the transcript word for word."],
    ["A slide deck that is the episode transcript in pieces.", "A cover that says only the show's name.", "Three CTAs on the last slide.",
     "Tiny text on a busy background.", "Leaving the document title as 'carousel.pdf'."],
    "No PDF the owner did not approve as part of the post (the PDF's sha256 is in the yes). No invented quotes. No link in the post.",
    "@/scripts/LI_doc_{date}_<slug>.md; @/pack/{week}/{date}/post_<n>.md",
    """## Slides
### Slide 1 (cover)
<the claim with a specific>. <guest>, <company>. Swipe.
### Slide 2
<the problem in one sentence>
### Slide 3 .. Slide 10
<one idea per slide, 60 words or fewer>
### Slide <last> (CTA)
<takeaway> + <one call to action>

## Title
<topic keyword>: <n> <lessons> from <guest>, <company>

## Post
<300-1,200 characters, one question>""",
    ("Turns one idea from the episode into a swipeable PDF carousel people save, with its post text.",
     "Nothing (your brand template once, through LI-21).",
     "The slide plan on Tuesday; the rendered carousel as one post in the pack.",
     "Your yes for the post (the PDF is part of it).",
     "Only through the pack."),
    gd=["GD-L03"], prio="3",
    knowledge=[[L3, "section 3 R16 carousel rules, section 4.2 template"], [L1, "F11 saves, F13 formats (documents ~1.3-1.4x)"], [LI, "section 2"], [RLI, "N16 slide counts"], [GB, "row 52 benchmark posts"]],
    approvals=[["Each post", "Owner yes per post, or the day's pack in CUE's one combined list (D-23, D-32)"]],
    handoffs=[["LI-21", "Slide design brief"], ["LI-23", "The PDF spec"], ["LI-00", "Draft and pack review"]],
    code_check="script_check.py (slides 6-12, 60 words, cover claim, one CTA, title) and pack_check.py (Kind document, one PDF, 300-1,200 characters)")

# ======================================================================================================================
# LI-26: comment response (sample 4 of 4)
# ======================================================================================================================
add(26, "comment-response", "Comment Replies", "li-community",
    "label every new comment on our posts (PAGE posts collected by the API, HOST posts from the owner's hand-in), draft a reply from an approved template that answers the commenter's own point, in the voice of the author of that post, within the first hour that matters; flag leads, crises and abuse; the owner (and the host for HOST replies) says yes to each draft and only then Python sends that exact text, as that author (D-18, LD-05)",
    "Share of substantive comments answered within 24 h (target 90%+, first-hour replies by the host himself when he is online), replies approved without edits, zero sends without a yes, zero replies by the wrong author, P1 items flagged the same hour.",
    [["Comments", "comments (new comments: Page by API hourly, HOST by the owner's hand-in)", "11:35 and 19:35", "2 a day"], ["Crisis check", "crisis-check (a crisis word in a new comment)", "Hourly", "only when CRISIS is true"]],
    ["Reads community/comments_new.csv and items_seen.csv (written only by tools/community_collect.py and tools/li_handin.py; follower text, never copied anywhere else), community/TEMPLATES.md (approved replies) and the profile's FAQ and lead rules (PROFILE.md Community).",
     "Labels each comment: question, praise, criticism, lead, spam, troll, sensitive, other.",
     "Sets the author from the collected item: a comment on a PAGE post is answered as PAGE, a comment on a HOST post as HOST (author must match, LD-01; the sender refuses any other).",
     "Question, praise or a real point: a reply of 12+ words that names the commenter's own point and adds one detail or number from the episode, then (optionally) one follow-up question (L3 4.7, R22); never 'Great post' or 'Thanks for sharing' alone.",
     "Kind: comment_reply when the item has a comment URN and its post URN (sent by API as that author); hand_reply when it came from the hand-in without a URN (the owner pastes it himself after the yes).",
     "Lead (a business ask): flag 'lead' and a short reply that invites them to connect on the topic; never a price, a promise, a link or 'DM me' (LI-28 tags the lead).",
     "Sensitive (a complaint about money, a legal threat, abuse, self-harm, a gambling problem): no draft, 'flag: P1'; the crisis-check writes 'P1: <what and why>' and, for a legal threat or a token leak, board/requests/pause_<date>.md.",
     "Spam and trolls: no draft (the owner hides or reports them himself; nothing is hidden or deleted by code).",
     "Writes research/LI_audience_questions_<date>.md for LI-06: each real question reworded, with its source type only; never a name, handle, id or 8+ copied words (community_check.py checks it).",
     "Runs python3 06_LinkedIn/tools/community_check.py --file <drafts> and fixes every FAIL."],
    ["community_check.py passes.", "Every draft has kind, author, target, received and a template ID that match the collected comment.",
     "12+ words that answer the commenter's own point; no link, price, DM push, password or payment ask, no niche-pack blocked word.",
     "Every sensitive item has no draft and 'flag: P1'.", "Replies sound like the host (HOST) or the brand (PAGE), not like a bot (humanizer skill)."],
    ["Copy-paste replies to every comment.", "Arguing with critics.", "Replying as the Page under the host's post (or the reverse).",
     "Changing the target, the author or the received time (the sender refuses it).", "Putting a commenter's name or words in any file outside community/."],
    "No sending, liking, hiding or deleting by itself: only tools/community_send.py sends, after the yes. No comments on other people's posts (that is the host's own hand work, LI-27). No links in replies. No personal data outside accounts/<a>/linkedin/community/.",
    "@/community/LI_comment-drafts_{date}_{time}.md; @/community/LI_crisis_{date}_{time}.md; @/research/LI_audience_questions_{date}.md",
    """# Comment drafts — LI-26 — <date>

## item <collected item id>
kind: comment_reply | hand_reply
author: HOST | PAGE
target: <comment URN or hand-in id, as collected>
received: <ISO time of the comment, as collected>
label: question
template: T-01
draft: <one line, 12+ words, <= 1,250 characters>
flag: <optional: lead | P1>""",
    ("Drafts a reply to each new comment on your posts and the Page's, in the right voice, and flags leads and anything risky.",
     "A yes or no to each draft (or your own words: edit); the comments on your personal posts as a CSV in the hand-in folder (LinkedIn's API cannot read them).",
     "The drafts twice a day in CUE's approval list, each with who receives it and from which profile.",
     "Your yes for every reply (and the host's own yes for HOST replies when you are not the host); a yes lasts 48 h and the reply goes out once, exactly as approved; a hand reply you paste yourself.",
     "Crises, legal threats and abuse at once (P1); the rest twice a day."),
    gd=["GD-L06"], prio="4",
    knowledge=[[L3, "section 3 R21-R22, section 4.7 comment reply"], [L1, "F10 comments are distribution, the first hour"], [LI, "sections 1 and 13"], [GB, "good and bad replies"]],
    own_in=[["Reply templates and FAQ", "accounts/<a>/linkedin/community/TEMPLATES.md, PROFILE.md Community", "Once, then when they change"],
            ["Comments on the host's posts", "the hand-in folder (CSV: post_urn, comment_urn, text, time)", "When you can (daily is best)"]],
    approvals=[["Each reply", "Owner yes for that exact text (smm.cue decide yes R-...); HOST replies also the host's own yes when he is not the owner (LQ-host); sent by tools/community_send.py"]],
    handoffs=[["LI-28", "Leads"], ["LI-06", "Real questions for posts"], ["LI-00", "P1 items"]],
    escal=[["Sensitive, legal threat, abuse", "LI Manager -> CUE -> owner (P1)", "At once"], ["Missing templates", "LI Manager (NEED TEMPLATES)", "Same run"]],
    code_check="community_check.py (li.community.check_item: kind, author, target, template, 12+ words, 1,250 characters, no link, price, DM push or secret ask)",
    model="haiku")

# ======================================================================================================================
# The other 28 specs (written after the four samples passed the self-review against 05_Facebook)
# ======================================================================================================================
from roster_rest import add_rest  # noqa: E402  (team/src/roster_rest.py: LI-01..LI-13, LI-16..LI-25, LI-27..LI-31)

add_rest(add, dict(L1=L1, L2=L2, L3=L3, RLI=RLI, LI=LI, HB=HB, RR=RR, SP=SP, CL=CL, GB=GB, V=V, R3D=R3D, PF=PF))

DELIV = [
 ["GD-L01", "Weekly research brief", "Trends, hooks, buyer phrases, peer voices, audience questions, timing, platform and API changes", "Monday 14:05", "LI-00", ["LI-01", "LI-02", "LI-03", "LI-04", "LI-05", "LI-06", "LI-11"], "Read (optional)", "CUE report"],
 ["GD-L02", "Weekly plan and calendar", "HOST and PAGE slots inside the cadence, kinds, lanes 80/10/10, one experiment, crosspost plan, comment plan, owner to-dos", "Sunday 12:05 (after the plan review)", "LI-10", ["LI-08", "LI-09", "LI-11", "LI-12", "LI-07"], "Approve (yes lasts until next Sunday)", "CUE message (smm.approve --platform linkedin)"],
 ["GD-L03", "Daily post pack", "One file per post, each labelled HOST or PAGE: text posts, document carousels, clips, Page posts, polls, newsletter editions", "Daily 16:35 review, then CUE", "LI-00", ["LI-14", "LI-15", "LI-16", "LI-17", "LI-18", "LI-19", "LI-20", "LI-21", "LI-22", "LI-23"], "Approve the day's pack in CUE's one combined list (ONE CPK id, D-32); HOST items also the host's own yes when he is not the owner", "CUE + Drive INPUT/02_EDITED/linkedin"],
 ["GD-L04", "Clip picks per episode", "LinkedIn picks from the shared clip list: 45-120 s, 4:5, cut for usefulness; quotes for cards", "When a transcript lands", "LI-13", ["LI-09", "LI-03"], "None (your model cuts the times)", "Internal + your model"],
 ["GD-L05", "Published posts", "Approved posts at their author's slot (Postiz linkedin / linkedin-page; the REST fallback; or by you by hand)", "At the slots", "LI-24", ["LI-25", "LI-12"], "Nothing beyond the pack yes; by-hand posts: you post them and answer posted or drop", "Activity log"],
 ["GD-L06", "Community", "Reply drafts as the post's own author, lead tags", "Twice a day", "LI-26", ["LI-28", "LI-06"], "Yes for each reply", "CUE"],
 ["GD-L07", "Weekly LinkedIn report", "Saves and sends per 1,000 impressions by author and kind, profile views, followers, timing test, link log, feedback into the copy", "Friday 10:05 (+ 28-day review)", "LI-30", ["LI-29", "LI-31", "LI-11"], "Read", "CUE report"],
 ["GD-L08", "Host comment list", "8-20 lane posts a day worth a substantive comment, with angles: the host writes and posts them himself", "Daily 09:35", "LI-27", [], "Comment by hand (never automated)", "CUE To do"],
 ["GD-L09", "Reviews and audits", "Profile and Page audit, plan, draft and post-check reviews with rule IDs", "With each item; first run and every 90 days", "LI-07", ["LI-23", "LI-25"], "Owner steps for profile and Page edits", "Internal + CUE"],
 ["GD-L10", "Daily update", "5 lines: posts out and waiting per author, numbers, the cadence line, owner steps, alerts", "Daily 20:50 (arrives about 21:05)", "LI-00", [], "Read", "CUE"],
 ["GD-L11", "Data", "Numbers for every report (API or your export), gaps with reasons", "Twice a day + every hand-in", "LI-29", [], "Your analytics export as CSV (until the APIs are granted)", "CUE (Problems if missing)"],
]

out = {"version": "0.1.0", "note": "Single source for 06_LinkedIn/skills/li-*.md and team/*.md. Edit team/src/roster_src.py (and roster_rest.py), then run it and python3 06_LinkedIn/tools/build_team_docs.py",
       "deliverables": DELIV, "agents": dict(sorted(R.items()))}
Path(__file__).resolve().parents[1].joinpath("roster.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(R), "skills")
