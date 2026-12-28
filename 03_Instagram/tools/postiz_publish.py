#!/usr/bin/env python3
"""Moved to the common engine (D-27): 02_Common_Teams/engine/smm_core/postiz_publish.py (every platform's only
Postiz sender). This file keeps `python3 03_Instagram/tools/postiz_publish.py ...` and `import postiz_publish` working."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "02_Common_Teams" / "engine"))
if __name__ == "__main__":
    import runpy
    runpy.run_module("smm_core.postiz_publish", run_name="__main__", alter_sys=True)
else:
    import importlib
    sys.modules[__name__] = importlib.import_module("smm_core.postiz_publish")
