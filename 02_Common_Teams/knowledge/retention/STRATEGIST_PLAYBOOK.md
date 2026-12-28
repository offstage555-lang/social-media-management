# STRATEGIST_PLAYBOOK: judging videos, choosing topics, running the week

> **D-27:** researched for the example account (OFFSTAGE: a B2B iGaming interview podcast, examples/accounts/offstage). For any account, "the brand" is the profile's `brand_name`, niche rules come from its niche pack and the audience from its profile.

**Who reads this:**
- The Instagram strategist (IG-19), who plans, judges and picks the experiment.
- The auditor (IG-07), who reviews every draft script (DIAGNOSIS Part A plus a PREDICTED Part C verdict) before the IG Manager sees it.
- The IG Manager, acting as reviewer. It re-checks every verdict, draft review and plan against this file, using the same rule IDs, so it can find what the strategist or auditor missed. Nobody approves their own work (RR-146).

Later platform teams (YouTube, LinkedIn, Facebook) use it too, with their own platform codes.

**Built:** 24 Dec 2026, from our own research, in our own words. **Audience:** international B2B iGaming people (operators, payments/PSPs, licensing, compliance, affiliates) in EU/UK, LatAm and North America. Not India.

**This file tells you how and in what order. The rules themselves live elsewhere, so cite them and don't copy them:**
- `RETENTION_RULES.md`: RR-01 to RR-146, the Never list, and disagreements D-1 to D-17.
- `DIAGNOSIS_CHECKLIST.md`: Part A (draft check, questions A1-A45), Part B (data tree, Steps 1-8), Part C (verdict format).
- `../hooks/HOOK_BANK.md`: hook patterns HK-01 to HK-50 and hook tests T1-T11.
- `../clips/CLIP_RULES.md` (CL-xx): clip rules.
- `../library/EXAMPLES_INDEX.md` and `../library/GOOD_BAD_EXAMPLES.csv`: the good and bad example library.

Research sources (under `../research/cross_platform/round3_good_bad/`): C2 = `C2_fail_reviews.md`, C9 = `C9_b2b.md`, R3E = `R3_E_b2b_reedits.md`.

---

## 1. How to judge any reel or video: GOOD, BAD or MIXED

Do the steps in this order and stop where the checklist tells you to. Every finding cites a rule ID. If you write "felt slow" without an ID, it is not a finding.

**Step 0: Is it judgeable yet?**
- Check the minimums: about 72 h old for a reel or Short (about 7 days for long-form), a few hundred views at least, and a comparison with our own median for the same platform, similar length and same age (RR-113).
- If it isn't judgeable, the verdict is **TOO EARLY**. Give a re-check date and stop.

**Step 1: Name the job before reading any number.**
- Was the video meant for reach or for convert (RR-04)? Which lane was it in (RR-12)? Who was the buyer (RR-02)?
- The job decides which number counts most:
  - Reach: views per reach, share rate, non-follower share.
  - Convert: follows, profile visits, buyer comments and clicks (RR-112).

**Step 2: Sort the failure type.** This changes the fix completely, so do it before reading the curve (C2 §4.1, C2 3.20; RR-114, RR-131).

| Failure type | Symptom | What it means | Fix (not the hook) |
|---|---|---|---|
| **Reach ceiling** (account-level) | Every post sits in the same narrow view band; non-follower reach close to 0%; good and bad posts perform the same | The account isn't trusted or recommended (posting gaps, past pods or bought followers, not eligible for recommendations) | Check account status and eligibility first (V #12); post regularly; never rewrite hooks to fix this |
| **Distribution flop** | About 0-400 views, mostly not from the feed or from external links | The platform never really tested it | Don't re-edit. Check posting pace, topic words (RR-06) and traffic source; read the next post |
| **Quality flop** | Shown to a test audience (around 1-3k), then dropped | Viewers rejected it: swipe, 3-s hold or watch time failed | Run DIAGNOSIS_CHECKLIST Part B Steps 2-7 and fix the first failing step |
| **Topic ceiling** | Good retention and share numbers, but views stall at a level | Not enough people want this topic or niche | Change the topic or angle, not the edit (RR-01, RR-10) |

**Step 3: Run DIAGNOSIS_CHECKLIST Part B (Steps 1-8).**
- The first step that fails is the main cause.
- For each dip, write the second, the cause, the fix and the rule ID (RR-125).

**Step 4: Check the rates, not only retention.**
- Share rate, sends per reach, follows per 1k views and buyer engagers, all against our median (RR-119, RR-132).
- A video can hold viewers well and still be BAD for a convert job.

