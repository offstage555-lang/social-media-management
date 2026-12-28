# EXAMPLES_INDEX: how to use the good/bad example library

> **D-27:** researched for the example account (OFFSTAGE: a B2B iGaming interview podcast, examples/accounts/offstage). For any account, "the brand" is the profile's `brand_name`, niche rules come from its niche pack and the audience from its profile.

The library is `GOOD_BAD_EXAMPLES.csv` (481 rows, round 3 research, Dec 2026). Each row is one real or pattern-level case of a post, clip or video that worked or failed, with the reason and the fix. This index tells agents how to read it and lists the 60 rows most useful for the brand (B2B iGaming interview podcast; audience EU/UK, LatAm, North America).

Who reads this: clip picker, script/hook writer, editor QA, auditor (draft review), strategist (flop review), and any new platform team during onboarding (see `../README.md`).

Related: rules live in `../clips/CLIP_RULES.md` (CL-xx), `../hooks/HOOK_BANK.md` (HK-xx), `../retention/RETENTION_RULES.md` and `../retention/DIAGNOSIS_CHECKLIST.md`. Examples show a rule in action; they never replace one.

---

## 1. The columns

| Column | What it holds | How to use it |
|---|---|---|
| `#` | Row number, 1-481. Stable: never renumber; new rows are appended from 482. | Cite examples as "library row N". |
| `agent` | Which research agent found it. 1-10 = round 3 topic agents (1 teardowns, 2 fail reviews, 3 retention graphs, 4 hooks, 5 middle, 6 endings, 7 podcast clips, 8 long-form, 9 B2B, 10 re-edits); C1, C2, C9 = second-pass agents. | Go to the matching research file in `../research/cross_platform/round3_good_bad/` for context. |
| `platform` | Where the example ran. Free text, 85 spellings. | Map to a canonical code with section 2 before filtering. |
| `example` | Short name of the case (creator, video, or a described pattern). | Pattern rows (no single video) are teaching cases, not evidence. |
| `url` | Link to the example itself, when known. Mostly `n/a` (351 rows) or empty (48). | Don't fetch it by default; use `source`. |
| `verdict` | GOOD, BAD, or a pair/sequence (see section 3). | Filter on the normalised verdict. |
| `what_happens` | What the viewer sees, often with timestamps. | Use to match a draft against the case. |
| `why` | Why it worked or failed. | The one-line reason to quote in a review. |
| `fix` | What to change. | Copy the idea, not the words, into a re-edit note. |
| `strategy_rule` | The rule the case teaches, in short. | Check it against our rule files; the rule file wins if they differ. |
| `source` | Where our researcher saw it (usually a video URL with timestamps). `same` (19 rows) means the same source as the row above. | Needed when a rule is challenged. |

How agents use it:
1. **Draft review:** find 2-3 rows with the same platform and lesson as the draft's weak spot; name them in the review ("looks like row 377").
2. **Flop review:** match the retention shape or symptom to rows in the "re-edit/test" and "hook" groups, then apply their `fix`.
3. **Teaching a new team:** read the 60 rows below first, then filter the CSV by that team's canonical platform code.
4. **Weight of evidence:** most rows come from creator videos about consumer content. Treat a row as an illustration. A numbers claim inside a row is the creator's own report unless the research file says otherwise.
5. **Never copy** another creator's words, footage or format wholesale. Take the lesson only.

Quick filter (Python, read-only):
```
import csv; rows = list(csv.DictReader(open("GOOD_BAD_EXAMPLES.csv")))
[r["#"] for r in rows if "linkedin" in r["platform"].lower()]
```

## 2. Platform values found, and their canonical names

All 85 spellings in the `platform` column, grouped. Counts add up to 481. Use the code in the first column when tagging new rows.

