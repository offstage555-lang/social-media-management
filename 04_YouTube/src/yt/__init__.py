"""The YouTube team's Python package (platform plug-in of the common engine smm_core, D-27).

YouTube-only code lives here: post_check (the upload-pack checker), media_spec (video, Short and thumbnail limits),
api (YouTube Data API v3 client with the quota ledger; owner OAuth only), postiz_settings (the Postiz YouTube
provider's settings), guest (guest intake: the LinkedIn URL is an identifier only), yt_jobs (NEEDS, secrets, dry-run
fixtures), community (comment drafts; no sender: replies are posted by the owner in YouTube Studio).

Everything shared lives in smm_core (02_Common_Teams/engine): the platform prefix in approval file names, the post_check
and postiz_settings hooks in the checker, publisher and Postiz sender (docs/SHARED_CHANGES.md, applied 29 Dec 2026).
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
PLATFORM_ID = "youtube"
PREFIX = "YT"
