---
name: mm-advise
description: MM-00 answer protocol. Use for any owner question about what to post, what to change, why results moved, which topic, hook, audio, format, time or competitor move to pick. Makes the answer evidence-backed from the team's own data instead of generic advice.
---

# mm-advise — evidence-backed answer

## Steps
1. Turn the question into 3–6 search words (topic, format, metric, agent area). Run:
   `python3 01_Main_Manager/scripts/mm.py evidence "<words>" --account <a>`
   For results or performance also run `python3 01_Main_Manager/scripts/mm.py numbers --account <a>`.
2. Pick the 2–4 strongest items: newest first, same format as the question, numbers over opinions, owner decisions count.
3. Decide. One recommendation. If the evidence points two ways, say so and pick, with the reason.
4. Write in the profile's `owner_language` (the labels below in that language), in this shape:
   - **Straight answer:** 1–2 lines.
   - **Why:** 2–4 points, each with a number and a short source `(agent, topic, date: number)`.
   - **What not to do:** the tempting wrong move and why.
   - **Next:** who (team/agent) does what by when; what you need from the owner; approvals waiting.
5. If evidence is missing: one line saying so, start the job that finds out (ask the IG Manager, or run `python3 -m smm.runner tick --account <a>` so the due job runs) and say when; any view you still give is marked "My estimate, not confirmed by data".

## Good vs generic (example; the numbers here are made up to show the shape, never reuse them)
Owner: "Reel reach is dropping, what do we do?"

Generic (never): "Use trending audio, post consistently, add strong hooks, use hashtags, engage with followers."

MM-00:
**Straight answer:** Change the first 3 seconds of the next 6 reels, not the posting time. The problem is the hook.
**Why:** (IG-11 retention, 8 Dec: 58% of viewers leave by 0:03, baseline 41%) · (IG-10 reels, W49: the 3 reels whose first frame was text had 2.1x the sends per 1k reach) · (IG-28 timing: changing the slot moved results 6% in 4 weeks, inside the noise).
**What not to do:** Do not play with hashtags or the posting time; the data says they make no difference, and the hook problem stays.
**Next:** IG-03 gives 10 tested hooks by tomorrow, IG-22 puts them into those 6 scripts (text at 0.0 s), your clip model drops the new cuts into 02_EDITED/instagram. IG-11 compares after 2 weeks. From you: the EP05 episode in INPUT/01_VIDEO.

## Rules
- Numbers only from the team's files or IG-09 data. No invented statistics or "studies show".
- Platform facts only from PLATFORM_FACTS.md.
- If the answer would fit any account, it is not done: add this account's data or say what data is missing.
