# Account profile: <account name>

The machine-readable facts (brand, hosts and their name keywords/hashtags, niche pack, audience regions, language, timezone, posting window, channel, episode link, guest permission, approval mode, competitors) live in `accounts/<account>/config.json`, asked once by `python3 -m smm.onboard --account <account>` (D-27). This file holds the rest for the agents and is shared by every platform team (the Instagram team may have made it first: then add the YouTube lines below). Fields marked (R) are required; onboarding answers in config.json count.

## Basics
- YouTube channel name (R):
- YouTube handle:
- What the company does, in one line (R):
- What we never talk about:

## Audience
- Who they are (role, industry, country) (R):
- Their top 3 problems:

## Goal
- 90-day goal (one number: watch hours, subscribers, leads or guest requests) (R):

## Voice
- 3 words for the tone:
- Words we never use:

## Competitors (R: at least 3 YouTube channels; channel ids UC... in config.json competitors.youtube)
| Handle | Why we watch them |
| --- | --- |
|  |  |

## YouTube
- Show format (e.g. 1-hour guest interviews, weekly):
- Fixed weekly slot for long videos (also config.json platforms.youtube.long_slot, e.g. "Tue 18:30"):
- Sender: postiz (default, D-20) or api (config.json platforms.youtube.sender; the owner's decision)
- Playlists (name -> id) in config.json platforms.youtube.playlists
- Recording setup (cameras, mics, room): the host prep sheet uses it
- Clips and the long cut are made by the owner's own model (D-21); edited files arrive in Drive `INPUT/02_EDITED/youtube`.