**Step 5: Choose the verdict using the rules in Part C of DIAGNOSIS_CHECKLIST.**
- **GOOD**: at or above our median on the first gate (skip rate, stayed-to-watch or CTR), on the hold, and on at least one rate. No unexplained major dip.
- **BAD**: below median on the first gate or the hold, OR any cliff caused by a Never-list item.
- **MIXED**: one layer good and another bad. Name the layer to fix. Common patterns:
  - Strong hold, weak shares: the send reason was weak (RR-03).
  - Big views from the wrong audience: topic words or frame contents (RR-06).
  - Good hook, weak ending (RR-68 to RR-75).
- Never decide GOOD or BAD from views alone (RR-112).

**Step 6: Write ONE next action** (RR-127, RR-145): one change, where it gets tested (Trial Reel or the next upload), and when to re-check.

**Step 7: Set confidence (Part C):**
- **HIGH**: big enough sample, the cause was confirmed by replaying the dip, and the rules used are at evidence level O, D or C.
- **MEDIUM**: one of those three is missing.
- **LOW**: small sample, only Op rules, or a threshold we haven't calibrated on our own data yet. Most verdicts will be LOW or MEDIUM until we have about 20 posts per platform.

**What the reviewer re-checks (IG Manager):**
1. The failure type is right. A distribution flop must never be "fixed" by re-editing.
2. Every drop point has a second, a cause and a rule ID.
3. The verdict matches the Part C rules.
4. There is exactly one next action.
5. The confidence level is honest.
6. The Never list is clear (fake engagement, stitched quotes, logo first, gambling words, fake loops, AI people).

If any check fails, the reviewer sends the verdict back with the item number.

---

## 2. Topic and format choice for a B2B iGaming interview podcast

### 2.1 What holds a professional audience

