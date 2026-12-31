"""Time-bomb check (round 9, C T9-1): run every suite with the wall clock shifted N days ahead (default 0, 7, 30, 400),
so a test that compares fixed fixture dates with the real clock fails HERE, before the calendar reaches it.

    python3 02_Common_Teams/engine/tests/timeshift/run_shifted.py            # 0 7 30 400
    python3 02_Common_Teams/engine/tests/timeshift/run_shifted.py 30 400
    python3 02_Common_Teams/engine/tests/timeshift/run_shifted.py --suite=06_LinkedIn 7

It builds a private venv in a temp folder (--system-site-packages: nothing is downloaded), puts tshift_hook.py and a
.pth file that loads it into that venv only, and runs the five suites in parallel per shift, each in its own HOME.
The shift is passed in SMM_SHIFT_DAYS and also written to <venv>/smm_shift_days (round 10, C10-1), so a child process
that a test starts with a cleaned environment from the venv's python is shifted as well; the venv's bin comes first on
PATH. The hook exists only in that temporary venv: product code and real installs never see a shift.
Exit 0 only when every suite passes at every shift. Nothing is written into the repository."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
SUITES = ["02_Common_Teams/engine", "03_Instagram", "04_YouTube", "05_Facebook", "06_LinkedIn"]


def venv(tmp: Path) -> Path:
    v = tmp / "venv"
    subprocess.run([sys.executable, "-m", "venv", "--system-site-packages", "--without-pip", str(v)], check=True)
    py = v / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    site = Path(subprocess.run([str(py), "-c", "import sysconfig; print(sysconfig.get_paths()['purelib'])"],
                               capture_output=True, text=True, check=True).stdout.strip())
    site.mkdir(parents=True, exist_ok=True)
    shutil.copy2(Path(__file__).with_name("tshift_hook.py"), site / "smm_tshift_hook.py")
    (site / "zz_smm_tshift.pth").write_text("import smm_tshift_hook\n", encoding="utf-8")
    return py


def main(argv: list[str]) -> int:
    only = [a.split("=", 1)[1] for a in argv if a.startswith("--suite=")]       # e.g. --suite=06_LinkedIn
    argv = [a for a in argv if not a.startswith("--suite=")]
    shifts = [int(x) for x in argv] or [0, 7, 30, 400]
    suites = [s for s in SUITES if not only or s in only]
    bad = 0
    with tempfile.TemporaryDirectory(prefix="smm_tshift_") as t:
        tmp = Path(t)
        py = venv(tmp)
        for d in shifts:
            (py.parent.parent / "smm_shift_days").write_text(str(d), encoding="utf-8")   # C10-1: cleaned-env children too
            procs = []
            for s in suites:
                home = Path(tempfile.mkdtemp(prefix=f"home{d}_", dir=tmp))
                env = {k: v for k, v in os.environ.items() if k not in ("SMM_NOW",)}
                env.update(HOME=str(home), SMM_SHIFT_DAYS=str(d),
                           PATH=os.pathsep.join([str(py.parent), env.get("PATH", "")]))   # 'python3' is the venv's
                log = tmp / f"s{d}_{Path(s).name}.log"
                procs.append((s, log, subprocess.Popen([str(py), "-m", "pytest", "-q", "-p", "no:cacheprovider", "-rf"],
                                                       cwd=REPO / s, env=env, stdout=log.open("w"), stderr=subprocess.STDOUT)))
            for s, log, p in procs:
                rc = p.wait()
                lines = log.read_text(errors="replace").splitlines()
                fails = [ln for ln in lines if ln.startswith(("FAILED", "ERROR"))]
                print(f"+{d} days  {s}: rc={rc}  {lines[-1] if lines else ''}")
                for ln in fails[:20]:
                    print("    " + ln)
                bad += rc != 0
    print("TIME-SHIFT CHECK:", "PASS" if not bad else f"FAIL ({bad} suite runs)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
