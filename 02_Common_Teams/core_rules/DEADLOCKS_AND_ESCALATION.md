# Deadlocks and escalation (v1.0, 12 Dec 2026)

> **Partly historical (2026-12-25).** Written for the old kit: `hive.py`, `hive/config.json`, the 15-minute tick and its run budgets are now `smm.runner` (hourly tick at :02, max 3 AI runs a tick and 40 a day, `03_Instagram/team/jobs.json`), `smm.registry` (retry once, then blocked, loop freeze after 3 fails) and `smm.queue`. Where this file and the code differ, the code and `03_Instagram/docs/DECISIONS.md` win. IDs here (D01-D36 = deadlocks) are not the decisions D-01..D-23.

> System errors (router, tokens, crashes, zombie runs, suspended jobs) and the ALERT rules are in `ERRORS_AND_RECOVERY.md` (E-01..E-14, v1.9). D19 (circle of 3+ agents) is now enforced in code.

Every agent and every script follows this file. It sits under each team's `rules/CONSTITUTION.md` (Instagram: `03_Instagram/rules/CONSTITUTION.md`) and above an agent's own files.
Goal: **no agent ever waits, loops or repeats without a way out.** When stuck, an agent stops, reports,
and the Main Manager decides. The owner is asked only when only the owner can unblock it.

---

## 0. Self-repair first (owner clause C-46)
Before reporting BLOCKED, the agent (or the router) tries the listed self-repair ONCE. Escalate to the Manager only
if self-repair is impossible or did not work; the Manager asks the owner only when only the owner can unblock it.
| Code | Self-repair the agent/router does itself | Escalate when |
|---|---|---|
| D01 not enough followers | switch to per-post metrics + competitor public data; finish the task with that; park only the part that needs 100+ (`park --when followers>=100`) | never for the switch; Manager is told once in the weekly summary |
| D02 permission missing | do the task without that data source; mark the gap | the feature is needed for the goal |
| D03 token invalid | none (needs owner) | at once |
| D04 / D09 rate or platform cap | park until the reset time | if it repeats 3 days in a row |
| D05 metric removed | use the replacement metric if PLATFORM_FACTS names one | no replacement known |
| D06 too early | park until 24h/72h/7d | never |
| D07 outage | 1 retry after 5 min, then park 1 h | still down after 3 h |
| D08 competitor not readable | skip it for 30 days; use the next competitor | never |
| D10 missing input | do everything that does not need it; state the assumption | the missing part decides the outcome |
| D14 unusable file | try the other copy/format in the INPUT folder | none usable |
| D15 Drive/sheet down | keep local queue (outbox does) | down 24 h |
| D16/D25 duplicate | stop; reuse the earlier output | never |
| D17 same error twice | change ONE thing (smaller scope, other source, other method) and try once | that also fails |
| D18 ping-pong | router blocks; IG-00 picks one owner | (already escalated) |
| D21 stale | split the task into a smaller first step | no progress after the split |
| D22 research not converging | decide with current evidence, confidence stated | the decision is high-risk |
| D23 QC fails twice | change the brief using the QC notes | fails a third time |
| D27 usage limit | router pauses all runs; high-priority list kept | never (owner sees it in digest) |
| D28 run cap | queue by priority (TOKEN_ECONOMY §5) | never |
| D29 computer slept | run each missed job once on wake | never |
| D31 inconclusive test | extend once or accept "no difference" | never |
| D34 nothing new to post | fallback pipeline (old clips, research carousels) | gap > planned |
Repairs that change a configurable threshold of OUR OWN (not a platform or owner rule) are written in the output:
`Self-repair: relaxed <rule> from <x> to <y> because <reason>.`

## 1. The stuck protocol (every agent, every time)

0. **Self-repair** per §0 once. If it works, continue and note it. If not:
1. **Detect.** You are stuck if any of these is true:
   - the same call or task failed 2 times with the same error;
   - the data you need does not exist yet (platform limit, too new, too small);
   - you need an input, decision or approval you do not have;
   - you are about to start a task whose fingerprint (agent + task type + same inputs) already ran in its cool-down window (section 4);
   - your work has made no progress for 2 runs in a row.
