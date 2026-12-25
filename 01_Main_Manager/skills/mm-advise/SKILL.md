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
4. Write in the owner's language, in this shape:
   - **Seedha jawab:** 1–2 lines.
   - **Kyun:** 2–4 points, each with a number and a short source `(agent, topic, date: number)`.
   - **Kya nahi karna:** the tempting wrong move and why.
   - **Aage kya:** who (team/agent) does what by when; what you need from the owner; approvals waiting.
5. If evidence is missing: one line saying so, start the job that finds out (ask the IG Manager, or run `python3 -m smm.runner tick --account <a>` so the due job runs) and say when; any view you still give is marked "Mera andaza, data se pakka nahi".

## Good vs generic (example; the numbers here are made up to show the shape, never reuse them)
Owner: "Reels ki reach gir rahi hai, kya karein?"

Generic (never): "Use trending audio, post consistently, add strong hooks, use hashtags, engage with followers."

MM-00:
**Seedha jawab:** Agle 6 reels me pehle 3 second badlo, posting time nahi. Problem hook me hai.
**Kyun:** (IG-11 retention, 8 Dec: 58% log 0:03 tak chale jaate hain, baseline 41%) · (IG-10 reels, W49: jin 3 reels me pehla frame text tha unki sends/1k reach 2.1x thi) · (IG-28 timing: slot change se 4 hafte me farak 6%, noise ke andar).
**Kya nahi karna:** Hashtags ya posting time ke saath mat khelo; data kehta hai wahan se farak nahi aa raha, aur hook ka problem waise hi rahega.
**Aage kya:** IG-03 kal tak 10 tested hooks dega, IG-22 un 6 scripts me lagayega (text 0.0s par), aapka clip model naye cuts 02_EDITED/instagram me daalega. 2 hafte baad IG-11 compare karega. Aapse: EP05 ka episode INPUT/01_VIDEO me chahiye.

## Rules
- Numbers only from the team's files or IG-09 data. No invented statistics or "studies show".
- Platform facts only from PLATFORM_FACTS.md.
- If the answer would fit any account, it is not done: add this account's data or say what data is missing.
