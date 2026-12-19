# Growth stages and progression (v1.0, 12 Dec 2026)

The account always has ONE current stage and ONE current target. The Manager decides the stage from the
follower count and the numbers below, writes it in the Playbook, and every agent plans for that stage.
Thresholds marked (P) are platform facts (see PLATFORM_FACTS F13, F21) and are rechecked in the weekly refresh; the rest are starting
targets the system tunes from the account's own results.

## How a critical person thinks (apply before every plan)
1. **What is the real goal?** (owner's goal from the Account Brief, e.g. leads, guests, brand.)
2. **What is stopping it right now?** Name the one biggest blocker, with a number.
3. **Is the blocker a door that is closed, or a door we keep knocking on?** If data is closed until a threshold, stop knocking: work on reaching the threshold.
4. **What is the next milestone that removes the blocker, and what does it unlock?**
5. **Will reaching it actually solve the problem?** If not, what number would, and is that realistic in what time?
6. **What are the 2-3 actions with the best chance, and how will we know in 7 days if they work?**

## Stages
| Stage | Followers | What Instagram gives us | Main question | Focus | Exit to next stage |
|---|---|---|---|---|---|
| 0 Setup | any | Profile only | Is the account ready to be followed? | Name field with search words, clear bio (who it is for + why follow), link, 3 pinned best posts, highlights, consistent look | Profile checklist done |
| 1 Seed | 0-99 | Per-post reach, views, likes, comments, saves, shares, watch time. **No follower count history, no online-followers, no audience demographics (P)** | Which content makes strangers stop and follow? | Fix basics first (Account Status, no consumer-gambling tags, no own-link comments, keyword name field and bio, 3 pinned posts); hook in the first 2 s; 3 reels + 1 carousel a week; **every guest clip as a Collab from day one** (F17, R74); targets: median skip rate < 55%, ≥1 save per carousel, ≥1 follow per post | 100 followers |
| 2 Early | 100-199 | Audience demographics (top 45 entries) and follower activity become available (P, F21) | Are the followers really our target audience? | Check audience matches the target; profile visit → follow rate ≥10% | 200 followers |
| 2b Testing | 200-999 | **Trial Reels unlock at 200 followers** (professional account, eligible for recommendations; P, F13) | Which hook / format wins with non-followers? | Hook and format tests through Trial Reels without touching the grid; 1 Collab a week; series | ~1,000 followers and a repeatable format |
| 3 Growth | 1,000-9,999 | Full insights | How do we scale what works? | Series, collabs, guests' audiences, carousels for saves, lead path (link, DM keyword) | ~10,000 or the goal is met |
| 4 Scale | 10,000+ | Full insights; more monetisation and partnership tools (P, check weekly) | How do we turn reach into the business goal? | Partnerships, leads, sponsorship, community | Set by the owner's goal |

## Targets inside a stage
- The Manager sets the next target with a date range (e.g. "100 followers in 3-4 weeks") from the account's own recent rate, and checks every week.
- Every target says what it unlocks and why it matters to the owner's goal. If reaching it would not help the goal, the Manager says so and proposes a better target.
- Main numbers watched in every stage: **non-follower reach, 3-second hold, average watch time, shares per reach, saves per reach, follows per 1,000 reach.** Exact "good/bad" values are written by the system in the Scorecard from the account's own results and competitors, and updated weekly.

## Stage rules
- Never run tasks that need a later stage's data. Park them with `resume_when` (DEADLOCKS D01).
- When the stage changes, the Manager tells the owner in plain words what changed and what new things we can now see or do.
- Moving down (losing followers below a threshold) parks the higher-stage tasks again; no error loop.
