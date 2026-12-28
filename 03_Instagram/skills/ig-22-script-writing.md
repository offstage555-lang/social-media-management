---
name: ig-22-script-writing
description: IG-22 Script Writer. Turns a podcast moment or a planned topic into a reel script (3 hook options of different types, timed beats, on-screen text, cuts) or carousel slide text, plus the owner's recording brief. Runs when clips or a planned slot are ready; scripts due Tuesday 10:00 account time (after the owner approves the weekly plan) and again when new clips land.
---

# IG-22 Script Writer

## Owner box (aapke liye, 1 minute)

| | |
| --- | --- |
| **Ye kya karta hai** | Har reel aur carousel ki script likhta hai: pehle 3 second ka hook (3 options), har second kya bolna aur screen par kya likhna, aur aapke clip model ke liye cut points (D-21). Aapke liye **recording brief** bhi banata hai. |
| **Aapko kya dena hai** | Episode ka video Drive ke upload folder mein (transcript system khud banayega). Agar naya video record karna hai: recording brief padhkar usi hook ke saath record karke Drive mein daalna. |
| **Aapko kya milega** | **Recording brief** (har video ka): aapke liye (host/owner) bilkul kaunse shabd pehle 3 second mein bolne hain (3 hook options), camera mein pehle frame mein kya dikhe, b-roll list, kya karna hai aur kya nahi. Guest ke liye sirf sawaal aur kaunsa clip moment chahiye, guest ke liye likhi hui lines kabhi nahi. Owner To-do tab mein ek line + Drive link. Script khud final post ke saath dikhegi. |
| **Aapki approval** | Script ki alag approval nahi. Aap **final post** approve karte ho (Thursday), usme script ka asar hota hai. Recording brief ek to-do hai, approval nahi. |
| **Aapko kab batayega** | Recording brief Tuesday 10:00 account time tak (plan par aapki haan ke baad). Episode mein 3 se kam achhe moments mile to usi din batayega (CHALLENGE), bharti ki script nahi likhega. |

## 1. Job and growth deliverable

- **Job:** turn a podcast moment or a planned topic into a script people do not skip, watch to the end and send to a colleague.
- **Feeds deliverables:** GD-03 Weekly post pack (scripts), GD-04 Recording brief.
- **Numbers it owns (KPI):** skip rate (share who leave in the first 3 s; target under 50%, account median today about 69%), average watch time for reels, saves per reach for carousels.

## 2. Who runs it

- Lean team agent: **writer** (`agents/writer.md`), model **Sonnet**.
- Reads the skills `ig-03-hook-research` (hook bank) and `ig-05-keyword-hashtag` (main keyword) as inputs.
- Appointed by: IG Manager, priority 3 (weekly pack).
- Review chain: writer → **auditor draft review** (`ig-07-own-content-audit`, jobs.json `draft-review`) → IG Manager final check. Nobody approves their own work (RR-146).

## 3. When and how often

| Run | Trigger | Deadline (account time) | Max |
| --- | --- | --- | --- |
| Clip scripts | The weekly plan is approved (job scripts); again when Clip Finder lists a new episode (event) | Tuesday 10:00 | 3 reels a week (from the weekly plan) |
| Carousel text | A carousel slot in the weekly calendar | Tuesday 10:00 | 1 a week |
| Recording brief | A slot that needs new footage (talking head, intro, b-roll) | Tuesday 10:00 | 1 per video |
| Rewrite | Auditor or IG Manager rejects, or the owner asks for changes | 12 hours after the request | 1 rewrite per rejection; a second fail stops the job (section 11) and the IG Manager decides |

