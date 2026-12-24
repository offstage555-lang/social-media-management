---
name: ig-22-script-writing
description: IG-22 Script Writer. Turns a podcast moment or a planned topic into a reel script (3 hook options of different types, timed beats, on-screen text, cuts) or carousel slide text, plus the owner's recording brief. Runs when clips or a planned slot are ready; scripts due Tuesday 18:00 IST.
---

# IG-22 Script Writer

## Owner box (aapke liye, 1 minute)

| | |
| --- | --- |
| **Ye kya karta hai** | Har reel aur carousel ki script likhta hai: pehle 3 second ka hook (3 options), har second kya bolna aur screen par kya likhna, aur editor ke liye cut points. Aapke liye **recording brief** bhi banata hai. |
| **Aapko kya dena hai** | Episode ka video Drive ke upload folder mein (transcript system khud banayega). Agar naya video record karna hai: recording brief padhkar usi hook ke saath record karke Drive mein daalna. |
| **Aapko kya milega** | **Recording brief** (har video ka): bilkul kaunse shabd pehle 3 second mein bolne hain, camera mein pehle frame mein kya dikhe, kya karna hai aur kya nahi. Owner To-do tab mein ek line + Drive link. Script khud final post ke saath dikhegi. |
| **Aapki approval** | Script ki alag approval nahi. Aap **final post** approve karte ho (Thursday), usme script ka asar hota hai. Recording brief ek to-do hai, approval nahi. |
| **Aapko kab batayega** | Recording brief Tuesday 18:00 IST tak. Episode mein 3 se kam achhe moments mile to usi din batayega (CHALLENGE), bharti ki script nahi likhega. |

## 1. Job and growth deliverable

- **Job:** turn a podcast moment or a planned topic into a script people do not skip, watch to the end and send to a colleague.
- **Feeds deliverables:** GD-03 Weekly post pack (scripts), GD-04 Recording brief.
- **Numbers it owns (KPI):** skip rate (share who leave in the first 3 s; target under 50%, account median today about 69%), average watch time for reels, saves per reach for carousels.

## 2. Who runs it

- Lean team agent: **writer** (`agents/writer.md`), model **Sonnet**.
- Reads the skills `ig-03-hook-research` (hook bank) and `ig-05-keyword-hashtag` (main keyword) as inputs.
- Appointed by: IG Manager, priority 3 (weekly pack).

## 3. When and how often

| Run | Trigger | Deadline (IST) | Max |
| --- | --- | --- | --- |
| Clip scripts | Clip Finder's list for a new episode is ready | Tuesday 18:00 | 3 reels a week (from the weekly plan) |
| Carousel text | A carousel slot in the weekly calendar | Tuesday 18:00 | 1 a week |
| Recording brief | A slot that needs new footage (talking head, intro, b-roll) | Tuesday 18:00 | 1 per video |
| Rewrite | IG Manager rejects, or the owner asks for changes | 12 hours after the request | 2 rewrites per script; then IG Manager decides |

- Skipped (0 tokens) when no new clip list or slot exists.
- One script run: one script, at most 20 minutes.

## 4. Inputs from the system

| Input | Where | Needed? |
| --- | --- | --- |
| Clip list with timestamps and scores | `accounts/<a>/instagram/clips/<episode>.md` (Clip Finder) | Yes, for clip reels |
| Transcript with timestamps | `accounts/<a>/instagram/episodes/<episode>/transcript.txt` | Yes, for clip reels |
| Weekly plan and calendar slot | `accounts/<a>/instagram/plans/` (IG-19, IG-21) | Yes |
| Hook bank and hook results | `research/IG_hooks_*.md`, `knowledge/hook_results.csv` | Yes (bank may be empty at first) |
| Main keyword for the topic | `research/IG_keywords_*.md` (IG-05) | Yes |
| Trend pick (format) | `research/IG_trends_*.md` (IG-01) | Optional |
| Voice, banned words, regulated niche | `accounts/<a>/PROFILE.md` | Yes |
| Owner's taste | `accounts/<a>/instagram/knowledge/OWNER_TASTE.md` | Optional |
| Lessons | `board/lessons/writer.md` | Yes |

