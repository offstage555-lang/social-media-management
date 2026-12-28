"""smm_core: the common engine every platform team uses (D-27). No AI and no account facts in here.

Runner core (hourly tick, sandbox, AI-run budget), queue, registry, approval ledger, publisher and the one Postiz
sender, setup_tools / install, host and scheduler adapters, fileio, skill finder, cloud mode, the checker framework,
account profiles, niche packs, onboarding and CUE's cross-platform views. A platform team (03_Instagram, later
04_YouTube ...) plugs in through its `platform.json` (smm_core.platforms); everything account-specific comes from the
account profile (smm_core.profile) and the Input Master sheet.
"""

__version__ = "0.13.0"