| Holds them | Why | Rules / source |
|---|---|---|
| Line 1 names their job or market plus one pain or number ("If you run payments for an operator in Brazil...") | They know at once that it's for them | RR-103; C9 3.1; R3E 9.4.3 |
| A fresh industry story: this week's ruling, launch or payments incident | Timeliness was behind the one B2B clip in our research that went mega-viral (C9 3.7) | RR-10 |
| A number from the guest that isn't public | Proprietary data beats opinion; people send it on | RR-109; R3E 9.4.10 |
| Proof on screen while the claim is said (regulator page, anonymised dashboard, deal figure) | Professionals trust what they can see | RR-54, RR-55; C9 3.4 |
| Real human moments: a laugh, a disagreement, an admitted mistake | Authentic emotion lifts B2B video a lot (LinkedIn's own study, second-hand) | RR-65, RR-108; R3E 9.4.4 |
| A named expert or executive in frame 1 with a lower third | Experts and executives lift attention (LinkedIn study, second-hand) | RR-106; R3E 9.4.2 |
| "How we did X" from someone who did it | Lived experience beats generic advice | RR-110; R3E 9.4.14 |
| Contrarian or A-or-B takes, tension between people | People pick a side and comment or send it | RR-83; C7 3.8 |
| A reframe device for dry topics: versus, a vivid comparison, a strong take, behind-the-scenes access | Turns compliance and licensing material into a story | RR-110; R3E 9.4.13 |
| One takeaway per clip, written into the title or caption | Easy to repeat to a colleague | RR-85; C9 3.9 |

### 2.2 What bores them (or makes them leave)

| Bores them | Rules / source |
|---|---|
| Banter, studio news, sponsor reads, games or bloopers before the first payoff (the low-view B2B episodes in C9 all opened like this) | RR-104; C9 3.2 |
| Logo, brand sting or company name in the first seconds | RR-105, RR-15; R3E 9.4.1 |
| Buzzwords instead of a mechanism: "leading", "AI-powered", "innovative solutions" | RR-107; C9 3.6 |
| Safe, general and stance-free: nothing a professional would repeat | C9 §4 |
| A half-committed skit; do comedy fully or not at all (library row 397) | RR-111; C9 3.8 |
| Raw hour-long webinar or Zoom uploads (library row 44) | RR-96, RR-100 |
| A title that promises a diagnosis and then delivers an advert | C9 3.3 |
| Reading a script word for word, flat energy, bad audio | RR-64; C9 §4 |
| Heavy, frantic "creator" editing on expert talk; this audience is older | RR-99; R3C 3.2 (in RETENTION_RULES sources) |

### 2.3 Format choice by job

| Job | Format | Platform | Rules |
|---|---|---|---|
| Reach (new people) | 30-60 s self-contained clip: contrarian take, number, admission or reframe; a named series once a topic works | IG, YS, FB | RR-83 to RR-87, RR-13 |
| Reach (timely) | 60-90 s expert reaction to fresh news | LI, IG, FB | RR-10; HOOK_BANK HK-29 |
| Convert (buyers) | Teaser plus link; 7-15 min chaptered topic videos; the full episode | YL, LI | RR-04, RR-100; R3E 9.4.12 |
| Trust | The host speaking to camera; proof and case-study clips | IG, LI | RR-92; C9 3.15 |
| Saves | A checklist or how-to carousel or reel, paired with a send angle | IG, LI | RR-05 |

**Two goals, two scoreboards.**
- Reach posts are judged on share rate and non-follower reach.
- Convert posts are judged on buyer follows, comments and clicks.
- A post with 5k impressions that reaches the right buyers can beat one with 100k that doesn't (library row 53; RR-112).

**Topic test before a slot is approved (all must pass):**
- One named buyer (RR-02).
- A send reason (RR-03).
- One lane (RR-12).
- B2B words with no gambling vocabulary (RR-06).
- A planned payoff sentence (RR-83).
- The stranger test (RR-84).

---

## 3. Picking a GOOD and a BAD example for a plan slot

Each slot in the weekly plan carries one GOOD and one BAD library row. Their job is to show the editor and the writer what the slot should and shouldn't look like.

1. **Name the slot's main risk** as one checklist question from DIAGNOSIS_CHECKLIST Part A. Examples:
   - A clip with a long setup: A14 (moved hook) or A20 (no background block).
   - A list format: RR-51.
2. **Filter the CSV** (`../library/GOOD_BAD_EXAMPLES.csv`):
   - `platform`: map it to our code with EXAMPLES_INDEX §2. For IG slots, first choose Instagram Reels, IG Reels or Shorts/IG rows, then "Any" rows.
   - `verdict`: normalise it with EXAMPLES_INDEX §3. Treat FIX and PAIR rows as both a GOOD and a BAD example, because they show the before and the after.
   - The lesson: match `strategy_rule`, `why` and `fix` to the slot's risk. Search those three columns for the rule's key words.
3. **Prefer, in this order:**
   1. Rows from the 60-row shortlist (EXAMPLES_INDEX §4, especially §4.5 podcast clips and §4.7 B2B).
   2. Rows from agents 7, 9 and C9 (podcast and B2B).
   3. Rows with a real `source` timestamp, not "same" or a pattern.
   - Pattern or hypothetical rows (no single video) are teaching cases, not evidence. Use them only if nothing real fits.
4. **The pair must teach the same lesson.** The GOOD row does the thing the BAD row gets wrong (for example, row 61 opens on the payoff and row 62 opens on a wide studio frame). Don't pair unrelated rows.
5. **Check against our rules.** If a row's `strategy_rule` conflicts with RETENTION_RULES, the rule file wins. Don't use that row; note the conflict for the next research round.
6. **Compliance check.** Never pick a consumer-gambling example as a GOOD model, whatever its views. B2C creator rows are fine for craft only (cuts, captions, loops), never for tone or topic.
7. **Write it into the plan as:** `GOOD: row N (one-line why) / BAD: row M (one-line why) / lesson: RR-xx`.

---

## 4. Weekly strategist routine

The same days every week. The IG Manager reviews before anything goes to the owner.

| When | Task | Output | Rules |
|---|---|---|---|
| **Mon, part 1: verdicts** | Write a Part C verdict for every reel or video old enough from last week; mark too-early ones TOO EARLY with a re-check date | One verdict block per post | §1 above; DIAGNOSIS_CHECKLIST Part C |
| **Mon, part 2: patterns** | Count the main causes across all verdicts; update the dip log (cause, second, fix); note any "no rule: new pattern" | Top 3 causes this week, as rule IDs | RR-125, RR-146 |
| **Mon, part 3: medians** | Update our trailing medians: skip rate, % at 10 s, watch time by length, share rate, follows per 1k views | Updated medians table | RR-113, RR-117 to RR-119 |
| **Tue: plan** | Fill the slots: topic (passes the §2.3 topic test), job, lane, hook types from HOOK_BANK, a GOOD/BAD example pair (§3), the predicted risk as a Part A question | Weekly plan | RR-01 to RR-13 |
| **Tue: experiment** | Pick ONE experiment (below) | Experiment card | RR-139 to RR-142 |
| **Wed-Fri: draft checks** | The auditor (IG-07) runs Part A and a PREDICTED Part C verdict on every script and edit before it goes to the owner; sends back with question numbers. The strategist reads the result for the plan, the IG Manager re-checks | `checks/IG_draft_review_<date>_<slug>.md` per draft | DIAGNOSIS_CHECKLIST Part A, Part C; RR-146 |
| **Next Mon: experiment verdict** | Judge the experiment against its card | Keep / drop / re-test | Below |

**The experiment card (one per week, one variable):**
- **Question:** taken from the open tests. Examples:
  - 4-word vs 9-word text hook (D-1).
  - Low music under the hook vs none (D-2).
  - Loop ending vs clean payoff ending on an interview clip (RR-72).
  - Pain framing vs positive framing (D-17).
  - Guest credential first vs stakes line first (HOOK_BANK).
- **Change only:** the hook text or the first scene. Everything after about 3-8 s stays identical (RR-142). On IG, use Trial Reels with real differences in the first 3 s (RR-139), within our cap of 5 a week, with the owner approving each (RR-141).
- **Decide in advance:** the main metric and the win line. Hook tests use, in order: 3-s hold or skip rate vs median, then retention at the end, then non-follower reach, then buyer follows (RR-142). Trial gates are in RR-140.
- **How to judge it:**
  - A win needs a clear gap on the main metric, with no loss on the gate before it. Same posting window, similar reach.
  - One result is a hint, not a rule. Repeat the winner 2-3 times before changing a default in RETENTION_RULES (RR-144).
  - Log everything: date, change, numbers at 24 h and 72 h (RR-146).
  - When a disagreement default (D-n) is settled by our own data, propose the change to the owner. Don't edit the rule file without approval.

---

## 5. Where sources disagree: the default we use

Full reasoning is in RETENTION_RULES "Where sources disagree".

| # | Topic | Default we use |
|---|---|---|
| D-1 | Text hook length | 3-6 words, 7 at most; 2-3 key words larger |
| D-2 | Music under the hook | IG/YS: a low bed only if the voice is clearly on top; LI/FB: none |
| D-3 | Visual change cadence | Shorts: shot change every 3-10 s; long-form: a meaningful change every 20-40 s |
| D-4 | Cut every pause? | Tight on information runs; hold 0.5-1.5 s on reveals and punchlines |
| D-5 | Caption style | 1-3 word bursts, one line, no bouncing; plainer on LI |
| D-6 | Sound-effect level | -10 to -15 dB, sized to the line; at most 3-4 per Short |
| D-7 | Recap at the end | None, except a recap of 10 s or less before the single ask in conversion long-form |
| D-8 | End screen | One hand-picked video or playlist |
| D-9 | Short length | 30-60 s; 45-60 s on IG; up to 90 s for strong stories |
| D-10 | Show intro length | 15 s or less, after the episode-specific value |
| D-11 | Shorts stayed-to-watch | Alarm under 65%, floor 70%, goal 80% |
| D-12 | Long-form 0:30 hold | Alarm under 50%, 60% OK, 70% target |
| D-13 | Long-form cut A/B | Treat as not available until we see it in our Studio |
| D-14 | Upgrading a winning trial | Only if no newer feed reel has been posted since |
| D-15 | Trial Reels volume | 5 a week, owner approves each |
| D-16 | Context hook vs straight into the action | Clips open on the strongest line; episodes with unknown guests keep a 10-30 s framing open |
| D-17 | Positive vs negative framing | Pain framing for cold B2B pain points; positive for "try this today" tips |

---

## 6. Owner decisions still open

Until the owner decides, the strategist uses the safe default in the right-hand column and flags the item in the weekly plan whenever a slot touches it.

| # | Decision | Safe default until decided | Source |
|---|---|---|---|
| O-1 | **Stitched teasers (frankenbites):** building a line from different answers for trailers or teasers | **Banned by default.** Allowed only with the guest's written approval, and never to change meaning | C1 C1-R17; RR-66 |
| O-2 | **Alarm-style "warning" text on iGaming topics** (e.g. claim labels about named companies or regulators) | Claim labels only about situations or practices, never naming a company or regulator in an alarmist way. **Needs a lawyer's view** before naming anyone | C1 §5 Q1; HOOK_BANK compliance rule |
| O-3 | **Paid boosts of guests' own posts** with our clips | **No spending.** Organic collabs and tags only | R2P B18 (legal and compliance open) |
| O-4 | **India law** (Online Gaming Act 2025, in force 1 May 2026) | **Compliance only:** regulation and business talk, no operator shown as somewhere to play. No India-targeted growth tactics; the audience is international (EU/UK, LatAm, North America) | V #26 and "Still open" 1; HOOK_BANK compliance rule |
| O-5 | **Audience focus** | International B2B (EU/UK, LatAm, North America); posting times and examples follow those markets, not India | Owner brief; HOOK_BANK |

When the owner decides an item, the strategist writes the decision and its date here (via a change proposal to the owner) and updates the linked rule.