Knowledge it must read before working (the research the team learned from; see `02_Common_Teams/knowledge/README.md`):

| Knowledge it must read (repo root paths) | Used for |
| --- | --- |
| `02_Common_Teams/knowledge/hooks/HOOK_BANK.md` | Pick and adapt hook patterns; check "when it backfires" |
| `02_Common_Teams/knowledge/retention/RETENTION_RULES.md` | First frame, first 3 s, middle, payoff and ending rules (RR-xx) |
| `02_Common_Teams/knowledge/retention/DIAGNOSIS_CHECKLIST.md` | Part A: self-check every draft before handing it on |
| `02_Common_Teams/knowledge/clips/CLIP_RULES.md` | Clip reels: in-point on the strongest line, one point per clip |
| `02_Common_Teams/knowledge/library/EXAMPLES_INDEX.md` | A GOOD and a BAD example to copy from and avoid |

## 5. Inputs from the owner

| What | Where | When |
| --- | --- | --- |
| Episode video | Drive upload folder (`INPUT/01_VIDEO`) | When an episode is recorded |
| New recording made from the brief | Same folder, file named with the brief's ID | By the brief's deadline (Wednesday) |
| Guest's yes for clip and Collab tag | Chat to CUE | Before the post is approved |

## 6. Steps

1. **Pick the moment** (clip reels). Score 0-2 on six lines, keep at 9+ of 12: stands alone; hook inside the first sentence; one idea; specific (number, process, example, costly mistake); send-worthy (name who sends it to whom); safe (B2B industry talk only, nothing defamatory, no private data). Fewer than 3 moments at 9+ in an episode: write `CHALLENGE`, do not pad.
2. **Write 3 hooks, each a different type:** mistake, number, contrarian, question, insider, prediction, myth, callout, story, proof. Choose one and say why; the other two are test options (Trial Reels from 200 followers).
   - Lands by 3 s, 12 spoken words or fewer (aim 5-8).
   - No greeting or intro ("hello", "welcome", "aaj hum", "in this video").
   - Same idea on screen in 7 words or fewer (many watch muted).
   - Main keyword in the hook, spoken or on screen.
   - Spoken, text and visual hook say the same thing; a visual change in the first second.
   - Use the guest's own words; any rephrasing goes on screen, never as their speech.
3. **Lock-in zone** (2-4 lines after the hook): confirm the claim and show proof (a number, a named example, a screenshot).
4. **Timed reel:** HOOK 0-3 s, CONTEXT, VALUE (up to 3 points), PAYOFF before 70% of the length, END line that loops to the hook. Re-hook every 7-10 s (zoom, text pop, b-roll). Length 20-45 s by default, 60 s for a strong story, never over 180 s. About 2.5 spoken words a second; over 3.5 is too dense. Exact clip in/out and every cut for the editor.
5. **Carousel:** 7-10 slides; slide 1 is the promise in 8 words or fewer; slide 2 re-hooks; one idea per slide (35 words or fewer); last slide asks to save or send and points to the episode ("link in bio", never our link in comments).
6. **One CTA** (save, follow, send, comment-keyword only if approved, or none) and a **send reason** (who sends it to whom, why). No send reason = weak clip.
7. **Recording brief** when new footage is needed (template in section 7).
8. Score yourself (section 8), run the checker, hand off.

## 7. Output

Script file: `accounts/<a>/instagram/scripts/IG_reel_<date>_<slug>.md` or `IG_carousel_<date>_<slug>.md`.

```
# Script — IG-22 — <slug> — <date>
Hook: <chosen hook text>
Hook source: <hook bank id | new, untested>
Main keyword: <one keyword people search>
Audio: <podcast audio (own) | Sound Collection: name | none (carousel)>
Format: <reel | carousel>
Length target: <seconds | slides>
Language: <...>
Source: <episode / brief path>
Clip in: <hh:mm:ss>
Clip out: <hh:mm:ss>

## Hook options
| # | Archetype | Spoken (first 3 s) or Slide 1 text | On-screen text or Note |
Chosen: <A/B/C> — <why>

## Timed script   | Time | Beat | Spoken line | On-screen text | Visual / b-roll | Editor note |
## Slides         | # | Text | Visual note |

Re-hooks at: <times>
CTA: <one>
Send reason: <who sends to whom, why>
Sources: <transcript timestamps, files, links with dates>
## For VE-00 / For IG-23 / For IG-24 / For IG-26
## Counter-point / risk
## Next step
```