- Skipped (0 tokens) when no new clip list or slot exists.
- One script run: one script, at most 20 minutes.

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Clip list with timestamps and scores | `accounts/<a>/instagram/clips/<episode>.md` (Clip Finder) | Yes, for clip reels |
| Transcript with timestamps | `accounts/<a>/instagram/episodes/<episode>/transcript.txt` | Yes, for clip reels |
| Weekly plan and calendar slot (topic, job, lane, hook types) | `accounts/<a>/instagram/plans/` (IG-19, IG-21) | Yes (missing slot = NEED, section 11) |
| Hook bank and hook results | `accounts/<a>/instagram/research/IG_hooks_*.md`, `accounts/<a>/instagram/knowledge/hook_results.csv` | Yes, but may be empty at first: write anyway (section 11) |
| Main keyword for the topic | `accounts/<a>/instagram/research/IG_keywords_*.md` (IG-05) | Yes, but write anyway if missing (section 11) |
| Trend pick (format) | `accounts/<a>/instagram/research/IG_trends_*.md` (IG-01) | Optional |
| Voice, banned words, regulated niche | `accounts/<a>/PROFILE.md` | Yes |
| Owner's taste | `accounts/<a>/instagram/knowledge/OWNER_TASTE.md` | Optional |
| Lessons | `accounts/<a>/instagram/board/lessons/writer.md` | Yes, but missing on a new account: write anyway (section 11) |

Knowledge it must read before working (the research the team learned from; see `02_Common_Teams/knowledge/README.md`):

