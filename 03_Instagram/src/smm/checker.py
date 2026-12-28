"""Moved to the common engine (D-27): 02_Common_Teams/engine/smm_core/checker.py.

This shim keeps `from smm import checker` and `python3 -m smm.checker` working for every platform team: both give the one
engine module (the same object, so tests and tools that patch it patch the engine)."""
import sys as _sys

if __name__ == "__main__":
    import runpy as _runpy
    _runpy.run_module("smm_core.checker", run_name="__main__", alter_sys=True)
else:
    import importlib as _il
    _sys.modules[__name__] = _il.import_module("smm_core.checker")