| Canonical code | Meaning | Rows | Raw values found (count) |
|---|---|---|---|
| IG | Instagram Reels | 62 | "Instagram Reels" (51), "IG Reels" (10), "Reels (sound design)" (1) |
| IG-ANY | Instagram, format not stated | 13 | "Instagram" (13) |
| IG-CAR | Instagram carousel | 1 | "Instagram carousel" (1) |
| IG+FB | Instagram and Facebook Reels | 1 | "Instagram Reels / Facebook" (1) |
| YS | YouTube Shorts | 64 | "YouTube Shorts" (56), "Shorts" (5), "Shorts / animated loop" (2), "Animated Shorts" (1) |
| YL | YouTube long-form | 116 | "YouTube long-form" (106), "YouTube long-form intro" (3), "YouTube long-form (series)" (2), "YouTube long-form (B2B/education)" (1), "YouTube long-form (educational)" (1), "YouTube long-form (talking head)" (1), "YouTube (talking head)" (1), "YouTube series" (1) |
| YT | YouTube, format not stated or both | 74 | "YouTube" (73), "YouTube long-form + Shorts" (1) |
| FB | Facebook | 1 | "Facebook" (1) |
| LI | LinkedIn | 11 | "LinkedIn" (10), "LinkedIn text posts" (1) |
| LI+YT | LinkedIn and YouTube | 7 | "YouTube/LinkedIn" (4), "LinkedIn/YouTube" (3) |
| SF+LI | Short-form plus LinkedIn | 5 | "Instagram/LinkedIn" (2), "IG/Shorts/LinkedIn" (1), "IG/TikTok/LinkedIn" (1), "LinkedIn/IG" (1) |
| TT | TikTok | 7 | "TikTok" (7) |
| SF | Short-form on several platforms | 65 | "Shorts/IG" (7), "TikTok/Reels UGC" (7), "IG/YouTube" (6), "TikTok/IG/Shorts" (6), "All short-form" (5), "Short-form" (4), "Shorts/Reels" (4), "TikTok/Shorts" (3), "IG Reels/Shorts" (2), "Instagram/TikTok" (2), "TikTok / all short-form" (2), "YouTube Shorts/IG Reels" (2), "YouTube Shorts/Reels" (2), "YouTube/IG short-form" (2), "All short form" (1), "IG Reels/TikTok" (1), "IG/TikTok" (1), "Instagram/TikTok short" (1), "Instagram/YouTube" (1), "Shorts/IG/TikTok" (1), "Shorts/Reels (script)" (1), "Shorts/TikTok" (1), "YouTube Shorts/IG" (1), "YouTube Shorts/TikTok" (1), "YouTube/IG" (1) |
| CLIP | Podcast or interview clip, any short platform | 8 | "Podcast clip" (2), "Podcast clips (all)" (2), "Clips" (1), "Podcast clips" (1), "Podcast clips (Shorts/Reels)" (1), "YouTube Shorts / Reels (podcast teaser)" (1) |
| POD | Podcast episode (audio or video) | 15 | "Podcast (audio + YouTube)" (3), "Podcast" (2), "Podcast (guest episode)" (2), "YouTube (long-form podcast)" (2), "YouTube long-form podcast" (2), "Podcast long-form" (1), "Podcast/YouTube" (1), "YouTube long-form (podcast)" (1), "YouTube/podcast" (1) |
| B2B-VID | B2B brand video (LinkedIn/YouTube) | 5 | "B2B video" (3), "B2B behind-the-scenes" (1), "B2B video (LinkedIn/YT)" (1) |
| ADS-META | Facebook/Instagram ads | 5 | "Meta/IG ads" (3), "Facebook ads" (1), "Facebook/Instagram ads" (1) |
| ADS-LI | LinkedIn ads | 3 | "LinkedIn ads" (2), "LinkedIn ads (B2B)" (1) |
| ANY | Platform-neutral | 18 | "Any" (14), "Any (B2B)" (1), "Any (B2B niche)" (1), "all" (1), "X/all" (1) |

Gaps to note: only 1 Facebook row and 11 LinkedIn rows. Facebook and LinkedIn teams lean on SF, CLIP, B2B-VID and LI+YT rows until they add their own (append from row 482).

## 3. Verdict values, normalised

| Normalised | Raw values (examples) | Rows |
|---|---|---|
| GOOD | GOOD, GOOD (winner), GOOD (fix), GOOD (method), GOOD (for B2B), GOOD (5k), GOOD (conditional), GOOD (risky) | 180 |
| BAD | BAD, BAD pattern, BAD (for brands / for growth / for shares / for pipeline / relative / misread), BAD (before) | 240 |
| PAIR | BAD vs GOOD, GOOD vs BAD, A/B: B wins, BAD (suit) / GOOD (casual) and other "X / Y" splits | 33 |
| FIX | BAD->GOOD, BAD to GOOD, BAD then FIXED, BAD then GOOD, BEFORE/AFTER, BAD (before) / GOOD (after), GOOD (script) + BAD (packaging/edit) -> fixed | 16 |
| MIXED | MIXED, GOOD then BAD, GOOD hook / BAD end, BAD then flat | 10 |
| METHOD | METHOD, Diagnosis | 2 |

Counts from a script run on 24 Dec 2026 (rules: a value with "->", "then fixed", "to GOOD" or "after" is FIX; one with "vs", "A/B" or "/" is PAIR; "then BAD" or "hook / BAD end" is MIXED). "BAD (before)" counts as BAD. Re-count before quoting numbers.

---

## 4. The 60 most useful examples for the brand

Columns: row number · verdict · one-line why (our words) · rule it teaches (our rule ID where one exists).

