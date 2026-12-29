"""The Facebook team's Python package (platform plug-in of the common engine smm_core, D-27; decision D-34).

Facebook-only code lives here: post_check (the post-pack checker: caption line 1, search phrase, host-name keywords,
no engagement bait, hashtag cap, link allowance), media_spec (Reels 3-90 s, stories 60 s, 4:5 cards, long video),
ramp (the posts-a-day ramp, FD-01), api (Meta Graph API client for one Page; Page token only), community (comments and
Messenger: collect, check, send only approved replies inside Meta's windows), postiz_settings (the Postiz Facebook
provider's settings), collab (Collab invites only after the guest's permission), fb_jobs (NEEDS, secrets, owner to-dos
and questions, dry-run fixtures).

Everything shared lives in smm_core (02_Common_Teams/engine). Nothing about one user is in here: account facts come
from the ACTIVE profile (accounts/<a>/config.json + PROFILE.md).
"""
import os as _os
import sys as _sys

_ENGINE = _os.path.normpath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), _os.pardir, _os.pardir, _os.pardir,
                                          "02_Common_Teams", "engine"))
try:
    import smm_core as _core  # noqa: F401
except ImportError:
    if _ENGINE not in _sys.path:
        _sys.path.insert(0, _ENGINE)

__version__ = "0.1.0"
PLATFORM_ID = "facebook"
PREFIX = "FB"
