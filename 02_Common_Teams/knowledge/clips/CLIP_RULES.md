# CLIP_RULES: picking, cutting and packaging interview clips

> **D-27:** researched for the example account (OFFSTAGE: a B2B iGaming interview podcast, examples/accounts/offstage). For any account, "the brand" is the profile's `brand_name`, niche rules come from its niche pack and the audience from its profile.

Shared by every platform team (Instagram now; YouTube, Facebook, LinkedIn later) and by the clip picker, clip editor, caption QA and compliance agents. Built 24 Dec 2026 from our own paraphrased research. Nothing here is copied from a source.

the brand is a B2B iGaming interview podcast. Audience: industry people in EU/UK, LatAm and North America (not India). A clip is good when a payments, licensing or operator person would send it to a colleague.

Related files (read, don't duplicate):
- Hook lines and hook types: `../hooks/HOOK_BANK.md` (HK-xx IDs).
- Retention rules and graph reading: `../retention/RETENTION_RULES.md` (RR-xx).
- Draft and flop review steps: `../retention/DIAGNOSIS_CHECKLIST.md`.
- Real-world good/bad cases: `../library/EXAMPLES_INDEX.md` and `../library/GOOD_BAD_EXAMPLES.csv`.
- Per-platform specs: `../platforms/*.md`.

## Codes

Platform tags: **IG** Instagram Reels · **YS** YouTube Shorts · **YL** YouTube long-form or medium clips · **FB** Facebook Reels/video · **LI** LinkedIn video · **ALL** every platform.

Evidence levels (strongest first):
- **Official**: the platform's own help page, blog, engineering paper or staff on record.
- **Data study**: third-party analysis of many posts (method not always public).
- **Creator-tested**: a creator or agency reports a test on their own content, often without numbers.
- **Vendor**: a tool seller's own claim or test (bias likely).
- **Opinion**: experienced practitioners agree, no test shown. Our own house rules are marked **House rule**.

Source keys (all under `../research/`):
| Key | File |
|---|---|
| C7 | `cross_platform/round3_good_bad/C7_podcast_clips.md` |
| R3D | `cross_platform/round3_good_bad/R3_D_clips_longform.md` (rules 7.3, checklist 7.4) |
| C1 | `cross_platform/round3_good_bad/C1_teardowns.md` |
| C5 | `cross_platform/round3_good_bad/C5_middle.md` |
| RP | `cross_platform/R2_repurpose_production.md` |
| V | `cross_platform/V_verification.md` |
| YSE | `youtube/R2_yt_shorts_editing.md` |
| A4 | `youtube/A4_podcast_b2b.md` |
| IG1 / IG2 / RIG | `instagram/IG1_craft.md` / `instagram/IG2_growth_distribution.md` / `instagram/R2_ig_b2b_india.md` |
| F1 / F3 / FBR | `facebook/F1_algorithm_policy.md` / `facebook/F3_craft_captions_seo.md` / `facebook/R2_fb_deeper.md` |
| L1 / L2 / RLI | `linkedin/L1_algorithm_policy_api.md` / `linkedin/L2_growth_distribution.md` / `linkedin/R2_li_deeper.md` |

---

## 1. Before recording: questions that produce clips

| ID | Rule | Tags | Evidence | Source |
|---|---|---|---|---|
| CL-01 | Every run sheet marks 3-5 "clip targets" and the question meant to produce each one. Clips are planned in the interview, not hunted for afterwards. | ALL | Creator-tested | RP §2 B10; C7 rule 13; R3D 7.2 (Modern Wisdom) |
| CL-02 | Prepare at least one of each clip question type: an assumption breaker, a definition reframe ("what would have to be true for X to fail?"), a contrast question, and one topical (this-week) question. | ALL | Creator-tested | C7 rule 13; RP B14 |
| CL-03 | Ask about specific moments ("what went through your mind when the regulator said no?"), ask how/why, never yes/no. Aim for 5 or more "specific moment" questions per episode. | ALL | Opinion | RP B12 |
| CL-04 | Question 1 is never "how did you get here". Backstory comes later, if at all. | ALL | Opinion | RP B13 |
| CL-05 | No "what does X mean to you" questions. Every abstract question asks for a named example. | ALL | Opinion | RP B14 |
| CL-06 | In the last 5 minutes the host asks for a short redo of any clip target that came out long (for example a 3-minute answer asked again in about 45 seconds). | ALL | Opinion | RP B10 |
| CL-07 | Before a well-known guest, list the 3 talking points they repeat on every show and write the the brand angle that differs. Touring-guest answers make weak clips. | ALL | Creator-tested | RP A7 |
| CL-08 | Host reactions and real disagreement make clips. The host is allowed an opinion and an audible reaction; staged conflict is banned. | ALL | Opinion | R3D 7.3 rule 13; C7 examples (Jay Shetty, Flagrant); HOOK_BANK HK-27 |
| CL-09 | Shoot so both 16:9 and 9:16 work: 9:16 frame guides on (or open gate), faces clear of the right and bottom UI zones, 1-2 people per vertical shot. | ALL | Opinion | RP C27; YSE N22 |
| CL-10 | Keep a glossary of iGaming names and terms (operators, regulators, PSPs, people) updated before each recording. It feeds caption QA (CL-47). | ALL | House rule | RP D36 |

## 2. Picking the moment

| ID | Rule | Tags | Evidence | Source |
|---|---|---|---|---|
| CL-11 | Tag every candidate with one moment type: **C** contrarian take, **N** specific number or result, **S** relatable struggle, **L** light-bulb reframe or analogy, **V** vulnerable admission. Aim for at least 3 types per episode. | ALL | Creator-tested | YSE N6 |
| CL-12 | Prefer tension between people: a disagreement, a correction, a number that makes the host react, a confession. Pure explanation goes to LinkedIn only if it is useful (CL-35). | ALL | Opinion | R3D 7.3 rule 13; C7 rule 8 |
| CL-13 | The moment must be funny, polarising (forces A or B), a surprising story or contrarian. Broad generic advice does not travel. | ALL | Creator-tested | C7 rule 8 |
| CL-14 | Every candidate needs all three stages: hook, conflict/context, payoff. Reject a moment missing one. | ALL | Creator-tested | YSE N6 |
| CL-15 | Stranger test: the clip makes sense to someone who has never heard of the brand or the guest. If it needs more than about 60-90 s of earlier context, don't clip it. | ALL | Opinion | C7 rule 7; R3D 7.3 rule 7; A4 §4 |
| CL-16 | Prefer moments where the guest shows a physical thing (document, screen, chart, device). | ALL | Data study (one channel) | C1-R4 |
| CL-17 | Clip moments that are not already in the episode title or thumbnail, so each clip is a new way in. | YS, IG | Opinion | R3D 7.3 rule 20 |
| CL-18 | Only about 1 in 8 minutes of a recording is clip-worthy. Propose 8-10 candidates with timestamps and a hook line; a human picks 3-5 to ship. Up to 10-20 strong clips from a great episode, never 50 weak ones. | ALL | Creator-tested | L2 F9; C7 rule 14 |
| CL-19 | Label each clip's job before cutting: **reach** (self-contained highlight) or **convert** (teaser that points to the episode). Most short-form viewers never click through to a 60-90 min episode. | ALL | Opinion + small survey | R3D 7.3 rule 17; YSE N2 |
| CL-20 | Educational B2B clips may get fewer views but more leads. Judge a clip by who watched (role, market) and by its job, not by views alone. | ALL | Creator-tested | C7 rule 8; RIG N16 |

## 3. In-point and out-point

| ID | Rule | Tags | Evidence | Source |
|---|---|---|---|---|
| CL-21 | The in-point is the strongest line, not where the speaker began. Read the first sentence aloud with no context: if it needs a name, a callback or the question, move the in-point. | ALL | Opinion (4 sources agree) | R3D 7.3 rule 2; C7 rule 2 |
| CL-22 | The hook line may come from later in the same segment (or minutes earlier). Moving it to the front is allowed only if the meaning stays the same (see CL-31, CL-32). | ALL | Creator-tested | C7 rule 2; library row 262 |
| CL-23 | The first line is specific: a number, a named market or regulator, or a contrarian claim. Banned openers: filler like "so basically", "great question", "in this clip we discuss". | ALL | Vendor data (weak) + Opinion | R3D 7.3 rule 3 |
| CL-24 | Cut in where the speaker's energy rises (the moment they become animated). | ALL | Creator-tested | R3D 7.2 (Podcast Growth Lab test); C7 checklist |
| CL-25 | The host's question, or its context, is on screen within 3 s: spoken, as a title card, or as a caption. | ALL | Creator-tested | C7 rule 4; library row 373 |
| CL-26 | Payoff timing: a punchline clip under 15 s can open on the line itself; a story or argument clip keeps a short setup and lands the payoff around 10-25 s. | ALL | Opinion (vendor) | R3D 7.3 rule 4; library row 96 |
| CL-27 | Out-point: IG Reels and YouTube Shorts end about 0.3 s after the last word (RR-70); LI/FB clips may run about 2 s after the payoff, never 6. A laugh is a valid ending. Never end mid-thought. | ALL | Opinion | R3D 7.3 rule 5; C7 rule 6 |
| CL-28 | In-feed clips resolve their point. Only episode trailers withhold the answer, and even then give one free answer first. | ALL | Creator-tested | C7 rule 6 and §5; R3D 7.3 rule 16 |
| CL-29 | Loop endings are welcome when natural (the last half-line flows into the first line). Never fake a loop with a cut that changes the guest's meaning. | YS, IG | Opinion + one data point | YSE N15 |

## 4. One point per clip, and never stitch answers

| ID | Rule | Tags | Evidence | Source |
|---|---|---|---|---|
| CL-30 | One clip makes one point. Count topic changes: more than one in a short clip means a drop at the switch. | ALL | Creator-tested | C7 rule 3; library rows 98, 374 |
| CL-31 | Never stitch separate answers or moments into one clip, and never build a sentence out of words from different answers. In B2B this is a misquote risk. Trimming inside one continuous answer is fine if the meaning is unchanged. | ALL | House rule (based on creator cases) | C1-R17; C7 rule 3; HOOK_BANK compliance rule |
| CL-32 | Never cut a qualifier off a claim ("in some markets", "for licensed operators", "under the current rule"). Legal, licensing and AML lines get a meaning check every time. | ALL | Opinion (one strong case) | R3D 7.3 rule 15; library row 93 |
| CL-33 | Keep the pause before a reveal. Cut dead air and off-topic tangents. Keep human moments (a laugh, a small fumble); don't scrub every "um". | ALL | Creator-tested | C7 rule 5; R3D 7.3 rule 14; library row 372 |

Note on a conflict: one LinkedIn source (L2 F9) says good clips are sometimes joined from parts of several sentences by a human editor. Our rule CL-31 still stands: for the brand, joins happen only within one continuous answer, and any join that a viewer could read differently goes to the guest for approval (CL-49).

## 5. First frame

| ID | Rule | Tags | Evidence | Source |
|---|---|---|---|---|
| CL-34 | Frame 1 is the guest's face, in the chair, already mid-sentence on the claim. Never b-roll, a logo, a studio wide shot, an announcer card or the host's intro. | ALL | Creator-tested (DOAC A/B, no numbers) + Data study (one channel) | C7 rule 1; R3D 7.3 rule 1; C1-R2; library rows 62, 91, 377 |
| CL-35 | Full-frame vertical close-up. No letterbox, no black bars, no static Zoom split grid. | YS, IG, FB | Data study (one channel) | C1-R2; R3D 7.3 rule 8; library rows 99, 427 |
| CL-36 | No the brand logo, name or sting in the first 3 s. Branding goes in a lower third or a short end card. | ALL | Creator-tested with numbers | IG2 N3 |
| CL-37 | One text hook in frame 1: under 7 words, upper third, readable with sound off, a claim in the guest's voice (never "reveals", "opens up", "talks about"). Hook wording: see `../hooks/HOOK_BANK.md`. | ALL | Data study (one channel) | C1-R1; R3D 7.4 item 1; YSE N14 |
| CL-38 | B2B framing must be visible and audible in the first seconds (payments, licensing, compliance, operators). No casino props, slot screens, chips or betting apps anywhere in frame, so platforms don't match the clip to consumer gamblers. | IG, FB, YS, LI | Official (Meta reads topic from speech, text and objects) + Opinion | IG1 N10; IG2 N2; F1 F1 |

## 6. The middle: visuals, b-roll and sound

| ID | Rule | Tags | Evidence | Source |
|---|---|---|---|---|
| CL-39 | Something changes on screen every 3-10 s: a cut to the listener's reaction, an angle change, or an emphasis zoom. QA flags any gap over 4 s in Shorts/Reels and 8 s in longer clips with no new visual or sound information. | ALL | Research (small sample) + Opinion | R3D 7.3 rule 8; YSE N11 |
| CL-40 | Keep the speaking face centred and in frame the whole time; check every 9:16 crop by eye, speaking face in frame at least 90% of the clip. AI auto-reframe often loses the speaker. | YS, IG, FB | Vendor data + Creator-tested | R3D 7.3 rule 9; RP C27 |
| CL-41 | B-roll share: short clips use little or none (winning clips had almost none). Longer talking-head cuts can carry about 35-50% b-roll, but only b-roll that shows what is being said. | ALL | Vendor test (one 8-min video) + Creator-tested | R3D 7.3 rule 12; library row 100 |
| CL-42 | Proof b-roll only: when a guest cites a rule, licence, tax rate or news item, show the primary source with the line highlighted for 3-6 s. Never stock or AI-generated b-roll, never operator sites, bonus pages or gameplay. | ALL | Creator-tested + House rule | YSE N8, N10 |
| CL-43 | Music low under speech (roughly -20 to -30 dB), never competing with the voice. At most 3-4 sound effects in a short clip, plus one beat of silence before the key claim. In-app licensed audio only on IG/FB. | ALL | Creator-tested + Opinion | C7 rule 11; YSE N12 |

## 7. Captions and on-screen text

| ID | Rule | Tags | Evidence | Source |
|---|---|---|---|---|
| CL-44 | Captions are burned in and proofread: 1-3 words at a time, one line, bold brand sans-serif, one highlight colour on the key word (number, market, money). | YS, IG, FB, LI | Opinion (consistent) | R3D 7.3 rule 10; YSE N13; IG1 N16 |
| CL-45 | Caption position: middle third, clear of the platform UI. On 1080x1920 keep key text and faces roughly inside x 65-1015, y 270-1248 (Meta's ad safe zone, applied to organic). | IG, FB, YS | Official for ads, applied by us | V #17; YSE N13 |
| CL-46 | Captions are styled for the brand, not a default AI preset; identical auto-clipper captions blend into the feed. Save one style preset and use it everywhere. | ALL | Opinion | C7 rule 10; C1-R3 |
| CL-47 | Every proper noun (operator, regulator, PSP, person, market) is checked against the glossary. Auto-captions get about 80% of words right and mishear iGaming names. | ALL | Opinion + Creator-tested | R3D 7.3 rule 10; RP D36 |
| CL-48 | LinkedIn gets restrained captions (no bouncing karaoke). Busy text styles only where the platform's culture expects them. On-screen text stays up at least as long as it takes to read aloud. | LI, ALL | Opinion; "no flashing text" is a creator report, not an Instagram rule | R3D 7.3 rule 11; V #16 |

## 8. Guest approval and compliance

| ID | Rule | Tags | Evidence | Source |
|---|---|---|---|---|
| CL-49 | The guest approves clips before they go out: which clips, the quote cards, and tagging them or their company. Log the approval (Y/N) on the episode checklist. | ALL | House rule (LinkedIn policy checklist) | L1 §5 item 12; RLI N1 |
| CL-50 | Send a thank-you, release date and release form within 1 day of recording. Whether the brand needs a standard release (distribution, sponsor use, employer logo) is still an open legal question. | ALL | Opinion | RP B18 and §5 Q2 |
| CL-51 | Collab or co-author posts with the guest: the guest has approved the exact text before the invite is sent, because on LinkedIn the collaborator cannot edit it. | LI, IG, FB | Creator-tested | RLI N1; IG2 N13; FBR N15 |
| CL-52 | Clips use only the brand's own recordings. Never clip another podcast, a conference panel or news footage, even with credit. Platforms cut reach for re-uploaded or lightly edited third-party clips. | ALL | Official (YouTube, Meta) | YSE N1; F1 F3 |
| CL-53 | B2B wording only. Never "bet", "jackpot", "odds", bonuses, a call to play, or an operator shown as somewhere to play. Claim clips about named companies or regulators get a legal look first. Full rule list: `../hooks/HOOK_BANK.md` compliance section. | ALL | House rule + Official policies | HOOK_BANK; A4 §5; L1 §5 |
| CL-54 | Label any realistic AI visual or voice (dubbed guest voice, voice clone). AI captions and noise cleanup need no label. | IG, FB, ALL | Official (via press) | V #28; F1 F14 |

## 9. Length per platform

Length follows the point. Never pad a clip to hit a target or a payout threshold.

| ID | Platform | Default | Allowed range | Evidence | Source |
|---|---|---|---|---|---|
| CL-55 | IG Reels | 30-60 s (target 45-60 s) | 60-90 s only for a strong story; 90-180 s only as a test once retention passes; never over 180 s (RR-87, Instagram PLAYBOOK §5) | Data study (Socialinsider, 9.7M Reels: 45-60 s best) + Creator-tested | IG2 N6; R3D 7.3 rule 6 |
| CL-56 | YouTube Shorts | 35-60 s | 90-120 s only for a full story with a payoff; hard limit 180 s | Official (limit) + Creator-tested | YSE N16; `youtube/A1_algorithm.md` F12 |
| CL-57 | YouTube medium clips | 6-15 min | 3-10 min clips with a 15-30 s teaser up front and no tangents; published from day 4 after the episode, chosen from comments and "most replayed" | Creator-tested | A4 §4; C7 rule 12; RP A1 |
| CL-58 | Facebook Reels | 30-60 s hook clips | also test 90 s-3 min explainer cuts and full episodes; the Reels API only takes 3-90 s | Official (API) + Creator-tested | F1 F6 and §4; V #11 |
| CL-59 | LinkedIn video | 30-90 s, 4:5 | a 5-6 s setup is acceptable; cut for usefulness (pricing, deal mechanics, hiring, failure post-mortems); post's first text line is the hook | Opinion (vendor) | R3D 7.3 rule 19; L2 F9 |

Open: TikTok-style payouts push creators past 60 s, while clippers argue a clip should last only as long as its context. Test per platform (C7 §5).

## 10. AI clipping pitfalls

| ID | Rule | Tags | Evidence | Source |
|---|---|---|---|---|
| CL-60 | AI clippers are for finding candidates and a first 9:16 reframe only. Expect about 10-25% of auto clips to be usable. A human or reviewer agent runs CL-11 to CL-33 on every clip. | ALL | Creator-tested (sponsored sources) | YSE N8; A4 §4 |
| CL-61 | Known failures to check for: the clip starts mid-chat with no question; it drops the host's question; it removes the pause before a reveal; it rambles across topics; auto-reframe centres on the table instead of the speaker; filler-word removal leaves jumpy cuts; names are misheard. | ALL | Creator-tested | C7 (Opus example); RP D36; library rows 263, 371-373 |
| CL-62 | Never ship a raw AI clip without a hook pass (new first line, title card, brand captions). | ALL | Creator-tested | library row 263; C7 rule 10 |
| CL-63 | No editor watermark or end card from the tool (CapCut, Opus, Submagic etc.). Instagram shows clips with another app's visible watermark to fewer people. | IG, FB, ALL | Official (Instagram head, on record) | IG1 N15 |
| CL-64 | AI summaries, quote cards and teaser text must quote a transcript timestamp. AI tools invent claims. | ALL | Creator-tested | RP D36 |
| CL-65 | Before buying a clipping tool, run one the brand episode through 2-3 tools and score each clip on interest, crop quality, fix time and number to review. | ALL | Creator-tested | YSE N8 |
| CL-66 | Every automated edit ends with a contact sheet of frames and a frame-level QA step before the final render. | ALL | Creator-tested | RP D29 |

## 11. Packaging and release

| ID | Rule | Tags | Evidence | Source |
|---|---|---|---|---|
| CL-67 | A title card in the first 5 s states the conflict or context when the spoken line alone can't. | ALL | Creator-tested | C7 rule 9 |
| CL-68 | One CTA per clip, matched to the moment type (a contrarian clip promises the reasoning, a number clip promises the strategy behind it). No generic "watch the full episode". | ALL | Creator-tested | YSE N7; C7 rule 15 |
| CL-69 | Each Short links to the matching clip or episode with YouTube's related-video link; IG clips name the episode in the caption ("Full talk: EP05, on our profile") with no link in the caption or comments, and the bio link always points to the latest episode (RR-75, Instagram PLATFORM_FACTS F25); FB clips name the episode in the caption (comment links: RR-76). | YS, IG, FB | Official (feature) + Opinion | RP A9; YSE N2 |
| CL-70 | No two platforms get the same first line and caption for the same clip. | ALL | Opinion | RP A4 |
| CL-71 | A clip that underperformed gets one re-hook (new first line, possibly host-recorded, plus the original moment) before it is written off. | IG, YS | Creator-tested | library rows 368-369 |
| CL-72 | Test 2-3 variants of the top moment as Instagram Trial Reels before the main post. Each variant must differ in footage (opening shot or spoken hook), not just text. | IG | Official (Mosseri) + Creator-tested | IG2 N8; RP A2; V #12 |
| CL-73 | Repost or repackage an old clip when the guest becomes topical again. | ALL | Creator-tested | C7 rule 14 |

## 12. Quick checklist for a clip draft (in order)

1. Job label set (reach or convert) and moment type tagged (C/N/S/L/V)? (CL-11, CL-19)
2. Frame 0: guest's face, mid-sentence, no logo, text hook under 7 words? (CL-34 to CL-37)
3. First sentence works read cold, and it is specific? (CL-21, CL-23)
4. Question or context visible by 3 s? (CL-25)
5. One point only, no stitched answers, no cut qualifier? (CL-30 to CL-32)
6. Visual change every 3-10 s, face in frame, b-roll only as proof? (CL-39 to CL-42)
7. Captions burned in, names checked, inside the safe zone? (CL-44 to CL-47)
8. Ends on time (IG/YS about 0.3 s after the last word, LI/FB about 2 s after the payoff) on a loop line or one CTA, never both? (CL-27, CL-68, RR-72)
9. Length fits the platform and the point? (CL-55 to CL-59)
10. Guest approval logged, B2B wording, AI label if needed, our own footage only? (CL-49 to CL-54)

For the full review of a posted clip that flopped, use `../retention/DIAGNOSIS_CHECKLIST.md`.

## Change log
- 24 Dec 2026: created, CL-01 to CL-73. Never delete or renumber an ID; mark a retired rule "RETIRED (date, reason)".