### 4.1 Hook (spoken line and text hook)
| Row | Verdict | Why | Rule it teaches |
|---|---|---|---|
| 30 | BAD | A hype opener with no topic: the viewer can't tell if it's for them. | Topic in sentence 1 (HK bank compliance; CL-23) |
| 236 | BAD | A vague amount gives no picture and no credibility. | Exact numbers beat round or vague ones (HK-04) |
| 242 | BAD | The first 3 s promise something the body doesn't deliver; trust drops at once. | Hook promise = body content |
| 249 | BAD | The answer comes one line after the question, so the viewer is free to leave. | Never answer the hook in the next line (CL-26, CL-28) |
| 255 | BAD | Niche jargon up front makes cold viewers feel shut out. | Wrap the unknown term in a known one; spell out acronyms |
| 259 | FIX | A topic label became a surprising, specific claim. | Hook must pass a tension test (HK bank) |
| 425 | GOOD | Top podcast Shorts used a claim a friend would say to stop you. | Text hook = a claim in the guest's voice (CL-37) |
| 426 | BAD | A descriptive label ("reveals", "the sad reality of") flopped even with a famous guest. | Banned describing words in hook text (CL-37) |

### 4.2 First frame
| Row | Verdict | Why | Rule it teaches |
|---|---|---|---|
| 62 | BAD | A wide studio shot doesn't stop the scroll. | Face in frame 1 (CL-34) |
| 91 | GOOD | Guest-in-chair opening beat a b-roll opening in a trailer A/B. | Frame 0 = a face (CL-34) |
| 377 | BAD | A text-only announcer intro; people want to see who is talking. | No b-roll or text card as frame 1 (CL-34) |
| 427 | BAD | Letterboxed horizontal Short and an over-designed collage looked repurposed. | Full-frame vertical, one simple style (CL-35, CL-46) |
| 269 | BAD | B2B videos opening on a logo or office exterior read as marketing. | Logo is not a hook (CL-36) |
| 243 | BAD | Dark, cluttered or ad-looking first frames are judged in under 1 s. | First-frame audit before publishing |
| 431 | BAD | A relatable question copied from big creators doesn't work on cold viewers. | Topic readable from frame 1 (CL-38) |

### 4.3 The middle
| Row | Verdict | Why | Rule it teaches |
|---|---|---|---|
| 99 | BAD | A static Zoom split grid gives the eye nothing new and shrinks faces. | Visual change every 3-10 s, never a static grid (CL-35, CL-39) |
| 100 | PAIR | In a controlled test, b-roll that matched the words helped; none or too much hurt. | B-roll only where it shows what is said (CL-41) |
| 172 | BAD | Cutting every second turned the edit to mush; points didn't land. | Fast is not the same as interesting |
| 182 | GOOD | Tightening a 117 s clip to 60 s made every line earn its place. | Tighten before decorating (CL-33) |
| 184 | BAD | A visible jump cut in an interview breaks attention. | Use a cutaway or reaction shot over a jump |
| 366 | BAD | Word-by-word captions with gaps lose sound-off viewers. | Captions continuous, inside the safe zone (CL-44, CL-45) |
| 474 | BAD | Unrelated b-roll behind the speaker splits attention. | Every visual matches the line (CL-42) |

### 4.4 Ending and loop
| Row | Verdict | Why | Rule it teaches |
|---|---|---|---|
| 188 | BAD | A second of dead air after the payoff hurt a short badly. | End right after the payoff (CL-27) |
| 193 | BAD | "Like and subscribe" style sign-offs tell viewers it's over. | No sign-off in short clips |
| 282 | GOOD | A short end screen with one chosen video lifted click-through a lot (creator report). | One ending, one next step (CL-68) |
| 288 | BAD | Stacking five asks at the end gets none done. | One CTA (CL-68) |
| 292 | GOOD | A last line left unfinished that completes into the first line makes people replay. | Natural loop, never a fake one (CL-29) |
| 291 | GOOD (risky) | A cut-off statement drives replays but can feel like bait. | Loops must not withhold the point in feed clips (CL-28) |
| 296 | GOOD | A feature post rewritten as "send this to the person who..." gave a reason to share. | Design the send |