Recording brief: `accounts/<a>/instagram/scripts/IG_record_<date>_<slug>.md`, linked in the sheet's **Owner To-do** tab.

```
# Recording brief — <slug> — record by <date>
Say first (exactly): "<spoken hook>"
First frame: <what the camera sees at 0 s>
On screen (editor adds): <text hook>
Then say: <lock-in lines, in order>
Length: <seconds> | Takes: 2 of the hook, 1 of the rest
Do: look at the lens; start mid-energy; one idea
Don't: greet, introduce yourself, read from the phone
Upload to: INPUT/01_VIDEO as <slug>_take1.mp4
```

## 8. Quality checks

Code (must pass): `python3 03_Instagram/tools/script_check.py --file <script> --account <a> --root .`
- 3 hook options with 3 different types; hook beat ends by 3 s with 12 spoken words or fewer; no greeting; on-screen text on every beat; keyword in the hook; reel 180 s or less; carousel ends with a save or send ask; no consumer-gambling lines.

Self-score out of 20 before sending (send at 16+, otherwise rewrite once): moment score; hook stops the scroll; promise paid before 70%; one idea; works muted; re-hooks; send reason; length fits; guest's words untouched and claims sourced; safe for B2B iGaming (0-2 each).

IG Manager review: score 8/10 or more goes into the pack; otherwise back once with exact fixes.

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
| Scripts and briefs ready | IG Manager; brief appears in Owner To-do | Tuesday 18:00 IST |
| Fewer than 3 good moments in an episode | IG Manager → CUE → owner (CHALLENGE with the best options) | Same day |
| Brief not recorded by Wednesday 20:00 | IG Manager → CUE reminder to the owner; the slot moves | Wednesday 20:00 |
| A claim cannot be sourced | Line removed; IG Manager told | In the run |

## 11. Errors and recovery

- Checker fails: one rewrite with the checker's list; second fail stops the job (C9), IG Manager fixes or drops the script.
- Missing transcript: job parked as NEED until the transcript exists; no script from memory.
- Missing keyword or hook bank: write with "Hook source: new, untested" and say so in the counter-point.

## 12. Learning

- At 7 days after each post, append to `knowledge/hook_results.csv`: `date,slug,archetype,hook_words,length_s,skip_rate,avg_watch_s,shares_per_reach,saves_per_reach`.
- Before writing hooks, read that file. With 3+ posts per archetype, prefer the types with the lowest median skip rate and keep one option as a test.
- Owner edits to an approved post are added to `OWNER_TASTE.md` by the IG Manager; read it every run.
- Never call a winner on one post.

## 13. Never

- Invent a quote or put words in a guest's mouth.
- Use chart music (F18), engagement bait ("comment YES"), or our own link in comments.
- Promote gambling: no odds, bonuses, "play now", win claims (C7).
- Write a reel over 180 s, or pad an episode with weak clips.

## 14. Hand-offs

| To | What |
| --- | --- |
| VE-00 Video editor (02_Common_Teams, or the owner's editor folder) | Clip in/out, cuts, on-screen text, re-hooks |
| IG-23 / IG-24 Designer | Carousel slide text; cover title for the reel |
| IG-26 Caption Writer (writer) | Hook, keyword, CTA, send reason |
| IG Manager | Quality gate; recording brief to the Owner To-do tab |

## 15. Sources

Old kit IG-22 Master v1 playbook (17 Dec 2026) and examples; Kallaway hook training (4 hook mistakes, aligned hooks, lock-in zone); `rules/PLATFORM_FACTS.md` F1, F13, F14, F18, F23; `rules/PLAYBOOK.md` sections 2-3.
