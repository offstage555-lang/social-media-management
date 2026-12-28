"""Common engine module (D-27): 02_Common_Teams/engine/smm_core/platforms.py. This shim keeps `from smm import platforms` and
`python3 -m smm.platforms` working (the same module object)."""
import sys as _sys

if __name__ == "__main__":
    import runpy as _runpy
    _runpy.run_module("smm_core.platforms", run_name="__main__", alter_sys=True)
else:
    import importlib as _il
    _sys.modules[__name__] = _il.import_module("smm_core.platforms")
