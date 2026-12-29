"""PLATFORM_NAME team package: platform-only hooks (platform.json "hooks"). Shared code is smm_core (D-27).

Like 04_YouTube/src/yt: PKG_jobs (the jobs hook: NEEDS, secrets, owner to-dos and questions, dry-run fixtures); add
post_check (the post-pack checker), media_spec, api, community and postiz_settings when the platform needs them, and
name each in platform.json "hooks".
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

__version__ = "0.0.0"
PLATFORM_ID = "PLATFORM_ID"
PREFIX = "PX"