2. **Stop.** Do not retry a third time. Do not rewrite the same report with the same data. Do not "try a different wording" of the same failing call.
3. **Report to the Manager (IG-00, who passes it to MM-00)** in one block:
   ```
   BLOCKED: <code from section 3, e.g. D01>
   What I was doing: <task id + one line>
   What happened: <exact error or missing thing>
   Tried: <attempt 1>, <attempt 2>
   What still works: <what I CAN do without the missing thing>
   Needs: <decision | input from owner | permission | time (resume on <date/condition>)>
   My suggestion: <the next best action>
   ```
4. **Park the task** with a resume condition (`resume_when: followers >= 100`, `resume_on: 2026-12-14 01:30`, `resume_when: owner answers Q-0007`). A parked task is not retried by the timer; it wakes only when its condition is true.
5. **Keep working on what you can.** Being blocked on one thing is never a reason to stop everything.

## 2. What the Manager does with a BLOCKED report

The Manager (MM-00) answers every BLOCKED within the same run, in this order:
1. **Is it a platform limit or a rule?** Then it is not a bug. Re-plan around it (substitute data, different goal) and tell the owner in plain words (section 5).
2. **Can another agent or another data source do it?** Re-allocate: give the task to that agent with a new task id and a clear brief.
3. **Can it be done later automatically?** Park with a resume condition and say when.
4. **Does it need the owner?** Ask the owner ONE question in plain words, log it in AI Questions, and park the task until the answer comes.
5. **Is it a real fault (bug, broken file)?** Stop that route, record it as a fix item, and tell the owner what is affected and what still runs.
The Manager never answers a BLOCKED with "try again" unless something changed (new token, new data, new date).

## 3. Deadlock catalogue

Each line: **signal** → agent does → Manager does → owner hears → exit.

### A. Data and platform limits
- **D01 Not enough followers for the data** (e.g. under 100 followers: follower count, online followers and audience demographics are not returned by Meta).
  Signal: metric missing or error for account insights while followers < 100. → Agent: stop after the first empty result; switch to what IS available (per-post reach, views, likes, saves, shares, watch time; competitor public data via Business Discovery). → Manager: set the goal "reach 100 followers" as the current stage target (GROWTH_STAGES.md), ask strategy and research agents for a plan to get there, park all demographics tasks with `resume_when: followers >= 100`. → Owner hears: "Instagram audience details tab kholta hi tab hai jab 100 followers hon. Abhi 87 hain. Isliye pehla goal 100 tak pahunchna hai; uske liye ye 3 kaam karenge. Shuru karein?" → Exit: followers ≥ 100, then the parked tasks resume once.
