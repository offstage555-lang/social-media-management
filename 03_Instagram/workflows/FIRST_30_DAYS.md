# First 30 Days on a New Account

Most teams fail here: they start posting before they know the account, then call random results "wins". This plan stops that.

## Days 1–3: foundations
1. CUE completes onboarding; PROFILE.md has every field marked required (see `accounts/_template/PROFILE.md`, copied by `smm.runner start`). No work starts before that (CLAUDE.md Start).
2. Owner connects data access (the meta-graph login in `python3 install.py <account>`, INSTALL_GUIDE.md section 5). Without API access nothing is collected: IG-09 is Python (`tools/ig_collect.py`) and cannot read screenshots; CUE asks for the token.
3. IG-09 collects the last 90 days (or all posts if fewer) to build baselines per format.
4. IG-07 audits the last 20 posts and the profile (name field keyword, bio, link, highlights, grid).
5. IG-06 picks 5–8 competitors with the owner (direct, aspirational, adjacent) and logs their last 30 days.

## Days 4–7: diagnosis
6. IG-10 to IG-17 write first reports, each marked "baseline period".
7. IG-18 sets the realistic goal path with the owner's targets; challenges targets that the data says are impossible (C10).
8. IG-19 drafts pillars (3–5), IG-20 the unique angle, both approved by the owner.

## Weeks 2–4: test on purpose
9. Each week tests one variable at a time (hook type, format, length, posting time), written as a test in the calendar with a success measure.
10. Trial Reels for hook tests where the owner agrees, only from 200 followers (F13). Below that, tests run on normal posts.
11. No "winners" until a format has 10 posts (METRICS_DICTIONARY §5). For a single-variable test (hook, time), the rule in LEARNING_AND_REFRESH §2 applies: 3+ posts per side and a median gain of 25-30% that repeats.

## Day 30: review
12. IG-18 writes the 30-day review: what worked, what failed, what is still unknown, and the plan for month 2. IG-00 sends it to CUE (main manager).

If the account already exists and reach is falling (or it is under ~200 followers), run `SMALL_ACCOUNT_RESET_30_DAYS.md` first: diagnosis, clean-up, weekly rhythm and targets.
