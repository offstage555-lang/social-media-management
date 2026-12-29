# knowledge/: shared knowledge for every platform team

This folder holds research on making and growing interview and podcast content. It was gathered for the first (example) account, OFFSTAGE, a B2B iGaming podcast for EU/UK, LatAm and North America (examples/accounts/offstage); platform rules built from it never assume that niche (D-27): each account's niche, audience and language come from its profile, niche rules from its niche pack. Each platform team (Instagram now; YouTube, Facebook, LinkedIn, X and others later) reads from here, and writes its own team rules in its own folder (for example `03_Instagram/rules/`).

Order of authority: the owner's decisions and a team's own `rules/` files come first. The rule files here come next. Research files are evidence, not rules. Nothing here allows a change to a team folder without the owner's yes.

This repository is public: never put tokens, account data, private messages or media in this folder.

---

## 1. What each file is, and who reads it

### Rules and digests (read these)
| File | What it is | IDs | Read by |
|---|---|---|---|
| `hooks/HOOK_BANK.md` | Hook patterns for clips, Reels, Shorts and episode cold opens, with compliance rules for hooks | HK-01... | Script/hook writer, clip editor, caption writer, strategist |
| `clips/CLIP_RULES.md` | Picking, cutting and packaging podcast/interview clips: questions that produce clips, moment types, in/out points, one point per clip, no stitching, first frame, captions, b-roll, length per platform, AI clipping pitfalls, guest approval | CL-01... | Producer/research agent (questions), clip picker, clip editor, caption QA, compliance |
| `retention/RETENTION_RULES.md` | Checkable rules for why viewers stay or leave, all platforms | RR-... | Strategist, script writer, editor, clip finder |
| `retention/DIAGNOSIS_CHECKLIST.md` | Fixed order of questions to predict drops in a draft and explain them in a posted video; verdict format | (uses RR, HK, CL IDs) | QA, editor, retention analyst, strategist |
| `retention/STRATEGIST_PLAYBOOK.md` | How the strategist judges videos, picks topics and runs the week | (uses shared IDs) | Strategist, team manager (as reviewer) |
| `platforms/INSTAGRAM.md` | What is different on Instagram: signals, length, hooks, captions/SEO, hashtags, Collabs, Trial Reels, timing, metrics, verified vs creator claims, API limits, don'ts | none (points cite sources) | Instagram team; anyone cross-posting to IG |
| `platforms/YOUTUBE.md` | Same for YouTube long-form, Shorts and podcasts | none | Future YouTube team (`04_YouTube/`) |
| `platforms/FACEBOOK.md` | Same for Facebook Pages | none | Future Facebook team (`05_Facebook/`) |
| `platforms/LINKEDIN.md` | Same for LinkedIn (host profile and Company Page) | none | Future LinkedIn team (`06_LinkedIn/`) |

### Example library
| File | What it is | Read by |
|---|---|---|
| `library/GOOD_BAD_EXAMPLES.csv` | 481 real or pattern cases (what happened, why, fix, rule taught, source). Row numbers are stable. | Anyone reviewing a draft or a flop |
| `library/EXAMPLES_INDEX.md` | How to use the CSV, column guide, canonical platform and verdict names, and the 60 most useful rows for the example account grouped by lesson | Every new agent during onboarding; reviewers |

### Research (evidence, not rules)
| Folder | What it holds |
|---|---|
| `research/cross_platform/` | Round 2 hooks/retention (`R2_hooks_retention.md`), repurposing and production (`R2_repurpose_production.md`), the verification table (`V_verification.md`: which claims are confirmed against official pages), and round 3 good/bad studies in `round3_good_bad/` (C1-C10, R3_A-R3_E) |
| `research/instagram/` | IG1 craft, IG2 growth/distribution, R2 B2B/podcast (some India notes: use only for an account whose profile targets India) |
| `research/youtube/` | A1 algorithm and policy, A2 growth, A3 packaging/SEO, A4 podcast/B2B, R2 packaging and Shorts/editing |
| `research/facebook/` | F1 algorithm/policy/API, F2 growth, F3 craft/captions/SEO, R2 deeper |
| `research/linkedin/` | L1 algorithm/policy/API, L2 growth, L3 craft/SEO, R2 deeper |
| `research/github/` | Candidate tools, API clients and Claude skills (`candidates.md`, `claude_skills.md`); nothing adopted without the owner |