- **D02 Permission not granted** (Meta error #10 / #200, App Review needed, e.g. hashtag search, publishing). → Agent: one call, then stop; list what the permission would unlock. → Manager: check if the feature is worth asking for; if yes, ask the owner with the exact steps; if no, re-plan without it. → Exit: permission added, or feature dropped from the plan.
- **D03 Token expired or invalid** (#190). → Agent: stop all API work. → Manager: tell owner which steps renew it; everything API-based is parked. → Exit: owner runs set_secret with a new token; Manager runs one test call.
- **D04 Rate limit** (#4, #17, #32, #613). → Agent: stop; note the reset time. → Manager: park until the reset time plus 10 minutes; reduce calls (cache, fewer fields). → Exit: time passes. Never loop-retry.
- **D05 Metric removed or changed by Meta** (deprecated field). → Agent: stop that metric; report the exact error. → Manager: update METRICS_DICTIONARY and PLATFORM_FACTS in the weekly refresh; use the replacement metric. → Exit: files updated.
- **D06 Too early for data** (post under 24 h old, no posts this week). → Agent: do not report "zero". → Manager: schedule the check at 24 h / 72 h / 7 d. → Exit: time passes.
- **D07 Network or Meta outage** (5xx, timeout). → Agent: 1 retry after 5 min, then stop. → Manager: park 1 hour; if it repeats 3 hours, tell the owner. → Exit: a successful call.
- **D08 Competitor data unavailable** (private or personal account in Business Discovery). → Agent: mark that competitor "no API data", use public web view if allowed or skip. → Manager: tell owner once; keep the competitor in the fixed list. → Exit: none needed; stop trying for that account for 30 days.
- **D09 Platform cap reached** (e.g. hashtag search 30 unique tags per 7 days, publishing cap per 24 h). → Agent: stop; list what was not done. → Manager: re-prioritise inside the cap. → Exit: window resets.

### B. Inputs and owner
- **D10 Missing input** (fact, file, transcript, sponsor detail). → Agent: list exactly what is missing and what you can do without it. → Manager: check the Input Master first; if not there, ask the owner one question with why; park. → Exit: answer arrives and is saved to the sheet.
- **D11 Owner not answering** (question open more than 48 h). → Manager: send one reminder with the cost of waiting; continue with the safest default ONLY for reversible, non-public work and say so; never for LOCKED items. After 7 days, close the question as "not needed" and drop the blocked work from the plan. → Exit: answer, or work dropped.
- **D12 Owner asks for something that breaks a rule or will hurt the account** (50 posts a day, buying followers, copying a competitor, posting without disclosure). → Manager: say no clearly, explain the harm in plain words, give the better alternative (ig-expert-playbook "Pushback"). If the owner insists and it is not illegal or a safety rule: do it, log it as an owner override in Strategy Log, measure it, and report the result after 7 days. → Exit: decision logged.
- **D13 Two owner rules contradict** (old clause says X, new instruction says Y). → Manager: before writing anything, tell the owner: "Pehle aapne C-07 mein X kaha tha, ab Y keh rahe ho. Dono saath nahi chal sakte. Kaunsa rakhein?" Then write the new clause with `--replaces` or keep the old. → Exit: owner chooses. Until then, follow the older clause.
- **D14 File unusable** (too big for chat, wrong format, corrupt). → Agent: say which file and why. → Manager: ask the owner to drop it in the INPUT folder or give another format. → Exit: new file.
- **D15 Drive or sheet not reachable** (output_root not set, sync down). → Agent: keep writing local copies (outbox does this). → Manager: tell owner once; backfill when it is back. → Exit: sync works.

### C. Workflow loops
- **D16 Duplicate task** (same fingerprint inside its cool-down). → Router/agent: refuse to start; write "DUPLICATE of <task id>". → Manager: no action unless new inputs exist. → Exit: cool-down ends or inputs change.
- **D17 Retry loop** (same error 2 times). → Stop (section 1). → Manager: section 2. → Exit: something changed.
- **D18 Ping-pong between agents** (A sends to B, B sends back to A, more than 2 rounds; e.g. growth report going back and forth). → Router: stop the third hop; mark both items BLOCKED D18. → Manager: decide the final owner of the item and close the other side. → Exit: one agent owns it.
- **D19 Circular wait** (A waits for B, B waits for A). → Router: detect by the waiting chain; mark D19. → Manager: break the circle by giving one side a default input or doing that step itself. → Exit: chain broken.
- **D20 Approval never comes.** → Same as D11 but never a default: LOCKED and creation items stay parked. Manager sends one reminder per day max, in the daily or weekly summary, not separately.
- **D21 Stale task** (no progress 2 runs or 24 h). → Agent: report what is left. → Manager: re-brief, split the task, or cancel it. → Exit: new task or cancelled.
- **D22 Research never "enough"** (more searches add nothing new). → Agent: stop when 2 searches in a row add no new fact, or when the research budget is used; report "confidence: low/medium/high" with what is unknown. → Manager: decide with what exists; schedule a check of the decision instead of more research. → Exit: decision made.
- **D23 Output fails quality check twice.** → Agent: stop after 2 fix rounds (R45). → Manager: change the brief, pick another agent, or ask the owner what "good" looks like with 2 examples. → Exit: new brief.
- **D24 Agents disagree** (strategist says X, analyst says Y). → Manager: compare the evidence, pick one, write why in the decision log; if both are weak, run a small test. → Exit: decision or test.
- **D25 Same report rewritten with no new data.** → Router: block a report if its inputs have not changed since the last version. → Exit: new data.
- **D26 Task marked done without output** (bookkeeping only). → Router: a task is DONE only if its output file exists and is newer than the task. Otherwise reopen it as D21. → Exit: output exists.

### D. Resources
- **D27 Usage limit reached** (5-hour or weekly Claude limit). → Agent: stop cleanly, save state. → Manager: park all non-urgent work until the reset; keep a short list of what runs first after the reset; tell the owner the reset time. → Exit: reset time.
- **D28 Daily run cap reached.** → Router: stop; queue the rest by priority. → Exit: next day.
- **D29 Computer asleep or off** (missed scheduled jobs). → On wake: run each missed job once (not once per missed tick), newest data first. → Manager: mention it only if something time-bound was missed. → Exit: catch-up done.
- **D30 Storage full** (Drive 15 GB, disk). → Agent: stop writing large files. → Manager: tell owner what is using space and what can be archived; never delete without the owner. → Exit: space freed.

### E. Strategy
- **D31 Experiment inconclusive** (too few posts, numbers too close). → Manager: do not declare a winner; extend the test or accept "no difference" and move on. Never repeat the same test more than twice.
- **D32 Numbers drop after a rule change.** → Manager: compare with the previous 2 weeks; if worse beyond normal ups and downs, roll back to the previous Playbook version and tell the owner.
- **D33 Owner unavailable for days** (travel, "10 din post nahi karenge"). → Manager: do not stop posting by default; propose making and pre-scheduling the posts before they leave (posting still needs their approval of each post in advance). → Exit: queue approved, or owner confirms a pause.
- **D34 Nothing new to post** (no new episode or footage). → Manager: use the fallback pipeline: clips from older episodes not yet used, carousels from research, stills with text, a question post. Never post nothing for more than the planned gap without telling the owner.
- **D35 Niche rule conflict** (e.g. iGaming: content that looks like promoting gambling). → Agent: stop that draft. → Manager: rewrite to education/industry angle, add 18+ where needed. → Exit: compliant version.
- **D36 Platform change makes the Playbook wrong.** → Weekly refresh finds it; Manager rewrites the affected rules with date and source; tells owner in the weekly summary.

## 4. Anti-loop numbers (defaults; the Manager may tune them and must log changes)
| Item | Limit |
|---|---|
| Same failing call | 2 tries, then BLOCKED |
| Quality fix rounds | 2 |
| Hand-offs of one item between two agents | 2, the third is blocked (D18) |
| Same research question (fingerprint) | once per 7 days unless inputs changed |
| Same report | only when its input data changed |
| Owner reminders | 1 per open question per 48 h, inside the normal summary |
| Parked task | wakes only on its resume condition |

## 5. Telling the owner (always plain words)
The owner may know nothing about Instagram. Every message about a block has four parts, in Hinglish, no jargon:
1. **Kya hua:** what happened, in one line.
2. **Iska matlab:** what it means for the account.
3. **Ab hum kya karenge:** what the team will do instead (the next best path).
4. **Aapse kya chahiye:** the one thing needed, or "kuch nahi".

Example (D01):
> **Kya hua:** Hum audience report bana rahe the, lekin Instagram ye data tab hi deta hai jab account par 100 followers hon. Abhi 87 hain.
> **Iska matlab:** Abhi ye pata nahi chal sakta ki hamare followers kis desh ya umar ke hain. Isse rukne ki zaroorat nahi hai.
> **Ab hum kya karenge:** Pehla goal 100 followers. Uske liye: profile theek karna, 3 best reels pin karna, aur hafte mein 4 reels jo pehle 3 second mein hook karein. Har post ke views aur shares se seekhenge. 100 hote hi audience report apne aap ban jayegi.
> **Aapse kya chahiye:** Bas haan ya na: kya hum is plan se shuru karein?
