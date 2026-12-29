# R2 - Cross-platform podcast repurposing, production quality and AI content workflows (2026)

> **D-27:** researched for the example account (OFFSTAGE: a B2B iGaming interview podcast, examples/accounts/offstage). Lines that apply a finding to OFFSTAGE are that account's example; for any other account read them as "the account in the profile" (accounts/<a>/config.json).


Research for OFFSTAGE (B2B iGaming interview podcast; YouTube, Instagram, Facebook, LinkedIn).
Date: 19 December 2026. Method: transcripts read in the owner's Chrome (Claude in Chrome, own tab, every video muted and paused on load), plus 2 written sources checked for loudness specs. All findings are paraphrased. "Vn mm:ss" = video number in the table + transcript timestamp.
Raw notes: /home/claude/research/round2/_R2_repurpose_notes.md

Counts: **28 videos read** (17 full, 11 partial: the substantive part or keyword passages of very long transcripts). About 190 titles scanned across 22 searches. No round 1 video was re-read. All IDs are in read_ids_round2.txt.

---

## 1. Videos read

| # | Title | Channel | Date | URL | Read | 1-line takeaway |
|---|---|---|---|---|---|---|
| 1 | How I Repurpose Podcasts as a Social Media Manager | Lauren McGee | 2026-12 (≈6 Dec) | https://www.youtube.com/watch?v=2584_Dmx5tY | full | Two listening passes (interest, then hooks). Shorts go out at release; cut 5-15 min clips later from comments and most-replayed parts. |
| 2 | I Fully Automated My Video Editing Using Claude Code | Nishant Chahar | 2026-10-06 | https://www.youtube.com/watch?v=X1M61eZtYL8 | full | Editing as a chain of small Claude skills, ending in a "review gate" where a model checks the render frame by frame. |
| 3 | How to Shoot a Podcast in 2026 - Complete Production Course | Portalgun Studios | 2026-08-20 | https://www.youtube.com/watch?v=tRqr3uO49Aw | full | Order: set → cameras → lights → mics. Background lights first. Backup audio on a separate device. Live-switch with an ATEM so the file is 90% done when you stop recording. |
| 4 | 5 Interview Techniques That Will Transform Your Podcast | Podcasting with Hiwi G | 2025-05-08 | https://www.youtube.com/watch?v=devdnWQCQd4 | full | Ask about specific moments; ask how/why, not what; 8-10 core questions per hour; simplify jargon; let silence work. |
| 5 | How You Can Build a Content System Without a Team | Denz Creates | 2026-05-05 | https://www.youtube.com/watch?v=U3h5vyUE_Fs | partial | Batch 2 videos every other week to keep a 1-week buffer. Theme days. One planning tool, checked weekly. |
| 6 | Stop Asking ChatGPT to Double-Check. Ask for This Instead | Dylan Davis | 2026-12-09 | https://www.youtube.com/watch?v=l-Tl8Ck3UdI | full | Ask AI up front for output a named reviewer can check in 2-5 minutes, with sources and an "unsure about" list. |
| 7 | ChatGPT & Claude Slop Is Flooding Work. Stop Accepting It | Dylan Davis | 2026-11-26 | https://www.youtube.com/watch?v=GybI_imqHqQ | full | Put 3 lines on top of every AI-assisted handoff: what I need, what I checked, what I'm unsure of. If the AI makes the same mistake twice, fix the skill. |
| 8 | The New King of Podcasts (Raj Shamani) | Colin and Samir | 2026-11-18 | https://www.youtube.com/watch?v=seWlwD8-5hg | partial | Repackage a touring guest's usual talking points for your own audience. Treat each episode as a "movie launch". Sell clips and shorts channels as separate sponsor inventory. |
| 9 | Sound Engineer's Guide to Better Podcast Audio (15-Minute Free Fix) | Goblineering | 2026-12-15 | https://www.youtube.com/watch?v=59rQhtAQVgw | full | Record with the meter around -18; EQ to match a reference show; compress 4:1; limiter last; -14 LUFS for YouTube, -16 for audio podcasts; save a preset per voice. |
| 10 | Diary Of A CEO - Podcast Audit | Kaleb (Impulsive co-owner) | 2026-10-14 | https://www.youtube.com/watch?v=HCS_LjQa3-k | full | Make 2-3 versions of the strongest moment and test them as IG Trial Reels. Bio has one link to the latest episode. Pin the best clips. Intro under 75 s. |
| 11 | The Exact Claude Project Setup For YouTube Script Writing | George Blackman | 2026-05-15 | https://www.youtube.com/watch?v=y2EN4rp2Zmk | full | Five context documents. Build the style guide from at most 5 of your best scripts; more makes it vaguer. |
| 12 | How to Script Your B2B Podcast So Every Episode Produces Viral Clips | Pipe Dream (B2B Better) | 2026-03-24 | https://www.youtube.com/watch?v=D7UIMHbsO44 | full | Plan the soundbites before recording. Ask the guest to redo a rambling answer in 45 s. |
| 13 | The 6-Step Framework That Turns Podcasts Into Pipeline | Pipe Dream (B2B Better) | 2026-01-28 | https://www.youtube.com/watch?v=332XgYVNo6c | full | A show blueprint signed off by everyone who has a say. Producing (editorial) is different from production (editing). Don't make 100 assets that move nothing. |
| 14 | Amy Woods: Smarter B2B Content Repurposing, AI & Podcast Strategy | B2B Podcast Review | 2026-11-12 | https://www.youtube.com/watch?v=sMYwT6E9chM | partial | Repurposing means new angles for each platform, not the same slices. AI auto-crop showed a vase instead of the speakers. AI often makes work slower. |
| 15 | How to Scale Your Podcast Without Burnout | Alesia Galati w/ Jackie Hayes | 2025-12-25 | https://www.youtube.com/watch?v=6cJsWoIUeJw | partial | Seasons, a backlog of recordings, an auto-created checklist per episode, and SOPs with screenshots. |
| 16 | Shoot Like a Pro: Vertical Video for Social Media | B&H Photo Video | 2026-02-06 | https://www.youtube.com/watch?v=PasXPQDgmTM | full | Open-gate or 9:16 frame guides. Keep faces away from the right and bottom UI zones. Very polished vertical video can read as an ad. |
| 17 | Social Media Management Client Workflow (step-by-step) | Ellen Mackenzie | 2026-02-14 | https://www.youtube.com/watch?v=iDBxY9140KE | partial | One calendar with an owner per item, preview links for approval, and fixed approval windows of 1-3 days. |
| 18 | How to Set Up a Social Media Approval Workflow for Your Team | Later (official) | 2026-06-15 | https://www.youtube.com/watch?v=Tm6AAa_oWxc | full | Draft → pending → comment or approve on the post itself → locked. Feedback stays with the content. |
| 19 | Best Podcast Lighting Setup Budget to Pro + Exact Placement | PSS Creative Media | 2025-12-14 | https://www.youtube.com/watch?v=JeNr4_3S23A | partial | Match every light's colour temperature, lamps included. Two-host pro setup: a gridded parabolic key each plus one lantern fill. |
| 20 | How Riverside Works for Guests, in Under 4 Minutes | Riverside (official) | 2026-08-26 | https://www.youtube.com/watch?v=wksIowf0WgI | full | Guests record locally and must keep the upload tab open until it finishes. Usable as a ready-made guest tech brief. |
| 21 | Behind the Scenes of My Interview Research Process | Joseph Noel Walker | 2025-01-24 | https://www.youtube.com/watch?v=QTI69kKeaC4 | partial | Ask an expert for a time-boxed syllabus. Keep one long-running question file per wish-list guest. Organise it 1-2 days before recording. Avoid "define X" questions. |
| 22 | I Automated My Entire Content System With Claude Code | AI Foundations (Blotato-sponsored) | 2026-08-06 | https://www.youtube.com/watch?v=hC00Qdhfjww | partial | Do one good manual run, then have Claude write instruction files from it. Add never-again rules to the voice file. |
| 23 | How to Prepare for a Podcast Interview (As A Host) | Joe at Claricast | 2025-02-11 | https://www.youtube.com/watch?v=KGSEsUaBxWo | full | A one-page guest primer, the 3 Rs before recording (rapport, reframe, reassure), a thank-you within 24 h, and paying to boost the guest's own post. |
| 24 | Live Event Podcast Booth (Gloss Genius x MVP) | Miami Video Productions | 2026-10-28 | https://www.youtube.com/watch?v=oR5AQo3UAag | full | Nothing new. Useful as a sample of a 6-minute booth interview built on a fixed set of questions. |
| 25 | Is Descript Worth It: Honest REVIEW | Just Ask Jon | 2026-11-23 | https://www.youtube.com/watch?v=W2OMCCgKgVY | full | AI transcription gets names and accents wrong, and auto filler removal leaves awkward cuts. Plans meter media hours and AI credits separately. |
| 26 | Humanizing B2B Content on LinkedIn in the Age of AI | Why I Social | 2026-07-15 | https://www.youtube.com/watch?v=AkmVk9BepQg | full | Use AI to learn the domain and simplify jargon, never for final copy. Mostly confirms round 1. |
| 27 | Why Creators Burn Out (and How to Fix It) | MoreMozi (Hormozi) | 2026-03-09 | https://www.youtube.com/watch?v=81lZi32cE-o | partial | Short form builds awareness, not influence. Its main job is to send people to long form. |
| 28 | Generate Content for 9 Socials on Autopilot with Claude Code | Nate Herk | 2026-03-17 | https://www.youtube.com/watch?v=4Zaoo0YbYaw | partial | Build repurposing as a skill. Never auto-publish: drafts go to a folder and are approved per platform. The skill records the fixes from each run. |