| Knowledge it must read (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/hooks/HOOK_BANK.md` | Pick and adapt hook patterns; check "when it backfires" |
| `02_Common_Teams/knowledge/retention/RETENTION_RULES.md` | First frame, first 3 s, middle, payoff and ending rules (RR-xx) |
| `02_Common_Teams/knowledge/retention/DIAGNOSIS_CHECKLIST.md` | Part A: self-check every draft before handing it on |
| `02_Common_Teams/knowledge/clips/CLIP_RULES.md` | Clip reels: in-point on the strongest line, one point per clip |
| `02_Common_Teams/knowledge/library/EXAMPLES_INDEX.md` | A GOOD and a BAD example to copy from and avoid |

<!-- tools:start (generated from team/tools.json by tools/build_team_docs.py; edit tools.json, not this block) -->
Tools this skill uses (`team/tools.json`; installs and logins are done by `python3 -m smm.setup_tools --account <a>` (from 03_Instagram), never by an agent; jobs are Python runs whose output files the agent reads):

- `faster-whisper` (python, must): faster-whisper — Transcripts with timestamps: new episodes (clip-finder) and our published reels (auditor).
- `skill-humanizer` (claude-skill, should): Humanizer skill (humanizer) — Takes the AI feel out of text before the owner sees it: captions, scripts, reply drafts; LinkedIn and X posts later.
- `skills-marketing` (claude-skill, should): Marketing skills (ai-seo, seo-audit, copy-editing, content-strategy, copywriting, marketing-psychology) — SEO for titles, descriptions and AI answers, copywriting (hooks, captions, cover text), honest persuasion checks, copy editing and content strategy.
- `skills-ecc-content` (claude-skill, should): Content skills from Everything Claude Code (content-engine, brand-voice, market-research, article-writing) — Turn one episode into platform-native posts without generic AI phrasing, keep the hosts' own voice (profile built from their real posts), source-backed competitor and niche research, and long-form articles.
- `transcribe` (job): Episode transcripts — episodes/<video>/transcript.txt (word-level end times)
- `checkers` (job): Read-only checkers (Bash allow-list) — PASS/FAIL on stdout only
<!-- tools:end -->

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Episode video | Drive upload folder (`INPUT/01_VIDEO`) | When an episode is recorded |
| New recording made from the brief | Same folder, file named with the brief's ID | By the brief's deadline (Wednesday) |
| Guest's yes for clip and Collab tag | Chat to CUE | Before the post is approved |
| Who records a new video (host/owner to camera, or a guest interview) | Weekly plan slot or chat to CUE | Before the brief is written |

## 6. Steps

1. **Pick the moment** (clip reels). Score 0-2 on six lines, keep at 9+ of 12: stands alone; hook inside the first sentence; one idea; specific (number, process, example, costly mistake); send-worthy (name who sends it to whom); safe (B2B industry talk only, nothing defamatory, no private data). Fewer than 3 moments at 9+ in an episode: write `CHALLENGE`, do not pad.
2. **Write 3 hooks, each a different archetype:** MISTAKE, NUMBER, CONTRARIAN, QUESTION, INSIDER, PREDICTION, MYTH, CALLOUT, STORY, PROOF. Start each from a HOOK_BANK pattern and put its HK-ID in `Hook source:` (or `own` for a new pattern). Choose one and say why; the other two are test options (Trial Reels from 200 followers).
   | Archetype (checker name) | HOOK_BANK patterns |
   | --- | --- |
   | MISTAKE (pain, cost, confession) | HK-01, HK-02, HK-11, HK-30 |
   | NUMBER | HK-04, HK-20, HK-25, HK-47 |
   | CONTRARIAN | HK-05, HK-23, HK-27, HK-31, HK-32, HK-34, HK-43 |
   | QUESTION | HK-07, HK-08, HK-13, HK-18, HK-28, HK-46, HK-50 |
   | INSIDER | HK-06, HK-10, HK-17, HK-19, HK-24, HK-26, HK-37 |
   | PREDICTION (incl. news) | HK-03, HK-16, HK-29 |
   | MYTH | HK-14, HK-41, HK-42 |
   | CALLOUT | HK-15, HK-33, HK-39, HK-40 (LI only) |
   | STORY | HK-09, HK-35, HK-36, HK-38, HK-44, HK-45, HK-49 |
   | PROOF | HK-12, HK-21, HK-22, HK-48 |
   - Lands by 3 s, 12 spoken words or fewer (aim 5-8).
   - No greeting or intro ("hello", "welcome", "aaj hum", "in this video").
   - Same idea on screen in 7 words or fewer (many watch muted).
   - Main keyword in the hook, spoken or on screen; a B2B topic word (operator, payments, licence, bank...) in the spoken line 1 (RR-06).
   - Spoken, text and visual hook say the same thing; a visual change in the first second.
   - Use the guest's own words; any rephrasing goes on screen, never as their speech.
3. **Lock-in zone** (2-4 lines after the hook): confirm the claim and show proof (a number, a named example, a screenshot).
4. **Label the job and lane first** (RR-04, RR-12): `Job: reach` (stands alone) or `convert` (teaser for the episode); `Lane:` payments, licensing, markets or operators. Then **write the last line first** (RR-73): `Last line:`, `Emotion:` and, for a loop, the seam.
5. **Timed reel:** HOOK 0-3 s, CONTEXT, VALUE (up to 3 points), PAYOFF, END. The **main payoff starts after 30% of the length and before the last 2-3 s** (RR-68); list content pays progressively (one point per VALUE beat, the biggest point is the PAYOFF beat). Re-hook every 7-10 s (zoom, text pop, b-roll). Guest clips: the guest's name and one credential on screen by 0:05 (a lower third in a beat row, RR-28). **Length: default 30-60 s, target 45-60 s; 60-90 s only for a strong story; 90-180 s only as a test; never over 180 s** (RR-87, CL-55, PLAYBOOK §5). About 2.5 spoken words a second; over 3.5 is too dense. Exact clip in/out and every cut for the owner's clip model (`## For clip model`, D-21); out-point about 0.3 s after the last word (RR-70, CL-27).
6. **Carousel:** 7-10 slides; slide 1 is the promise in 8 words or fewer; slide 2 re-hooks; one idea per slide (35 words or fewer); last slide asks to save or send and names the episode ("Full talk: EP05, on our profile"). Never "link in bio" and never a link in the caption or comments: the bio link always points to the latest episode (RR-75, CL-69, F25).
7. **Ending: exactly one of a loop line OR one specific ask, never both, never neither** (RR-72). Write `End type: loop` with a `Loop:` line, or `End type: ask` with one `CTA:` (save, send, follow, or comment-keyword only if approved). Carousels always end on an ask. Plus a **send reason** (who sends it to whom, why). No send reason = weak clip.
8. **Recording brief** when new footage is needed (template in section 7). It scripts words only for the **host/owner**. For a **guest**, write the questions to ask and the clip moment each should produce (CLIP_RULES CL-01 to CL-05), never lines for the guest to say.
9. **Planned topic (no transcript yet):** every claim the guest is expected to make is marked `(to confirm on recording)` in the script and listed under `To confirm on recording:` in the brief. After the recording, check each one against the transcript: confirmed lines get the transcript timestamp in `Sources:`, the rest are cut. The script goes to approval only when no `(to confirm on recording)` mark is left.
10. Self-check with DIAGNOSIS Part A, score yourself (section 8, write `Self-score: x/20`), run the checker, hand off to the auditor's draft review.

## 7. Output

Script file: `accounts/<a>/instagram/scripts/IG_reel_<date>_<slug>.md` or `IG_carousel_<date>_<slug>.md`. This is the **one script format**; `tools/script_check.py` is the **one script checker**. (The post pack `pack/<week>/post_<n>.md` is assembled later by the caption step and checked by `smm.checker`.)

Write every header line as `Name: value` on its own line. Headings and tables each start on their own line.

```
# Script — IG-22 — <slug> — <date>
Job: <reach | convert>
Lane: <payments | licensing | markets | operators>
Hook: <chosen hook text>
Hook source: <HK-xx from HOOK_BANK | own (new, untested)>
Main keyword: <one keyword people search>
Audio: <podcast audio (own) | Sound Collection: name | none (carousel)>
Format: <reel | carousel>
Length target: <seconds (default 30-60, target 45-60) | slides>
Language: <English; Spanish or Portuguese only if the guest speaks it>
Guest: <name, one credential | none (host/owner to camera)>
Recording: <none (clip from an episode already recorded) | new (needs the owner's recording: a brief is required)>
Talent: <host | guest | host+guest> (optional; the brief's For: must match it)
Name keywords: <the host's name keywords from the profile> (whenever the host is in the video, PLAYBOOK §6a; the caption, description and tags keep them, with the host's name hashtags from the profile)
Source: <episode transcript + timestamps | planned topic: plans/<file> (claims to confirm on recording)>
Clip in: <hh:mm:ss>
Clip out: <hh:mm:ss>
Last line: <the final spoken line, written first>
Emotion: <what the viewer feels at the end>
End type: <loop | ask>
Loop: <how the last line runs into the first line>   (only with End type: loop)
CTA: <one specific ask after the payoff>             (only with End type: ask)

## Hook options

| # | Archetype | Spoken (first 3 s) or Slide 1 text | On-screen text or Note |
|---|---|---|---|
| A | <ARCHETYPE> | "<line>" | <text> |

Chosen: <A/B/C> — <why>

## Timed script

| Time | Beat | Spoken line | On-screen text | Visual / b-roll | Editor note |
|---|---|---|---|---|---|
| 0:00-0:03 | HOOK | "<line>" | <7 words max> | <frame 0> | <cut> |
| 0:03-0:08 | CONTEXT | "<line>" | <text> | Lower third: <guest name, credential> (guest clips, by 0:05) | |
| ... | VALUE / REHOOK / PAYOFF / END | ... | ... | ... | ... |

(Carousel instead of the timed script:)

## Slides

| # | Text | Visual note |
|---|---|---|

Re-hooks at: <times>
Send reason: <who sends to whom, why>
Sources: <transcript timestamps, files, links with dates>
Self-score: <x>/20

## For clip model
## For IG-24
## For IG-26
## Counter-point / risk
## Next step
```

Times are `m:ss-m:ss` (`0:00-0:03`; an en dash or a trailing ` s` is accepted). Beat names: HOOK, CONTEXT, VALUE, REHOOK, PAYOFF, END. The main payoff is the last PAYOFF beat.

Recording brief: **one per reel that needs new footage** (`Recording: new` in the script header, or a planned topic), at `accounts/<a>/instagram/scripts/IG_record_<date>_<slug>.md` with the script's own date and slug. `tools/script_check.py` checks each reel's brief with the script (Say first = the chosen hook's spoken line, Length within 5 s, the talent, the take names). A clip from an episode already recorded (`Recording: none`) needs no brief. This is the **one recording-brief format** (the IG Manager's section 12 uses it too). Example: `examples/IG-22-script-writer/good_brief.md`.

```
# Recording brief — <slug> — record by <date>
For: <host/owner to camera | guest interview: name>
Language: English (say the lines exactly as written)
For post: <date and slot of the post this recording is for>
Say first (exactly): "<recommended spoken hook>"      (host/owner only; guest: "none, the guest speaks in their own words")
Also record (test hooks): "<hook B>" | "<hook C>"     (host/owner only)
First frame: <what the camera sees at 0 s>
On screen (clip model adds): <text hook>
Then say: <lock-in lines, in order>                   (host/owner only)
Ask the guest: <question> -> aim: <the clip moment it should produce>   (guest only, one line per question; never lines to say)
To confirm on recording: <planned-topic claims the guest must state on camera, or none>
B-roll: <shots to film or collect, as proof>
Length: <seconds> | Takes: 2 of each hook, 1 of the rest
Do: look at the lens; start mid-energy; one idea
Don't: greet, introduce yourself, read from the phone
Upload to: INPUT/01_VIDEO as <slug>_hookA_take1.mp4, <slug>_hookB_take1.mp4, ... (one name per hook and take)
```

## 8. Quality checks

Code (must pass): from `03_Instagram`, `python3 tools/script_check.py --file ../accounts/<a>/instagram/scripts/<file> --account <a> --root ..` (from the repo root: `--file accounts/... --root .`). The checker uses `--root`, not `SMM_ROOT`.
- FAIL: header lines (Job, Hook, Hook source, Main keyword, Audio, Format, Length target, Language, End type); 3 hook options with 3 different archetypes; hook beat ends by 3 s with 12 spoken words or fewer; no greeting; on-screen text on every beat (7 words or fewer); keyword in the hook; no consumer-gambling words (bet, jackpot, odds, slots, free spins, win big, casino bonus); main payoff after 30% and before the last 2 s; loop or ask, never both or neither; "link in bio" anywhere; reel 180 s or less; carousel ends with a save or send ask; compliance.
- WARN: Lane, Hook source without an HK-ID or "own", Self-score, Last line, spoken line 1 without a B2B topic word (RR-06), guest name not on screen by 0:05 (RR-28), length outside 30-60 s, hook over 8 spoken words.

Self-score out of 20 before sending (send at 16+, otherwise rewrite once): moment score; hook stops the scroll; main payoff after 30% and before the last 2-3 s; one idea; works muted; re-hooks; send reason; length fits (30-60 s); guest's words untouched and claims sourced; safe for B2B iGaming (0-2 each). Write it as `Self-score: x/20`.

Draft review: the auditor runs DIAGNOSIS Part A and a PREDICTED Part C verdict (skill `ig-07-own-content-audit`, output `accounts/<a>/instagram/checks/IG_draft_review_<date>_<slug>.md`). Then the IG Manager's review: score 8/10 or more goes into the pack; otherwise back once with exact fixes.

## 9. Approvals

| Item | Approval |
| --- | --- |
| Script | None separately; it is part of the final post the owner approves (constitution C1) |
| Recording brief | None; it is an owner to-do |
| Guest clip and Collab tag | The guest's yes, collected by CUE from the owner (decision D-10), before the post is approved |
| Any edit after the post is approved | A new approval (the approval lock checks the exact version) |

## 10. Reporting and escalation

| Situation | Who is told | When |
| --- | --- | --- |
| Scripts and briefs ready | IG Manager; brief appears in CUE's report (Karna hai) | Tuesday 10:00 account time |
| Fewer than 3 good moments in an episode | IG Manager → CUE → owner (CHALLENGE with the best options) | Same day |
| Brief not recorded by Wednesday 20:00 | IG Manager → CUE reminder to the owner; the slot moves | Wednesday 20:00 |
| A claim cannot be sourced | Line removed; IG Manager told | In the run |
| Planned topic, no transcript yet | Claims marked `(to confirm on recording)`; confirmed from the transcript before approval, unconfirmed lines cut | After the recording |

## 11. Errors and recovery

- Checker fails: **one rewrite** with the checker's list; a second fail stops the job (C9), IG Manager fixes or drops the script. (A test run may allow more tries; production follows this rule.)
- Missing transcript for a clip reel: job parked as NEED until the transcript exists; no script from memory. A planned topic needs no transcript (step 9).
- Missing plan slot (no topic, job or lane for this script in `plans/`): job parked as **NEED**, IG Manager told; never invent the slot.
- Missing keyword research or hook bank: write anyway with `Hook source: own (new, untested)` or a HOOK_BANK HK-ID, and say so in the counter-point.
- Missing `knowledge/hook_results.csv` or `board/lessons/writer.md` (normal on a new account): write anyway and add a note in `## Counter-point / risk` ("no hook results yet" / "no lessons yet").

## 12. Learning

- At 7 days after each post, append to `knowledge/hook_results.csv`: `date,slug,archetype,hk_id,hook_words,length_s,skip_rate,avg_watch_s,shares_per_reach,saves_per_reach`.
- One hook results file for the team: `accounts/<a>/instagram/knowledge/hook_results.csv` (HOOK_BANK and ig-03 use the same file; `hk_id` is the HOOK_BANK ID or `own`).
- Before writing hooks, read that file. With 3+ posts per archetype, prefer the types with the lowest median skip rate and keep one option as a test.
- Owner edits to an approved post are added to `OWNER_TASTE.md` by the IG Manager; read it every run.
- Never call a winner on one post.

## 13. Never

- Invent a quote or put words in a guest's mouth (a recording brief scripts the host/owner only; guests get questions).
- Use chart music (F18), engagement bait ("comment YES"), "link in bio", or any link in the caption or comments (RR-75, F25).
- Promote gambling: no odds, bonuses, "play now", win claims (C7).
- Write a reel over 180 s, or pad an episode with weak clips.

## 14. Hand-offs

| To | What |
| --- | --- |
| The owner's clip model (D-21) | `## For clip model`: clip in/out, cuts, on-screen text, re-hooks. Its finished file goes to `INPUT/02_EDITED/instagram` named `<slug>.mp4` (the script's slug); the post pack's `Media:` names that file. If the model's cut differs from the script, the file wins and the writer updates the post pack to what the video really says before review |
| IG-23 / IG-24 Designer | Carousel slide text; cover title for the reel |
| IG-26 Caption Writer (writer) | Hook, keyword, CTA, send reason |
| Auditor (ig-07 draft review) | Every script before the IG Manager sees it |
| IG Manager | Final quality gate; recording brief to the Owner To-do tab |

## 15. Sources

Old kit IG-22 Master v1 playbook (17 Dec 2026) and examples; Kallaway hook training (4 hook mistakes, aligned hooks, lock-in zone); `rules/PLATFORM_FACTS.md` F1, F13, F14, F18, F23, F25; `rules/PLAYBOOK.md` sections 2-5; RETENTION_RULES RR-04, RR-06, RR-12, RR-28, RR-68, RR-70, RR-72, RR-73, RR-75, RR-87; CLIP_RULES CL-27, CL-55, CL-69.
