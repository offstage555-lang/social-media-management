# R3 agent C5: the MIDDLE of a video (pacing, cuts, b-roll, captions, sound, pattern interrupts; why viewers leave mid-video)

> **D-27:** researched for the example account (OFFSTAGE: a B2B iGaming interview podcast, examples/accounts/offstage). Lines that apply a finding to OFFSTAGE are that account's example; for any other account read them as "the account in the profile" (accounts/<a>/config.json).


Read in the owner's Chrome (own tab, videos muted before reading). Transcripts read with javascript_tool. Timestamps marked "~" are estimated from the position in the transcript (the DOM transcript was read as text without times), so treat them as approximate.

Honest count: see "Counts" at the bottom. The shared Chrome was overloaded by parallel agents (frequent "too busy" errors, two full disconnects, many empty transcript panels), so the count is well below the 50 target.

Raw notes: /home/claude/research/round3/_C5_notes.md

## 1. Videos read

| # | Title | Channel | Date | URL | full/partial | 1-line takeaway |
|---|---|---|---|---|---|---|
| 1 | How To Edit SO GOOD That People Can't Stop Watching | Gavin Herman | 2025-09-17 | https://www.youtube.com/watch?v=C3U1YGwLopU | full | Pace is a choice; slowing down for a serious beat is the pattern break; sound is the glue, bad audio is an exit |
| 2 | Doobydobap's Editing Hacks to Improve Your Pacing | (channel interview, Doobydobap team) | 2025-06-10 | https://www.youtube.com/watch?v=fH_6iL2EmHM | full | Cap each segment at 2-3 min; move long on-camera exposition into a 23-s VO over b-roll |
| 3 | Pacing in Film Editing: The Framework Pro Editors Use | Inside The Edit | 2026-05-29 | https://www.youtube.com/watch?v=bCVeyUFGxi8 | partial (8k/11.8k) | Pacing problems sit BETWEEN scenes: two same-gear segments in a row go flat after 20-30 s |
| 4 | Why People Don't Watch Your Videos (It's Not the Algorithm) | Adam Ivy | 2025-10-23 | https://www.youtube.com/watch?v=sa4DxqjJmvw | partial (7k/15k) | Viewer re-decides every 60-90 s; reset with new angle/energy/question, not harder editing |
| 5 | Why Viewers Leave Your Video in 30 Seconds (5 Retention Fixes) | SilentScreenLab | 2026-11-30 | https://www.youtube.com/watch?v=pMnI5wl6ySg | partial (8k/10.6k) | Visual change every 10-15 s; rehook every 60-90 s; midpoint reset; one open loop at a time |
| 6 | The Mystery of Audience Retention (It's Not What You Think) | Daryn Strauss | 2026-11-16 | https://www.youtube.com/watch?v=92W1hQLXk3s | partial (8k/10.6k) | Mid-video exits happen when the video stops CHANGING in meaning, not when it is slow |
| 7 | Pacing in Film Editing: Techniques Every High-End Editor Must Know | Inside The Edit | 2025-12-06 | https://www.youtube.com/watch?v=CdyTIng0M8Q | partial (7k/9.4k) | Four drivers of pace: cut speed, action in frame, subject distance, camera movement |
| 8 | The MOST IMPORTANT Part of Video Editing (shot length) | Aidin Robbins | 2021-12-02 | https://www.youtube.com/watch?v=XDi9Q1vwQBs | full | Shot length proportional to information in the shot; cut on motion |
| 9 | Why Your Viewers Stop Watching After 30 Seconds | Luke Somerfield | 2025-08-09 | https://www.youtube.com/watch?v=9W1T8XP57XA | full | Front-load best edits; 70% never see the polished middle |
| 10 | How to Edit B-Roll Like a Pro | Inside The Edit | 2025-12-28 | https://www.youtube.com/watch?v=jN3TIBIQlac | partial (7k/8.3k) | B-roll on the exact emotional word ("vertical" alignment), not wallpaper |
| 11 | How To Edit A Talking Head Video (The Actual Principles) | John Hague (JH Media) | 2025-07-07 | https://www.youtube.com/watch?v=HpZ8JCpOEn8 | partial (7k/11.4k) | Visuals must EXTEND, not repeat, what is said; layered sound; max 3 elements on screen |
| 12 | Complete Viral Talking Head Videos Masterclass | Vlad Sateev | 2026-09-30 | https://www.youtube.com/watch?v=-qx_ukaSkBY | partial (7k/33k, captions part) | Captions: no gaps, single line for older audiences, inside safe zone |
| 13 | This Editing trick will improve retention by 40% | THE EDITOR GUY | 2026-08-14 | https://www.youtube.com/watch?v=RMBzR2DnEss | full (short) | Interrupt needs an established pattern; max 2 interrupts in a short, 3-4 in a long retention edit |
| 14 | How to Edit VIRAL Talking Head Videos Using ONLY Claude (Minimal Style) | Joseph (Ultimate Editors) | 2026-10-31 | https://www.youtube.com/watch?v=g9xoKm5DEeU | partial (7k/27k) | Premium educational style: literal visual per script segment + key-word emphasis + one consistent look |
| 15 | Why Simple Storytelling Makes Better Videos | Tim Runia | 2026-01-29 | https://www.youtube.com/watch?v=UPtkVL0CrLU | partial (7k/19.6k) | One emotional question under the whole video; every scene a new angle on it |
| 16 | The Zoom Cut That Makes Talking Head Videos Pop | Design Success Lab | 2026-09-09 | https://www.youtube.com/watch?v=MNWbIZ7MNoA | full | Punch-in zoom: keep the eyes on the same line so attention does not jump |

Opened but not counted (no transcript loaded, or no teaching content): eraB3u3e7aM, mF1tjOxcd9c, zmmKLWSkzdc, 9jRZIqPQHm8, 7F0Qb4RCr6s, u5FOzXpMsbw, Tlv8y7syMH4 (transcript panel empty); MV-S0OXqpAw (portfolio sample), mNyBUOYvAbA (rambling livestream).

Source quality note: #5 (SilentScreenLab, 33 views) and #13 (THE EDITOR GUY, "40%" claim unsupported) are low-authority/compiled; their rules are kept only where other sources agree. Inside The Edit (Paddy Bird) is a professional film editor, but teaches long-form narrative; apply to OFFSTAGE full episodes and long YouTube cuts more than to reels.

## 2. GOOD vs BAD examples

| Example | Verdict | What happens (second by second / beat by beat) | Why it holds or loses viewers | Fix | Source + timestamp |
|---|---|---|---|---|---|
| Inside The Edit demo: two reflective scenes back to back (photographer waiting for light, beautiful shots + emotional score) | BAD | Scene 1 slow/reflective; scene 2 same gear, same score; flat by ~30 s into scene 2 | "Seen this already": no change of emotional gear, so attention drifts even with great shots | Follow a reflective beat with an observational/progression or tension beat | bCVeyUFGxi8 ~5:00-7:30 |
| Inside The Edit demo: two intense scenes back to back (busy city, noise) | BAD | High-intensity scene then another; overwhelming 20-30 s into the second | The mind cannot hold max intensity; overwhelm turns into disinterest | Drop to a slow/intimate gear after an intense run | bCVeyUFGxi8 ~7:30-8:30 |
| Doobydobap food video, salt-coffee history segment | BAD then fixed | Original: 7-8 min of her on A-cam explaining history | Felt like a lecture; viewers skip to "the next food" | Rewritten as a 23-s dense VO over b-roll; each food segment capped at 2-3 min | fH_6iL2EmHM ~1:30-2:40 |
| Doobydobap intro "fan edit" (speed ramps 800%/400%, long vs very short cuts) | GOOD | Long shot, then a burst of rapid cuts, speed ramps up and down; 60 fps footage for clean 50% slow-mo | Contrast in cut length and speed is itself the stimulus | Shoot 60 fps; vary cut length and speed on purpose | fH_6iL2EmHM ~0:50-1:30 |
| Adam Ivy: hook answered at once ("Why your videos die after 48 hours? It's the algorithm.") | BAD | Question asked, fully answered in the next line | Question answered = video over; nothing left to stay for | Deepen the stake line by line; reveal the cause later ("it's something you do in the first 30 s") | sa4DxqjJmvw ~5:30-6:30 |
| Adam Ivy's own "surgery" editing (every cut perfect, no breathing room) | BAD | Tight cuts, zero pauses, every frame "justified" | Boring; underperformed; faster/harder editing did not hold people | "Edit with a spoon, not a scalpel": let it breathe; reset attention every 60-90 s | sa4DxqjJmvw ~7:30-8:30 |
| Daryn Strauss: spare-room makeover told as a list of tips | BAD | Desk tip, lighting tip, storage tip, walls tip | Each section starts over; nothing builds, nothing to track | Give a pursuit: "studio by Monday?" desk arrives and fits (progress), blocks the only outlet (new problem) | 92W1hQLXk3s ~5:40-7:00 |
| Daryn Strauss, her own video's midpoint twist | GOOD | First half eliminates "suspects" (pacing, confusion, visuals); at the middle: "we've been investigating the wrong crime" | A change of meaning at the usual drop point gives a fresh reason to stay | Plan a reframe/twist at the midpoint | 92W1hQLXk3s ~3:30-4:30 |
| Generic "retention edit": angle switches, b-roll, SFX, zooms, but the story never changes | BAD | Something moves every few seconds; content stays the same | Visual changes wake the viewer for a moment but give no reason to care ("jump-starting a dying battery"); tired but not invested by ~3:00 | Add progress, an obstacle or a new question; let visual changes support meaning changes | 92W1hQLXk3s ~1:00-3:30 |
| Sports documentary line "the moments before kick-off are the most terrifying" over generic warm-up/crowd/stadium b-roll | BAD | B-roll used as wallpaper over an emotional line | Viewer hears the emotion but does not feel it | Put a matching emotion on the exact word: isolated stare, nervous leg tap, deep breath in closeup | jN3TIBIQlac ~3:30-5:00 |
| JH Media: movie-theatre closures piece, external editor vs in-house editor | BAD (external) vs GOOD (in-house) | External: basic b-roll + on-screen text repeating the VO. In-house: visuals showing the implications | Repeating adds nothing; extending adds information and emotion | B-roll/graphics must show what the words do not (consequence, scale, reality) | HpZ8JCpOEn8 ~2:30-3:30 |
| Good Will Hunting "it's not your fault" scene with every pause cut out (JH Media demo) | BAD | Lines stacked back to back, no silences | Emotion and rhythm removed; the moment stops landing | Keep the pauses in emotional moments | HpZ8JCpOEn8 ~1:00-2:00 |
| Flintlock-reload explainer: one SFX vs layered SFX (JH Media demo) | BAD vs GOOD | Same VO; one version has one sound, the other layered sound | One sound is flat; layered sound builds a scene | Layer sounds; match SFX to the visual world; dynamic-EQ the music so the voice sits in a pocket | HpZ8JCpOEn8 ~4:00-5:30 |
| Faceless/narrated video with one static image while the voice continues | BAD | Same image holds for many seconds | Eyes get bored before ears; slow steady bleed, no cliff | Change the visual every 10-15 s; numbers as big cards | pMnI5wl6ySg ~4:30-5:30 |
| Section that fully answers itself (midpoint-dip pattern) | BAD | Point made and closed; no open question | Gives a "polite exit"; dip in the middle of the graph | Leave one question hanging; at halfway restate the stakes and what is still coming | pMnI5wl6ySg ~6:00-7:00 |
| Gavin Herman demo: voice with laundry noise and reverb, music cut | BAD | Audio drops to echoey, noisy voice with no bed | Bad audio alone makes him want to leave | Denoise/dereverb; music under the voice; SFX synced to the visual (door shut) | C3U1YGwLopU ~6:30-8:00 |
| MrBeast-style pacing that slows down for an emotional beat (Gavin Herman) | GOOD | Fast default rhythm, then a deliberate slow-down at a serious moment | Breaking the expected rhythm is the pattern break; lets the viewer feel it | Slow down on the key emotional/serious point, fast elsewhere | C3U1YGwLopU ~1:00-2:00 |
| "Cool" motion graphics added for style vs purposeful animation (Gavin Herman) | BAD vs GOOD | Bad: copying an animation style because it looks cool. Good: reveal each layer of the earth as it is named; animated chart for a complex idea | Decorative motion is noise; purposeful motion makes the idea easier | Every animation must clarify or move the story | C3U1YGwLopU ~5:30-6:30 |
| "Arthur" premium minimal educational talking-head style (analysed by Ultimate Editors) | GOOD | 1-2 key words bold serif italic centred, rest small; b-roll literally showing each script segment, with paper texture and edge blur; line animations the camera follows; graph scenes for numbers | Every segment has a literal visual and an emphasised key word; one consistent look reads as premium | Split the script into segments, one literal visual per segment, emphasise key words, keep one visual system | g9xoKm5DEeU ~1:00-6:00 |
| Word-by-word captions that leave gaps with no text (Vlad Sateev) | BAD | Single-word mode; at pauses nothing on screen | Breaks the reading rhythm; sound-off viewers lose the thread | Single-line captions with a short max length and no gaps; single line, not word-pop, for older audiences | -qx_ukaSkBY ~2:30-4:30 |
| Tim Runia's own video "why not to follow your dreams" | GOOD | Opens already running (unexplained); contradiction (living the dream at 80k subs BUT a story about why not to follow it); "you're right to ask, we'll get back to that"; then every scene is a new emotion on the same question | One emotional question carries the middle; the explicit promise to return keeps the loop open | Write the one emotional question; test every scene against it | UPtkVL0CrLU ~0:30-4:00 |

## 3. Retention rules for the middle (checkable)

1. **The video must change in meaning at least every 60-90 s** (new problem, decision, discovery, question or angle). Check: list the beats; flag any 90-s stretch that only adds info. Evidence: Adam Ivy (decision points every 30-90 s on graphs), Daryn Strauss, SilentScreenLab. Confidence: Creator-tested opinion, consistent across 3 sources.
2. **Visual change every 10-15 s in narrated/faceless or talking-head sections** (new image, punch-in, chart, number card, angle, caption highlight). Check: no single static visual held more than 15 s unless it is an emotional beat. Evidence: SilentScreenLab; Adam Ivy (successful videos change something every 30-45 s on mute = scene-level change). Confidence: Opinion/creator-observed.
3. **Visual change alone does not count as a rehook.** A cut, zoom or SFX without new meaning only wakes the viewer for a moment. Check: every planned "pattern interrupt" sits on a line that changes something. Evidence: Daryn Strauss; Gavin Herman (pattern breaks should be tempo changes with a reason). Confidence: Opinion (pro writer-producer).
4. **Never put two segments of the same pace/emotion back to back.** Alternate gears (reflective, observational, progression, tension, intensity). Check: label each segment's gear; no two adjacent identical. Evidence: Inside The Edit demos (flat at ~20-30 s into the second same-gear scene). Confidence: Pro editor demo.
5. **No section closes itself.** Each section ends with one open question or a nudge to the next. Only ONE open loop at a time. Check: last line of each section points forward. Evidence: Adam Ivy, SilentScreenLab. Confidence: Opinion.
6. **Midpoint reset or twist at about 40-60%.** Restate the stakes, say what is still coming, or reframe. Check: the script has a marked midpoint line. Evidence: SilentScreenLab, Daryn Strauss (live demo). Confidence: Opinion.
7. **Exposition goes into a tight VO over b-roll, not long on-camera explaining.** Check: no on-camera "history/background" block longer than ~30 s. Evidence: Doobydobap (7-8 min cut to 23 s). Confidence: Creator-tested.
8. **Cap segment length; viewers skip to the next item.** Food/list segments 2-3 min max. For OFFSTAGE: one topic block (e.g., licensing in Brazil) 2-3 min, then a new question. Evidence: Doobydobap. Confidence: Creator-tested.
9. **B-roll and graphics must extend, never repeat, the words.** Check: for each b-roll shot, does it show something the sentence did not say (scale, consequence, the real thing)? Evidence: JH Media side-by-side; Inside The Edit. Confidence: Pro editor demo.
10. **Emotional b-roll goes on the exact keyword** (vertical alignment), process b-roll in a chain (horizontal). Evidence: Inside The Edit. Confidence: Pro editor.
11. **Do not cut out every pause in emotional or important moments.** Fast "no-breath" cutting is fine for info runs, wrong where meaning lands. Evidence: JH Media (Good Will Hunting demo), Gavin Herman, Adam Ivy. Confidence: Opinion, 3 sources agree.
12. **Any sentence that repeats the previous one gets cut.** Evidence: SilentScreenLab. Confidence: Opinion (common editing practice).
13. **Audio: clean voice first.** Denoise/dereverb; music always under the voice (carve mid-frequencies); SFX layered and synced to the picture and matching its world. Check: no section where music competes with voice; no room echo. Evidence: Gavin Herman, JH Media. Confidence: Opinion, 2 sources.
14. **Change the music bed when the section changes**; JH Media also suggests changing song or song section 2-3 times in the first minute (long-form). Evidence: JH Media. Confidence: Opinion.
15. **Max 3 visual elements on screen at once; every animation must clarify or move the story.** Evidence: JH Media, Gavin Herman. Confidence: Opinion.
16. **Pattern-interrupt dosage:** short-form max 2; long relaxed video 1-2; long retention edit 3-4 big breaks (small visual changes are separate). Evidence: THE EDITOR GUY. Confidence: Opinion, low authority.
17. **Shot length proportional to information in the shot**; cut on motion; keep eyes on the same line in punch-ins. Evidence: Aidin Robbins, Design Success Lab. Confidence: Craft rule.
18. **Captions: continuous (no blank gaps), one line, inside the platform safe zone, below the face; word-by-word pop for young audiences, single line (~20 chars) for older ones.** OFFSTAGE's B2B audience is older, so single line. Evidence: Vlad Sateev. Confidence: Opinion.
19. **Front-load the best visuals and edits;** most viewers never reach the polished middle. Evidence: Luke Somerfield (went from ~40% to 60-70% at 0:30 over ~20-30 videos). Confidence: Creator-tested, small channel.
20. **One emotional question under the whole piece;** if the script feels messy, it has drifted from it. Evidence: Tim Runia. Confidence: Opinion.

## 4. Diagnosis checklist (ask of a draft to predict a mid-video drop and where)

1. Write the one question the video is answering. Does every segment serve it? Mark segments that do not: likely dip.
2. List beats every 60-90 s. Which stretches only add information without a new problem/decision/discovery/question? Predict a slope there.
3. Does any section end with its point fully closed and no forward nudge? Predict a dip right after it.
4. Is there a midpoint reset or twist at 40-60%? If not, expect the classic mid-video dip.
5. Label each segment's gear (reflective / observational / progression / tension / intensity). Two identical in a row? Predict a flat stretch ~20-30 s into the second.
6. Is any visual held more than ~15 s without a reason (static slide, single wide of two people talking)? Predict a slow bleed.
7. Do the b-roll and graphics show something new, or repeat the words? Is the emotional b-roll on the exact keyword?
8. Is there an on-camera exposition/background block longer than ~30 s? Move it to VO over b-roll or cut it.
9. Any repeated sentence, re-explanation or "as I said"? Cut.
10. Are emotional/important lines given a pause, or chopped? Is the info run cut tight?
11. Audio: echo, noise, music fighting voice, unsynced SFX, one music bed under all sections?
12. Captions: any gaps with no text, overlap with UI buttons, more than one line, style wrong for audience age?
13. On screen: more than 3 elements at once? Any animation that is only decoration?
14. Pattern interrupts: how many big breaks? More than 2 in a short or 4 in a long video feels choppy.
15. After the posted video has data: replay the 10 s before each dip and name the cause (slow stretch, repeat, confusing line, static visual, closed section). (Graph reading belongs to agent B's topic; here only the middle-dip link.)

## 5. Contradicts earlier rounds / open questions

Contradictions or tensions:
- "Cut every pause, rapid fire" (common in R2 short-form editing advice) versus Adam Ivy, JH Media and Gavin Herman: over-tight cutting kills emotion and can make videos boring. Our reading: tight cuts for info runs, pauses kept where meaning lands. The two do not fully cancel out, but an agent should not apply "remove all silence" blindly, especially to OFFSTAGE long-form interviews.
- "Pattern interrupt every few seconds" versus Daryn Strauss: visual interrupts without a change in meaning do not hold the middle. Visual cadence (rule 2) is necessary but not enough.
- Rhythm of change: Adam Ivy says every 30-45 s something big changes (location, energy, stakes), SilentScreenLab says visuals every 10-15 s. These are two layers (scene-level change vs shot-level change), not a contradiction.

Open questions:
- No source gave hard data (A/B or retention graph numbers) for a mid-video fix; nearly all middle-of-video evidence is opinion or demo. A real OFFSTAGE A/B (same episode, two cuts: one with a midpoint reset + segment caps, one without) would settle it.
- Best visual-change cadence for a two-person B2B podcast on YouTube long-form (multicam switches vs b-roll vs graphics) was not covered by any source I could read.
- Caption style for a 35-55 international B2B audience: only one source (single line for older viewers). Needs a test.
- Inside The Edit's framework is for narrative documentary; how much carries over to a talking interview is unverified.

## Counts

- Videos read and counted: 16 (6 full, 10 partial). Target was 50, minimum 25: NOT met.
- Opened but not counted: 9 (7 with no transcript loading, 2 with no teaching content).
- GOOD/BAD examples: 21 rows in this file; 21 appended to MASTER_examples.tsv (agent# 5).
- Reason for the shortfall: the shared Chrome was overloaded by parallel agents (repeated "too busy" errors), the extension disconnected twice, and YouTube's transcript panel often came up empty.