Bias note: videos 18, 20 and 25 are vendor or affiliate content; 22 and 28 are scheduler-sponsored. Their tool claims are sponsored; their process advice matches the independent sources.

Written sources (loudness check): Fora Soft "LUFS targets per platform 2026" (published 5 Jun 2026, rechecked Nov 2026) https://www.forasoft.com/learn/audio-for-video/articles-audio/lufs-targets-per-platform-2026 ; Podnews "LUFS and LKFS FAQ for podcasters" (updated 9 Oct 2026) https://podnews.net/article/lufs-lkfs-for-podcasters

---

## 2. NEW findings vs round 1

### A. Release order and what to adapt per platform

1. **Cut long clips late, Shorts early.** Shorts and Reels go out on release day to announce the episode. The 5-15 min YouTube clips wait until comments and YouTube's "most replayed" curve show which parts people rewatch. Evidence: V1 3:13-4:18. Confidence: Opinion (SMM with podcast clients). Team: YouTube clip editor and scheduler. Rule: *Long clips are published no earlier than day 4 after the episode, and each must cite a comment or a most-replayed peak as its reason.*
2. **Test variants of the best moment before it goes to the main feed.** Make 2-3 versions of the strongest 30-second moment, each with a different hook line, opening frame, caption or pacing. Publish them as Instagram Trial Reels (shown to non-followers), and give the winner the main-feed slot. Suggested volume for a big show is ~7 clips per guest; DOAC does ~5. Evidence: V10 7:24-9:36. Confidence: Creator-tested (Impulsive co-owner; no numbers given). Team: Instagram. Rule: *For each episode, ≥2 Trial Reel variants of the top moment; the winner is posted to the main feed within 72 h.*
3. **Instagram profile for a podcast.** One link straight to the latest episode, no link hub. No schedule line in the bio. Pin the 3 clips that brought the most follows, not an origin story. Evidence: V10 9:36-10:36. Confidence: Creator-tested (Impulsive). Team: Instagram. Rule: *Bio link = latest episode; pinned posts = top 3 clips by follows, reviewed monthly.*
4. **Repurpose with new angles, not identical slices.** The most common mistake is posting the same cut on every platform. Each platform gets its own angle or story. Repurposing can also run short → long (several posts combined into a carousel, article or episode). Evidence: V14 10:46-12:57. Confidence: Opinion (Content 10x agency, 9 years). Team: all. Rule: *No two platforms get the same caption and first line for the same clip.*
5. **Fewer assets, chosen by where the buyer is.** The "one episode → 100 assets" idea creates redundant pieces that move nothing. Map segments to buyer stages and send each one where the buyer researches. For a targeted B2B list, use sales outreach rather than ads: the team pastes clips into prospecting messages. Plan distribution in monthly sprints. Evidence: V13 8:29-9:34. Confidence: Opinion (B2B podcast agency). Team: CUE and LinkedIn. Rule: *Every asset in the plan names its audience stage and channel; anything without both is cut.*
6. **Treat every episode as a launch, and sell the clips.** Raj Shamani (India's largest podcast) feeds every BTS piece to fan pages, clipping channels and creators. He reports ~1.6B monthly views on clips posted by other accounts. Clips and Shorts channels have their own pre-rolls and end-rolls, sold to sponsors who can't afford the main show, and logo end-cards on Reels are a separate product. Evidence: V8 ~19:59-22:06, ~1:10:00, 1:14:03-1:16:11. Confidence: Creator-tested (self-reported numbers). Team: CUE (sponsor packaging) and Instagram/YouTube. Rule: *The OFFSTAGE sponsor deck lists clip end-card and Shorts sponsorship as separate line items.*
7. **Repackage a touring guest for your own audience.** A guest on a media tour repeats the same ~10 points on every show. Asking the questions every other host asks underperforms. Choose depth or breadth per guest, and re-frame their core promise for your audience (e.g. a negative word turned positive). Evidence: V8 3:10-6:18. Confidence: Creator-tested (17M-view episode). Team: research/producer agent. Rule: *Before a well-known guest, list their 3 most-repeated talking points from recent shows and write the OFFSTAGE-specific angle that differs.*
8. **Spotify and Apple barely help discovery for new shows; vertical clips do.** Brands with almost no followers still get thousands of organic views on Shorts, TikTok and IG clips. Evidence: V12 3:01-4:05, V13 8:29. Confidence: Opinion (agency). Team: CUE. Rule: *Report growth from vertical clips separately from audio-platform downloads.*
9. **Short form's job is to send people to long form.** Short clips build awareness, not influence. Influence comes from proof, likeness, and advice that worked for the viewer, which needs long form. Evidence: V27 5:13-9:22. Confidence: Opinion. Team: YouTube and Instagram. Rule: *Every Short or Reel carries a pointer to the full episode (related-video link on YouTube, CTA or pinned comment on IG).* (Confirms the round 1 funnel and adds the reason.)

### B. Guest preparation and clip-able moments

10. **Plan the soundbites before recording.** Decide which 3-5 soundbites the episode needs, script the questions that should produce them, and brief host and guest. If a planned answer rambles, ask for it again ("you said that in 3 minutes; can you give it in 45 seconds?"), on the spot or at the end. Evidence: V12 4:05-6:10. Confidence: Opinion (B2B podcast agency). Team: producer agent and Harsh as host. Rule: *Each run sheet marks 3-5 "clip targets". In the last 5 minutes of recording, the host asks for a short redo of any target that came out long.*
11. **Have a producer role in the room.** Production is editing and design. Producing is editorial: someone in the session holds host and guest to the episode's message. Evidence: V13 6:24-7:27. Confidence: Opinion. Team: CUE. Rule: *Each recording has a named producer (person or a live checklist) who ticks off the clip targets and the key message.*
12. **Ask question types that produce stories.** Ask about specific moments ("what went through your mind when the regulator said no?") rather than vague challenges. Ask how/why rather than what. Avoid yes/no. Prepare 8-10 core questions per hour and follow a tangent only if it serves the episode's point, with a bridge line to come back. Simplify jargon for the listener ("generous host"). Ask, then stay quiet. Evidence: V4 2:07-12:43; V23 2:10-3:15. Confidence: Opinion (producer with major-show credits). Team: research/producer agent. Rule: *Question drafts are checked for: ≥5 "specific moment" questions, 0 yes/no questions, and every term (PSP, KYC, B2C licence) given a plain-English follow-up.*
13. **Don't open with "how did you get here".** It produces long, unfocused answers and listeners leave. Open with the most valuable or intriguing question and save the backstory for later. Evidence: V23 3:15-4:18. Confidence: Opinion. Team: producer agent. Rule: *Question 1 is never a backstory question.*
14. **Avoid "what does X mean to you" questions.** Definition questions create no new knowledge. Abstract concepts need a real-world example. Flip a question ("what would have to be true for X to fail?") to make it sharper. Evidence: V21 1:13:56, 1:39:43. Confidence: Opinion. Team: producer agent. Rule: *No definition questions; every abstract question asks for a named example.*
15. **Research method that scales down.** For a technical topic, ask a domain expert which chapters or topics matter given a time limit. Use an LLM for quick definitions before bothering people. Keep one running file of questions per wish-list guest, built over months, and do most of the organising 1-2 days before recording. Evidence: V21 4:21-7:29, 1:03:01-1:07:22. Confidence: Opinion (very high-prep host). Team: research agent. Rule: *Each wish-list guest has a file; the research brief is ready by T-2 days.*
16. **One-page guest primer.** Contents: thanks; time slot and how to reschedule; audio and video will be published; headphones required (stops echo); webcam, mic, quiet room; length and "it's edited, relax"; who will be on the call; example questions; after the interview (release date, please share). Remote guests also get the 4-minute Riverside guest video: no account needed, Chrome, keep the upload tab open until it finishes. Ask big guests for a press pack (past interviews, headshot, bio, topics they won't discuss). A green flag in a guest: they share episodes they appear on. Evidence: V23 0:00-7:30; V20 0:00-3:08. Confidence: Opinion / Official (Riverside). Team: guest-ops agent. Rule: *Primer and tech note sent at booking; their receipt is logged on the episode checklist.*
17. **The 3 Rs right before recording.** Rapport (small talk), reframe (length, focus, off-limits topics), reassure (not live, fumbles get edited, they can skip a question). Relaxed guests share things they haven't said on other shows. Evidence: V23 9:35-11:38. Confidence: Opinion. Team: Harsh (host checklist).
18. **After the recording.** Within 24 h: a thank-you and an estimated release date, plus optionally a release form granting distribution rights. Offer to fund a boost of the guest's own post with the clip (their audience overlaps yours), which can beat generic ads. Evidence: V23 11:38-14:45. Confidence: Opinion. Team: guest-ops and CUE (budget). Rule: *Thank-you and release form go out by T+1 day; the boost option goes to the guest only after legal and compliance checks (see Open questions).*

### C. Production quality (new beyond round 1's checklist)

19. **Set-up order: set → cameras → lights → mics, framing the wide shot first.** Placing cameras first means you light what the lens sees and keep stands out of frame. The wide shot shows the whole set and any lights in frame. Evidence: V3 6:29-9:36. Confidence: Creator-tested (full-time podcast videographer). Team: studio checklist.
20. **Seating and furniture.** For two people, seat them at about 45° in a triangle toward the wide camera, neither parallel nor in full profile, which avoids neck strain over 60-90 min. Use a small coffee table set slightly forward so people sit close (closeness shows on camera) with legroom. Remove any prop that leaves no gap when taken away. Evidence: V3 2:12-6:29. Confidence: Creator-tested.
21. **Light the background first.** Tubes hung facing down, plus tubes on the floor facing up onto the backdrop; these double as hair lights if people sit far enough from the background. Then the key: one large soft source overhead in the centre (it mimics room light), or two softboxes crossed at about 45°. Evidence: V3 17:03-21:15. Confidence: Creator-tested. Alternative pro two-host setup: a COB light with a gridded parabolic softbox as each person's key (keeps the background dark and the look intimate), plus one lantern softbox between them as shared fill (V19 13:47-16:55). Match every source to one colour temperature, including practical lamps (5600K bulbs exist) (V19 4:22-5:23). Ring lights are beginner-only: flat light, a ring reflected in the eyes, bad with glasses (V19 1:08-3:21).
22. **Mic stands and isolation.** Avoid tall boom arms that rise above people's heads; they pull attention. Use low stands, or flat table arms with vibration isolation, because table knocks travel into the mic. Mount dynamic mics slightly off-axis to the side of the mouth to soften harsh S sounds. Run cables down the stand, behind the couch and under the rug. Evidence: V3 22:16-28:41. Confidence: Creator-tested.
23. **Backup audio on a different device.** Use overhead shotgun mics (out of the wide shot) recording to a second recorder. The source lost a whole Rodecaster recording in a power cut. Remote guests should also record a local backup (Audacity or GarageBand) besides Riverside. Evidence: V3 29:45-30:46; V23 9:35. Confidence: Creator-tested. Rule: *No session starts without a second recording device armed.*
24. **Live switching to cut editing time.** An ATEM Mini Pro ISO switches cameras live (input 1 = left close-up, 2 = wide, 3 = right close-up, so it's easy by touch). A Rodecaster live mix (EQ, compression, de-ess, riding faders) feeds the ATEM. The program file is about 90% finished when you stop. ISO files plus a DaVinci project keep the cuts editable, and 4K/log camera originals can be swapped in later. AI auto-cut (AutoPod) is the alternative but needs offloading cards, syncing and importing. Evidence: V3 31:52-43:33. Confidence: Creator-tested. Team: studio. Fits event-floor recording where turnaround matters.
25. **Audio chain with numbers.** Record with the input meter around -18 dBFS (clean on almost any interface; hotter adds noise). Dynamic mic about a thumb's width from the mouth, angled. Match EQ to a reference show using a free spectrum analyser (e.g. cut 500/800 Hz, add ~1.8 kHz for clarity). Compress 4:1: either only catching the loudest words (natural), or 3-5 dB of gain reduction on full-volume words (broadcast; Raj Shamani's show is heavily squashed with a fast attack). De-ess at 4-6 kHz only if needed. Put a limiter at the end of the master. Dip music 800-1600 Hz so speech cuts through. Save a preset per voice and mic: 15 minutes the first time, about 2 after. Evidence: V9 3:10-21:10. Confidence: Creator-tested (20-year sound engineer, demo: a $7 toy mic with the chain beat an unprocessed RE20).
26. **Loudness targets, checked against written sources.**
    - YouTube: -14 LUFS integrated, -1 dBTP. Not published by YouTube; observed: loud uploads are turned down, never up (Fora Soft 2026; V9 17:55-19:01).
    - Spotify: -14 LUFS, -1 dBTP (-2 dBTP if louder than -14). Officially published by Spotify (Fora Soft, rechecked 5 Nov 2026).
    - Apple Podcasts: -16 LUFS ±1, ≤ -1 dBTP, mono about 3 LU quieter. Officially published by Apple (Fora Soft; Podnews).
    - Instagram, Facebook (Meta) and TikTok: **no official target.** Meta normalises adaptively (xHE-AAC). Treat ~-14 LUFS / -1 dBTP as a safe working target, not a spec (Fora Soft).
    - LinkedIn: no source found.
    Confidence: Official for Spotify and Apple; data/observed for YouTube; estimate for Meta. Team: editor. Rule: *Video deliverables (YT, IG, FB, LinkedIn) at -14 LUFS / -1 dBTP; audio RSS master at -16 LUFS / -1 dBTP; the QA agent reads the loudness meter value into the checklist.*
27. **Vertical framing.** If the camera can shoot open gate, use it to pull 9:16 from 16:9 without a heavy crop; otherwise turn on 9:16 frame guides. Keep faces and key text out of the right edge and bottom, where the platform UI sits. Frame 1-2 people per vertical shot. Very polished vertical footage can look like an ad in a fast scroll. Evidence: V16 1:01-5:11. Confidence: Opinion (B&H). Known AI failure: an auto-reframe of a 2-person 16:9 shot centred on the table vase, so the Short had voices but no faces (V14 16:08-17:13). Rule: *Every 9:16 export is checked by eye (or by a frame-check agent) for the speaking face in frame for ≥90% of the clip.*
28. **Show what is being talked about.** Use B-roll, the document or study on screen, and visuals for old stories, without overdoing it. Keep the episode intro under 75 s, since the click has already been won. Evidence: V10 6:21-7:24, 11:40. Confidence: Creator-tested. (Round 1 said cold open 30-60 s; this sets an upper limit.)

### D. AI tools and Claude workflows (what works, what goes wrong)

29. **Editing as a chain of small skills, with a review gate.** Nishant Chahar's chain: asset planning (transcribe, plus a "watch" skill that samples frames) → rough cut (silences and fumbles) → cut audit → "take geometry" (find face and hand coordinates so text never covers a face) → B-roll select from an indexed library → captions → sound → render → review gate (a model watches the render and checks placement). Ask for a contact sheet of frames before rendering, because it is cheap to check. Early versions had bad zooms, weak motion graphics and visible frame-change glitches; adding more narrow skills fixed them. Tools used: Remotion, HeyGen Hyperframes, an unofficial DaVinci Resolve MCP. Evidence: V2 2:06-12:47. Confidence: Creator-tested (claims 2 h vs 1-1.5 days for a human editor). Team: editing agents. Rule: *Every automated edit ends with a frame-level QA step and a contact sheet before final render.*
30. **Learn a style from a reference video.** Sample the reference at about 2 fps, add its transcript, and have Claude write a reference-style .md (e.g. 31% full-face shots, 45% faceless canvas). That file becomes a reusable skill. Evidence: V2 10:39-11:42. Confidence: Creator-tested. Team: editing agents (build an OFFSTAGE house-style skill from 3-5 benchmark clips).
31. **Five context documents beat clever prompts.** (1) An anti-slop list of banned AI phrases and structures, (2) structure principles for the format, (3) a process/job description in the project instructions, (4) a style guide built from **at most 5** of your best-performing scripts or transcripts (more averages the patterns out and makes the guide vaguer), (5) an audience avatar built through guided questions. Evidence: V11 1:04-7:25. Confidence: Creator-tested (scriptwriter, 3 months building a tool). Team: all writing agents. Rule: *Voice/style files for each OFFSTAGE platform are built from the top 5 performers, not the whole archive.*
32. **Freeze the process after one good run.** After a successful manual run, ask Claude to extract the process into instruction files (image prompts, style rules) so the next run needs no re-prompting. When output uses a pattern you hate, write a never-again rule into the voice file. Generate A/B/C variants and let a second review agent pick. Evidence: V22 ~33:00-55:28; V28 ~10:00-12:46 (the skill logged its own fixes: YouTube blocked by web fetch, so it found another route; image too big for the scheduler API, so it resized). Confidence: Creator-tested (sponsored). Team: CUE. Rule: *Every skill has a "lessons" section updated after each run; a repeated error is fixed in the skill, not in the output (also V7 13:28).*
33. **Never auto-publish.** Write drafts to a drafts/ folder, one per platform (copy plus visuals). The owner approves platform by platform, and the publish step must pick up any manual edits. Evidence: V28 5:14-7:22. Confidence: Creator-tested. Matches the owner's standing rule. Team: all. Rule: *Publishing needs a recorded per-platform approval; the publish step re-reads the draft file.*
34. **Make AI output checkable, not "double-checked".** Name who checks it and give a time limit: "the reviewer is Harsh; make it checkable in 3 minutes; list at the top the 3 things to check first, where they are, and anything you're unsure of". For reports: sources with the exact sentence or number, and for each number whether it was copied or calculated (with the maths). For decks: which 2-3 slides to check and why. Evidence: V6 3:10-7:20. Confidence: Opinion with cited studies. The source quotes an Anthropic internal study (some teams would need 35-43 h/week just to read AI output) and a Harvard study (heavy-AI orgs made ~30% more but it didn't ship); both unverified secondary citations. Team: every agent that hands work to Harsh. Rule: *Every agent output to Harsh starts with "check these 3 things / sources / unsure about".*
35. **Three lines on top of every AI-assisted handoff.** What I need from you / what I've already checked / what I'm unsure about. Use time limits rather than length limits ("readable in 2 minutes") and "tell me what you left out". For anything with a point of view, start with "here's what I think and why; tell me where it's weak; wait for my reply before drafting". The sender owns the review burden they put on others. Evidence: V7 3:03-11:21. Confidence: Opinion (consultant, 6 client cases). Team: CUE (handoff format between agents and to Harsh). Rule: *Inter-agent and agent-to-owner handoffs use the 3-line header.*
36. **Known AI failure modes for podcast teams.**
    - Transcription and captions mishear unusual names, accents and multiple speakers. iGaming names (operators, regulators, people) are high-risk (V25 10:36).
    - Auto filler-word removal leaves awkward cuts (V25).
    - AI clip pickers pull moments from a conversation with no plan; plan the clips at scripting (V12 4:05).
    - Auto-reframe loses the speaker (V14).
    - AI summaries and NotebookLM-style audio invent claims; one host needed an "accuracy doc" of forbidden or incorrect statements, iterated about 20 times (V14 19:18-20:20).
    - The "King Midas problem": staff used AI to speed things up and made the work slower and worse (V14 18:16-19:18).
    - Vendors meter AI separately from editing hours: Descript in 2026 has media hours and AI credits as separate limits (V25 9:32).
    Rules: *A glossary file of iGaming names and terms feeds caption correction, and a caption QA pass checks every proper noun against it; summaries and quote cards must quote a timestamp in the transcript.*
37. **Use AI to learn the domain, not to write the final copy.** It helps the team understand a technical field and simplify jargon. Evidence: V26 2:04-3:08. Confidence: Opinion.

### E. Content ops and burnout

38. **A show blueprint before episode 1.** What, who, why and how, signed off by everyone with a say (for OFFSTAGE: Harsh, any sponsor or partner, compliance). It prevents late feedback that derails production. Evidence: V13 3:11. Confidence: Opinion. Team: CUE. Rule: *The blueprint document exists and is approved before agents plan episodes.*
39. **Approvals live on the content, with fixed windows.** Draft → pending (the reviewer is notified and sees media, caption, platform and time) → comment on the post or approve → locked on the calendar, with status visible to everyone. No Drive-folder ping-pong. Approval windows are fixed (the approver has 1-3 days); one workflow for everyone, varying only cadence (weekly or biweekly). Evidence: V18 0:00-1:06; V17 13:50-15:54. Confidence: Official (Later product) / Opinion. Team: CUE. Rule: *Each draft has status (draft/pending/approved/scheduled/live), an owner and an approval deadline; anything missing its window moves to the next slot rather than being rushed.*
40. **An episode checklist created automatically for every episode.** Subtasks: guest thank-you, tell the guest the go-live date, create the asset folder, show-notes template in the task, email templates. SOPs with screenshots so an editor or intern can be replaced without re-training calls. Evidence: V15 14:04-17:09. Confidence: Opinion (ops strategist). Team: CUE. Rule: *New episode → checklist created from the template; no manual "remembering".*
41. **Build a buffer.** Batch-record so there is always ≥1 week of finished content in the bank; never record today to publish tomorrow. Plan the calendar 2-4 weeks ahead, with each item's CTA decided before it is written. Theme days (launch, record, edit, business, review). Be present for the first ~2 h after a launch to reply. Evidence: V5 3:06-5:11; V15 6:24. Confidence: Creator-tested (solo full-time creator). Team: CUE and Harsh. Rule: *Recorded-but-unreleased episodes ≥2 at all times (event recordings count).*
42. **Seasons instead of an endless weekly grind.** For example ~10 episodes, or 5 months on and 1 off. Listeners notice a burnt-out host, so it is better to lose some to a break than to visible fatigue. Keep audience touchpoints during breaks (recaps, a "season 2 is coming" teaser). Evidence: V15 2:07-9:41. Confidence: Opinion. Burnout sign: running out of topics and drifting into reacting to the news, which the host doesn't enjoy (V27 0:00). Change the format then, not the pace. Team: CUE. Rule: *Plan OFFSTAGE in seasons aligned to the event calendar (ICE, SBC, SiGMA), with a planned 3-4 week break between them.*
43. **Delegate the hated task first, and only after measuring.** Time-track a few episodes and hand off the bottleneck you dislike (often editing). Keep what you enjoy. Hire for results, not titles. Failed delegation usually means the owner didn't know what to hand off. Evidence: V15 19:16-23:30. Confidence: Opinion. Team: CUE (which steps go to agents first).

---

## 3. Confirms round 1 (short)
- Shorts must stand alone and need no earlier context (V1 2:09; round 1 A4 §4).
- Wide shot always rolling as the safety shot; cameras at seated eye level; avoid over-the-shoulder hand overlap (V3 9:36-15:59; round 1 V12).
- Dynamic mics; one per person; -14 LUFS / -1 dBTP for YouTube (V9, V3; round 1 V13).
- Cold open / teaser that opens loops rather than summarising (V10 4:13-6:21).
- Guests chosen for story and expertise, not fame (V10 3:13).
- Guest promo kit and guests sharing clips (V23 12:39).
- LinkedIn: ~150 characters before "see more"; human, conversational copy (V26).
- One scheduler for cross-posting (V1 6:31).
- AI clip finder plus a human check (V25 7:27, V14).

## 4. Contradicts round 1 (with evidence)
1. **"One episode should become 20-30 assets" (round 1 A4 V1).** B2B Better (V13 8:29) and Content 10x (V14 13:00-14:02) say volume without intent creates redundant noise; pick fewer assets, mapped to buyer stage and channel. *Resolution:* keep the round 1 numbers as a ceiling, not a target; every asset must name its stage and channel.
2. **Round 1 release-week plan puts long CLIP #1 on day 3 (Thursday).** V1 3:13-4:18 says wait for comments and most-replayed data. *Resolution:* day 3 is too early for a new channel with little data; move long clips to the week after release, chosen from data, and keep Shorts on days 0-6.
3. **Recording level: round 1 said peaks around -12 to -6 dBFS.** V9 3:10 says aim for the meter around -18 and record quieter. These measure different things (average/nominal vs peak), but agents need one number. *Resolution:* average around -18 dBFS, peaks no higher than -6 dBFS.
4. **Round 1 key lighting "from the shadow side, cross key".** V3 20:10 prefers one overhead soft key (looks like normal room light) and V19 recommends a gridded parabolic key per person. Not wrong, but round 1 presented one method as the method. *Resolution:* the studio checklist offers cross key or overhead key; test both on camera.
5. **Round 1 Instagram/Reels loudness was implied to be the same spec as YouTube.** Meta publishes no LUFS target (Fora Soft 2026). -14 LUFS is a working target there, not an official spec.

## 5. Open questions
1. **Paid boosts of a guest's post** (V23) involving an iGaming operator's employee could count as gambling advertising in India (PROGA 2025), Brazil and EU markets. Needs a legal check before use.
2. **Release forms:** does OFFSTAGE need a standard guest release (distribution rights, clip use by sponsors, use of the guest's employer logo)? Ask a lawyer when the India legal opinion from round 1 is obtained.
3. **LinkedIn loudness:** no source found; use -14 LUFS until tested.
4. **Trial Reels for podcast clips:** is there any data on whether Trial Reel winners keep their advantage on the main feed? (V10 gives the method, not numbers.)
5. **Live switching (ATEM) vs post-production AI cut** for OFFSTAGE's event-floor format: what is the real turnaround time for a 20-30 min booth episode? Needs a trial at the next event.
6. **Clipping networks** (V8): third-party clip accounts posting OFFSTAGE clips raises brand-safety and compliance control questions for gambling content. Allow it or not?
7. **The Anthropic and Harvard figures** quoted in V6 are unverified secondary citations; don't reuse them in OFFSTAGE content without finding the primary source.

---

## 6. Production checklist (new items only; use with round 1 A4 §6)

**Booking (T-14 to T-7)**
- [ ] Guest fit checked: one past podcast appearance listened to; does the guest share episodes they appear on? (V23)
- [ ] Press pack requested: bio, headshot, past interviews, topics they won't discuss (V23)
- [ ] One-page primer sent (time slot, rescheduling, published audio and video, headphones, quiet room, length, example questions, after-interview steps) plus the Riverside guest video if remote (V23, V20)
- [ ] Wish-list guest file updated; their 3 most-repeated talking points listed, with the OFFSTAGE angle that differs (V8, V21)

**Research and run sheet (by T-2)**
- [ ] 8-10 core questions; ≥5 "specific moment" questions; 0 yes/no; Q1 is not backstory; no definition questions (V4, V23, V21)
- [ ] 3-5 clip targets marked on the run sheet, with the question meant to produce each (V12)
- [ ] Jargon list with plain-English follow-ups (V4)
- [ ] 15-20 evergreen backup questions available (V23)
- [ ] Glossary of names and terms updated for caption QA (V25)

**Studio set-up (order matters)**
- [ ] Set → cameras (frame the wide first) → background lights → key/fill → mics (V3)
- [ ] Seats at ~45° toward the wide camera; small table slightly forward; clutter test done (V3)
- [ ] All lights, practical lamps included, at one colour temperature (V19)
- [ ] Low mic stands or isolated flat arms; dynamic mics slightly off-axis; cables hidden (V3, V9)
- [ ] Input meter averaging around -18 dBFS, peaks below -6 (V9)
- [ ] Backup audio armed on a second device (overhead shotguns); remote guest local backup (V3, V23)
- [ ] 9:16 frame guides on, or open gate; faces clear of the right and bottom UI zones (V16)
- [ ] If live switching: ATEM inputs 1 = left close-up, 2 = wide, 3 = right close-up; Rodecaster mix to ATEM; ISO recording on (V3)

**Recording**
- [ ] 3 Rs: rapport, reframe (length, focus, off-limits), reassure (V23)
- [ ] Producer ticks clip targets; last 5 min: short redo of any target answer that ran long (V12, V13)
- [ ] Ask the question, then wait (V4)

**Post-production QA**
- [ ] Episode intro under 75 s (V10)
- [ ] Audio chain applied from the saved preset: EQ → comp 4:1 → de-ess if needed → limiter; music dipped 800-1600 Hz (V9)
- [ ] Loudness measured and logged: video -14 LUFS / -1 dBTP; audio RSS -16 LUFS / -1 dBTP (V9, Fora Soft)
- [ ] Captions: every proper noun checked against the glossary (V25)
- [ ] Filler-word removal reviewed by ear for awkward cuts (V25)
- [ ] 9:16 crops checked: speaking face in frame ≥90% of the time (V14)
- [ ] Automated edits: contact sheet reviewed before final render; review-gate result logged (V2)
- [ ] Every AI-made summary or quote card carries a transcript timestamp (V14)

**Ops**
- [ ] Episode checklist created automatically from the template (V15)
- [ ] Each draft has an owner, a status and an approval deadline (V17, V18)
- [ ] Thank-you, release date and release form sent within 24 h (V23)
- [ ] ≥2 recorded-but-unreleased episodes in the bank (V5, V15)

---

## 7. One episode, four platforms: release plan

Assumes a weekly OFFSTAGE episode released Tuesday (T0) and ≥2 episodes already in the bank. Fewer, deliberate assets: each one names its audience stage and channel (V13). Long clips are chosen from data, not guessed (V1). Nothing is published without Harsh's per-platform approval (V28; owner rule).

**Before recording (T-14 → T-1)**
- Producer agent: guest file, repackaged angle, run sheet with 3-5 clip targets, primer sent.
- CUE: approval deadlines set on the calendar. Drafts for T0 are due to Harsh by T-2, and his approval window closes at T-1 noon (V17).

**After recording (T-7 → T-1)**
- Editor: master edit plus loudness QA. Clip editor: cuts the planned clip targets first, then looks for others.
- Instagram: 2-3 Trial Reel variants of the top moment (different hook, first frame, caption) go out as Trial Reels from T-3 so a winner is known by T0 (V10).
- Caption QA against the glossary; every 9:16 crop checked.

| Day | YouTube | Instagram | LinkedIn | Facebook |
|---|---|---|---|---|
| T-1 (Mon) | Community post teaser (poll on the episode's question) | Story teaser (sticker countdown) | Harsh: text teaser with the guest's best line; guest gets the promo kit | Page post: square quote card (repurposed from the IG carousel cover) |
| **T0 (Tue)** | **Full episode** (intro under 75 s, chapters, Collab with guest's company, related-video link from Short #1) + Short #1 (a clip target) | **Trial Reel winner on main feed** (pointer to full episode) | Harsh: native 1-2 min clip (square or vertical, captions), YouTube link in first comment; guest reposts | Reel of the same moment with a different caption and first line (V14) |
| T+1 (Wed) | Short #2 | Carousel: stills with expressions, one quote on slide 1, payoff later, CTA last slide (V1) | Guest posts their own clip from the kit (offer a boost only after legal check, see Open questions) | Text post that opens a discussion with one question from the episode |
| T+2 (Thu) | Short #3 | Reel #2 (second clip target) | Carousel/document of 5 takeaways (a different angle from IG) | Reel #2 |
| T+3 (Fri) | Analyse: comments + most-replayed peaks → pick long clips | Story: poll on the hot take | Harsh comments on industry posts with the episode insight (no link) | — |
| T+4 to T+6 | Shorts #4-5 | Reel #3 or a Trial Reel test of a new moment | Sales/outreach: clip pasted into targeted outreach where relevant (ABM use, V13) | Reel #3 |
| T+7 to T+10 | **Long clips #1-2 (6-15 min)**, chosen from data, in topic playlists, end screen to the full episode | Pin update if a clip beat the top 3 for follows (V10) | Newsletter/article: the episode's argument written out (short → long, V14) | Long clip as native FB video in a 4:5 frame (round 1 F3 rule) |
| T+14 | Community post with poll result → feeds the next title | Monthly: recap Reel of 4 episodes (short → long) | Monthly roundup post | Monthly recap |

What changes per platform (keep the moment, change the angle):
- **YouTube:** full episode + long clips (search/suggested), Shorts as the funnel. Title promises the business outcome.
- **Instagram:** best 30-60 s moments; test Trial Reel variants first; carousels from stills; bio link to the latest episode only.
- **LinkedIn:** Harsh's voice, professional; a specific number or claim in the first ~150 characters; clips used by sales; written takeaways.
- **Facebook:** the same moment re-captioned for a broader audience; questions in text posts; long clips in a 4:5 frame.

Loudness for all four video platforms: -14 LUFS / -1 dBTP. Audio feed (Spotify/Apple): -16 LUFS / -1 dBTP (Apple official; Spotify officially -14, and -16 stays within its normalisation).

Burnout guard: if the bank drops below 2 episodes, CUE switches the next week to "lite mode" (episode + 2 Shorts + 1 Reel + 1 LinkedIn post) instead of skipping, and the plan follows seasons with breaks between event cycles (V15, V5).
