"""Shim so `python3 -m smm_core.<module>` (sleep_guard, setup_tools, install, ...) works from 03_Instagram/ in a fresh
clone (no pip install, any python3), as INSTALL_GUIDE.md and 02_Common_Teams/DEPLOY_TODO.md say. The real package is
02_Common_Teams/engine/smm_core/; this folder only points Python there. Do not add modules here."""
import os as _os

_src = _os.path.normpath(_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), _os.pardir, "02_Common_Teams", "engine", "smm_core"))
__path__ = [_src]
__file__ = _os.path.join(_src, "__init__.py")
with open(__file__, encoding="utf-8") as _f:
    exec(compile(_f.read(), __file__, "exec"))
