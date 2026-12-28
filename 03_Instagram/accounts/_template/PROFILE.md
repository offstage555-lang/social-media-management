# Account profile: <account name>

Copy this folder to `accounts/<account>/` and fill it in. The machine-readable facts (brand, hosts and their name keywords/hashtags, niche pack, audience regions, language, timezone, posting window, handles, episode link, guest permission, approval mode) live in `accounts/<account>/config.json`, asked once by `python3 -m smm.onboard --account <account>` (D-27); this file holds the rest for the agents. That folder is ignored by git, so real details never become public. Fields marked (R) are required before the first run: write the answer after the colon. The runner also checks that the Competitors table has at least 3 handles.

## Basics
- Instagram handle (R):
- Account type, Business or Creator (R):
- What the company does, in one line (R):
- What we never talk about:

## Audience
- Who they are (role, industry, country) (R):
- Their top 3 problems:
- Language (main; others when a guest speaks them): from config.json `language` / `other_languages` (onboarding)
- Time zone of most of the audience:

## Goal
- 90-day goal (one number, e.g. 1,000 followers or 30 leads) (R):
- Why the account exists (leads, brand, guests):

## Voice
- 3 words for the tone:
- Words we never use:
- 2 posts we love (ours or others'), with links and one line each:

## Competitors (R: at least 3 Business/Creator accounts)
| Handle | Why we watch them |
| --- | --- |
|  |  |

## Content
- Episode schedule (how often, which day):
- Running series idea ("Day X of …"):
- Clips are cut by the owner's clip model (D-21); edited media arrive in Drive `INPUT/02_EDITED`.
- What makes us different from the competitors (one line):
- Event and launch dates this quarter (date, what):
- Guests' Instagram handles go in each episode's notes (for Collab posts).

## Community (used by the comments and DMs agents)
- FAQ (question -> short answer, one per line):
- Spam rules (what we hide or ignore; hiding is not built yet, the agent only flags):
- What counts as a lead (who, what they ask for):

## Niche law
- Regulated industry? Yes / No
- Rules (e.g. iGaming: 18+, no bonus codes, no win promises):
- Regulators and licence notes (country, body, what they require):
