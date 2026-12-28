# Niche pack: default (generic)

Used when the account's profile has no `niche_pack`, or names one that does not exist. It adds no niche rule: the
platform rules (CONSTITUTION, PLAYBOOK, PLATFORM_FACTS) and the account's own "Words we never use" in PROFILE.md apply.

To add a niche: copy this folder to `02_Common_Teams/niche_packs/<id>/`, fill `pack.json` (same keys) and `RULES.md`,
then set `niche_pack: <id>` in the account profile (`python3 -m smm.onboard --account <a>`). Checkers read the active
pack (`smm_core.niche`); nothing in code names a niche.
