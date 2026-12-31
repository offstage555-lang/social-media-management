"""Shim so `python3 -m smm.<module>` also works from the repo root in a fresh clone (no pip install, no PYTHONPATH,
any python3), as 01_Main_Manager/CLAUDE.md and INSTALL_GUIDE.md say. The real package is 03_Instagram/src/smm/;
this folder only points Python there (the same code either way). Do not add modules here."""
import os as _os

_src = _os.path.normpath(_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "03_Instagram", "src", "smm"))
__path__ = [_src]
__file__ = _os.path.join(_src, "__init__.py")
with open(__file__, encoding="utf-8") as _f:
    exec(compile(_f.read(), __file__, "exec"))