### Proposals
| File | What it is |
|---|---|
| `examples/accounts/offstage/history/RESEARCH_PROPOSALS_A_F.md` (moved: the example account's own history) | The first account's approval list for research-based changes (Hinglish, as he wrote it); the approved changes live in the rules and skills |

### Which job reads what (quick map)
| Job | Start with | Then |
|---|---|---|
| Producer / research agent (before recording) | CLIP_RULES §1 | HOOK_BANK (cold opens), platform digest |
| Clip picker | CLIP_RULES §2-4 | EXAMPLES_INDEX §4.5 |
| Clip / video editor | CLIP_RULES §5-7, §10 | RETENTION_RULES, platform digest (specs) |
| Hook and caption writer | HOOK_BANK | platform digest §3-6, CLIP_RULES §7, §11 |
| Compliance checker | HOOK_BANK compliance section, CLIP_RULES §8 | platform digest "Things NOT to do", V_verification #4-6, #26 |
| Publisher / scheduler | platform digest "API and automation limits" | V_verification #7-13, #19, #24, #27 |
| Analyst / strategist | platform digest "What to measure" | STRATEGIST_PLAYBOOK, DIAGNOSIS_CHECKLIST, EXAMPLES_INDEX §4.8 |
| New platform team | this README §3 | everything in §1 |

---

## 2. How to update this folder

1. **New research is appended, never overwritten.** Put it in `research/<platform>/` or `research/cross_platform/` as a new file (for example `R4_...md`) with date, sources and evidence levels. Paraphrase only; never copy more than 15 words from a source.
2. **Claims that matter get verified.** Add a row to `research/cross_platform/V_verification.md` (or a new V file) with the official page, its date and a verdict (CONFIRMED / PARTLY / NOT FOUND / WRONG). Digests mark verified points with the V number.
3. **Rules get new IDs.** Add a rule to the right file with the next free ID (HK-, CL-, RR-, ...), its platform tags, evidence level and source file.
4. **Never delete or renumber an ID.** If a rule is wrong or outdated, mark it `RETIRED (date, reason, replaced by XX-nn)` and keep the line. Other files and agents cite these IDs.
5. **Library rows are appended** from 482, using the canonical platform codes and normalised verdicts in `library/EXAMPLES_INDEX.md`. Wrong rows are marked RETRACTED, not deleted.
6. **Digests are rewritten in place** (they cite sources, not IDs), with a dated line in their change log. When a fact changes (a limit, a policy, a feature), update the digest and say which research or V row it came from.
7. **Conflicts are written down, not hidden.** If two sources disagree, the digest or rule says so and states the working choice until a test or an official source settles it.
8. **Team rules are separate.** A change here does not change `03_Instagram/rules/` or any other team folder. Propose it to the owner (see `proposals/`), and apply only after his yes.
9. **Compliance first.** No rule may break the account's niche pack (for igaming: no consumer-gambling wording, links to operators, or India-facing promotion); see `hooks/HOOK_BANK.md` compliance section and V_verification #26.

---

## 3. How to teach a new platform team (checklist)

Use this when building `04_YouTube/`, `05_Facebook/`, `06_LinkedIn/`, `07_X_Twitter/` or `08_Others/`. Get the owner's yes before starting work in that folder.

- [ ] **Owner yes recorded** for building this team, and which accounts it will run.
- [ ] **Read the digest:** `platforms/<PLATFORM>.md`. If none exists (for example X), first run research into `research/<platform>/` and write the digest using the same sections as the existing ones.
- [ ] **Check the verified facts:** every limit, API quota and policy the team will rely on has a V row; anything "NOT FOUND" is treated as a creator claim.
- [ ] **Read the shared rules:** `hooks/HOOK_BANK.md`, `clips/CLIP_RULES.md`, `retention/RETENTION_RULES.md`, `retention/DIAGNOSIS_CHECKLIST.md`, `retention/STRATEGIST_PLAYBOOK.md`.
- [ ] **Pick the platform's subset:** filter each rule file by the platform tag (IG, YS, YL, FB, LI, ALL) and list which IDs the team applies, which it changes (with reason) and which do not apply.
- [ ] **Study examples:** read the 60 rows in `library/EXAMPLES_INDEX.md` §4, then filter the CSV by the team's canonical platform code. If the platform has few rows (Facebook has 1, LinkedIn 11), plan a research round to add its own.
- [ ] **Write the team's rules** in its own folder (`rules/PLATFORM_FACTS.md`, `rules/PLAYBOOK.md`, a compliance blocklist), citing shared IDs instead of copying rule text.
- [ ] **Build agent skills** per job (writer, editor, clip picker, publisher, analyst), each pointing to the knowledge files it uses and with a "lessons" section updated after each run.
- [ ] **Set metrics and judging windows** from the digest's "What to measure" section; log a baseline before changing anything.
- [ ] **Set the publishing route** from the digest's "API and automation limits" section (official API or an approved partner only; no browser automation where the platform bans it).
- [ ] **Compliance pass:** platform gambling policy, ad rules, AI labelling, guest consent; legal questions go to the owner.
- [ ] **Approval flow:** nothing is published without the owner's per-platform approval.
- [ ] **Test run:** one sample episode through the whole pipeline; record problems and fixes in the team's docs before going live.
- [ ] **Feed back:** new findings go to `research/`, new rules get new IDs here, and the digest change log is updated.

## Change log
- 24 Dec 2026: README created; adds `clips/`, `platforms/` and `library/EXAMPLES_INDEX.md`.
