"""Shim so `python3 -m smm.<module>` works from 03_Instagram/ in a fresh clone (no pip install, no PYTHONPATH).

The real package is src/smm/ (what `pip install -e .` installs). This folder only points Python there, so both ways
load the same code. Do not add modules here.
"""
import os as _os

_src = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "src", "smm")
__path__ = [_src]
__file__ = _os.path.join(_src, "__init__.py")
with open(__file__, encoding="utf-8") as _f:
    exec(compile(_f.read(), __file__, "exec"))
