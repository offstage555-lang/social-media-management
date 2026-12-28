# Post Lifecycle and Quality Gates

Every post moves through these stages. A gate is a check that must pass before the next stage. Failing a gate sends the post back one stage with written reasons.

| Stage | Owner | Gate to pass before moving on |
|---|---|---|
| BRIEFED | IG-00 | Brief has: pillar, topic, angle (IG-20), audience question or trend it answers (source), format, length, hook source, CTA goal, deadline |
| SCRIPTED | IG-22 | Hook ≤ 3 s and ≤ 12 words; main payoff after 30% of the length and before the last 2-3 s (RR-68); loop line or one ask, never both (RR-72); one idea; on-screen text with keyword in first 2 s; every claim sourced; counter-point listed |
| DRAFT REVIEWED | Auditor (IG-07) | DIAGNOSIS Part A passed and a PREDICTED GOOD/MIXED verdict in `checks/IG_draft_review_<date>_<slug>.md`; planned-topic claims confirmed from the transcript; the IG Manager re-checks (RR-146) |
| EDITED / DESIGNED | Owner's clip model (D-21) / IG-23–25 | Safe zones respected (no text under the reel UI); captions burned in for sound-off viewing; brand kit used; readable on a phone at arm's length; original (F3) |
| CAPTIONED | IG-26 | First line says what the post is and why to watch/read; voice matches PROFILE.md; one CTA that fits the goal (send, save, comment, follow); no link in the caption or comments, the episode is named and the bio link points to it (RR-75, F25) |
| SEO DONE | IG-27 | Main keyword in caption line 1–2 and on-screen text; ≤ 5 exact-fit hashtags checked live (F4); custom alt text for images; location if relevant; tags only for people in the content with permission |
| CHECKED | IG-07 + `smm.checker` | Brand QA PASS, policy PASS (originality, restricted goods, music rights, disclosure labels), facts PASS, legal PASS if regulated |
| APPROVED | Owner in chat via CUE (`smm.approve`, D-17) | Ledger row in `board/approvals.csv` for this exact file and media version (C1); valid 48 h |
| SCHEDULED | IG-29 | Time from IG-28; Postiz slot free (16 account time slots per day, D-23); Instagram's own 24-hour publishing limit OK; final file hash/version matches the approved one; labels set (paid partnership, AI) |
| LIVE | IG-29 | Publish confirmed with post ID and link in the publish log |
| REVIEWED | IG-10/IG-13/IG-14 | S72 and S7 results vs baseline in `analysis/` files, tagged with the slug, with one lesson or "no lesson yet" |

## Things that are always checked (small details that decide reach)

1. Reel cover readable as a grid thumbnail (IG-24) and the first frame is not a black or blank frame.
2. No watermark from another app (originality and quality).
3. Sound-off viewing works: burned-in captions.
4. Text not hidden by the like/comment buttons or the caption area.
5. Loop: the last second leads back into the first where the format allows.
6. Carousel: slide 1 makes a promise, the last slide asks for a save or send; every slide readable alone.
7. The caption's first line is not cut mid-sentence by "…more".
8. Link in bio or story link is live and leads to the right page before the post goes out.
9. Collab invites are sent and accepted before publish time when a collab is planned.
10. Trial Reel or normal reel is decided and written in the brief and the publish log.
