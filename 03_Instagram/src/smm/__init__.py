"""The Instagram team's Python package (platform plug-in, D-27).

Instagram-only code lives here: community (comments and DMs), graph (Meta Graph API), media_spec. Everything shared by
all platforms moved to the common engine `smm_core` (02_Common_Teams/engine/smm_core); the other `smm.<module>` files
are thin shims to it, so `python3 -m smm.runner ...` and `from smm import approval` keep working. AI agents are defined
in agents/ (installed into .claude/agents/).
"""
import os as _os
import sys as _sys

_ENGINE = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), _os.pardir, _os.pardir, _os.pardir, "02_Common_Teams", "engine")
_ENGINE = _os.path.normpath(_ENGINE)
try:
    import smm_core as _core  # noqa: F401  (installed with pip install -e 02_Common_Teams/engine)
except ImportError:
    if _ENGINE not in _sys.path:
        _sys.path.insert(0, _ENGINE)

__version__ = "0.13.0"