### 4.5 Podcast and interview clips
| Row | Verdict | Why | Rule it teaches |
|---|---|---|---|
| 82 | BAD | The best line sat in the middle; the clip opened on point 1 of 3. | In-point = strongest line (CL-21) |
| 90 | GOOD | The in-house cut started where the speaker became animated; it beat AI and pro editors. | Cut in at the energy rise (CL-24) |
| 93 | BAD | A clip that dropped context changed a politician's meaning; the correction travelled far less. | Meaning and qualifier check (CL-32) |
| 96 | BAD | The biggest reaction at 0:00 left nothing to pull viewers forward. | Story clips land the payoff around 10-25 s (CL-26) |
| 262 | FIX | The hook line, said minutes earlier, was moved to the front. | The hook may live outside the clip (CL-22) |
| 371 | BAD | A one-click AI clip found a moment but gave it no hook, point or payoff. | AI finds, humans package (CL-60 to CL-62) |
| 374 | BAD | One long "best part" clip or 3-4 stitched bits took viewers in and out. | One clip, one arc; never stitch (CL-30, CL-31) |
| 380 | GOOD | Planned, topical, polarising questions produced some of the show's biggest clips. | Plan clips in the interview (CL-01, CL-02) |
| 369 | FIX | A weak clip was re-hooked with a host-recorded first line and went from about 200K to 1.5M views. | Re-hook before giving up (CL-71) |

### 4.6 Long-form and episode intros
| Row | Verdict | Why | Rule it teaches |
|---|---|---|---|
| 28 | BAD | An episode opening on chit-chat lost viewers steeply in the first 30 s. | No small talk or asks in the first 30 s |
| 128 | BAD | Host-read bio and "thanks for coming on" give the listener no stake. | Guest intro = one achievement, short |
| 211 | BAD | A webcam two-box first frame makes people assume the whole video looks like that. | First frame never looks like a raw call |
| 213 | BAD | Reading the guest's whole CV and pitching the host's offer before the guest speaks. | Open with the guest's best line |
| 215 | GOOD | A 50 s soundbite montage before any welcome showed payoff and credibility. | Teaser soundbites, then credential, then content (HK-08 to HK-10) |
| 216 | BAD | A 25 s branded show intro with music before any content. | Evergreen bumper never first, 10-15 s max |
| 424 | GOOD | A cold open built as a chain of unanswered questions, each cut before its answer. | Cold open = open loops; first line = thumbnail idea |
| 72 | BAD | The opening didn't match the title's promise. | Over 70% held at 30 s is strong; under 50% means re-cut the intro |

### 4.7 B2B and expert audience
| Row | Verdict | Why | Rule it teaches |
|---|---|---|---|
| 47 | PAIR | A clip of a real customer question beat a recap of what the company wanted to say. | Open B2B clips on a real question or pain (HK-07) |
| 53 | GOOD | A 5k-impression post brought more qualified leads than a 100k one. | Judge by ICP engagement, not reach (CL-20) |
| 52 | GOOD | A post sharing the company's own benchmark data was saved and shared widely. | One proprietary number per period |
| 270 | PAIR | A concrete delivery number beat "a leading provider of X". | Bold claims only with numbers (HK-04) |
| 272 | GOOD | "Only a few of many made it work" style data hook; pros trust numbers. | Data/proof hook (HK-04, HK-20) |
| 277 | FIX | LinkedIn ads opening on a logo and self-intro got no leads; removing just that fixed it. | No logo or self-intro in 0-3 s, B2B too (CL-36) |
| 402 | BAD | Generic buzzwords ("AI-powered") read as lip service. | Ban category buzzwords from hooks |
| 405 | BAD | "You know where to find me" is not an instruction; buyers don't act. | One specific ask per episode (CL-68) |

### 4.8 Re-edit and testing
| Row | Verdict | Why | Rule it teaches |
|---|---|---|---|
| 68 | FIX | Trimming the drop points of a dead upload in Studio lifted watch time (anecdote). | Read the curve, cut the drop points |
| 80 | METHOD | Trial-reel hook test that changes only the hook. | Change one variable per test (CL-72) |
| 150 | PAIR | The same content in three packagings got about 50x different trial reach. | Re-package winners; change the first seconds |
| 305 | BAD | After a flop the creator changed hook style and niche at once, so nothing was learned. | One variable per test |
| 465 | BAD | A/B tests running at launch on a small channel showed most early viewers the weaker title. | Don't A/B test new videos with little traffic |
| 479 | GOOD | Re-cutting a winner with new first seconds and b-roll added millions of views; exact duplicates are not used. | Re-cut, never re-post duplicates (CL-72) |

Count: 8 + 7 + 7 + 7 + 9 + 8 + 8 + 6 = 60.

---

## 5. How to add or change examples
- Append new rows from 482 with all 11 columns filled; use a canonical platform code from section 2 and a normalised verdict from section 3 (raw detail can go in brackets, e.g. "GOOD (trailer)").
- Paraphrase `what_happens`, `why` and `fix`; never more than 15 words copied from a source.
- Never delete or renumber a row. If a row is wrong, add "RETRACTED (date, reason)" to its `verdict`.
- When a new row teaches a new rule, add the rule to the right rule file with a new ID and cite the row.
- Update the 60-row list here only when a better account-relevant case appears; say which row it replaced in the change log.

## Change log
- 24 Dec 2026: created. 60 curated rows; platform and verdict normalisation tables.
