# Account profile: <account name>

The machine-readable facts (brand, hosts and their name keywords/hashtags, niche pack, audience regions, language, timezone, posting window, the LinkedIn lead profile, Page and id, senders, cadence, episode link, guest permission, approval mode, competitors) live in `accounts/<account>/config.json`, asked once by `python3 -m smm.onboard --account <account>` (D-27). This file holds the rest for the agents and is shared by every platform team (another team may have made it first: then add the LinkedIn lines below). Fields marked (R) are required; onboarding answers in config.json count.

## Basics
- LinkedIn company Page name (R):
- What the company does, in one line (R):
- What we never talk about:

## Audience
- Who they are (role, industry, country) (R):
- Their top 3 problems:

## Goal
- 90-day goal (one number: views, followers, leads or messages) (R):

## Voice
- 3 words for the tone:
- Words we never use:

## Competitors (R: at least 3 peer voices or Pages on LinkedIn; names also in config.json competitors.linkedin)
| Handle | Why we watch them |
| --- | --- |
|  |  |

## Community (used by the comments agent)
- FAQ (question -> short answer, one per line):
- Spam rules (what we flag; hiding or reporting is the owner's on LinkedIn):
- What counts as a lead (who, what they ask for):

## LinkedIn
- Lead profile: config.json platforms.linkedin.lead_profile (host or page)
- Company Page id (numbers): config.json platforms.linkedin.page_id
- Senders: config.json platforms.linkedin.sender (host: postiz or api), page_sender (postiz, api or hand), polls (api or hand)
- Cadence: config.json platforms.linkedin.posts_per_week (default host 3 then 4, Page 3; LD-02), host_time / page_time
- Who approves HOST posts: config.json platforms.linkedin.host_approves (owner or host; LD-03)
- Newsletter: config.json platforms.linkedin.newsletter (on: every 2 weeks, published by hand; LD-07), newsletter_name
- The host's point of view (a few lines the writer may quote; LP-14):
- Clips and covers come from the owner's own model (D-21) into Drive `INPUT/02_EDITED/linkedin` (4:5).
