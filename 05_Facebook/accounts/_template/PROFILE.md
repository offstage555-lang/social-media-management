# Account profile: <account name>

The machine-readable facts (brand, hosts and their name keywords/hashtags, niche pack, audience regions, language, timezone, posting window, Page name and id, sender, ramp, episode link, guest permission, approval mode, competitors) live in `accounts/<account>/config.json`, asked once by `python3 -m smm.onboard --account <account>` (D-27). This file holds the rest for the agents and is shared by every platform team (another team may have made it first: then add the Facebook lines below). Fields marked (R) are required; onboarding answers in config.json count.

## Basics
- Facebook Page name (R):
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

## Competitors (R: at least 3 Facebook Pages; names or ids also in config.json competitors.facebook)
| Handle | Why we watch them |
| --- | --- |
|  |  |

## Community (used by the comments and Messenger agent)
- FAQ (question -> short answer, one per line):
- Spam rules (what we flag to hide; hiding is the owner's in Meta Business Suite):
- What counts as a lead (who, what they ask for):

## Facebook
- Page id: config.json platforms.facebook.page_id (numbers only)
- Sender: postiz (default, D-20) or api (config.json platforms.facebook.sender; the owner's decision, FD-07)
- Regions for the slot test: config.json platforms.facebook.regions
- Ramp: config.json platforms.facebook.ramp (on: 3 / 6 / up to posts_per_day, FD-01)
- Groups the owner posts in by hand (no API):
- Clips, the full episode and covers come from the owner's own model (D-21) into Drive `INPUT/02_EDITED/facebook`.
