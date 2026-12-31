"""Test-only clock shift (round 9, C T9-1): with SMM_SHIFT_DAYS set, every Python process started from the private venv
that run_shifted.py builds sees the wall clock N days later: time.time/time_ns/localtime/gmtime/ctime/strftime,
datetime.now/utcnow/today, date.today, and file times (os.stat/lstat/utime) so files made during the run look made
"now". Never installed into the real environment; never imported by product code."""
import os
import sys


def _from_file() -> str:
    """Round 10 (C10-1): a child a test starts with a cleaned environment (no SMM_SHIFT_DAYS) still runs from this
    private venv, so it reads the shift run_shifted.py wrote for this shift into the venv itself."""
    try:
        with open(os.path.join(sys.prefix, "smm_shift_days"), encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return ""


_days = os.environ.get("SMM_SHIFT_DAYS", "") or _from_file()
if _days:
    import datetime as _d
    import time as _t

    _OFF = float(_days) * 86400
    _rt, _rtn, _lt, _gt, _ct, _sf = _t.time, _t.time_ns, _t.localtime, _t.gmtime, _t.ctime, _t.strftime
    _t.time = lambda: _rt() + _OFF
    _t.time_ns = lambda: _rtn() + int(_OFF * 1_000_000_000)
    _t.localtime = lambda s=None: _lt(_t.time() if s is None else s)
    _t.gmtime = lambda s=None: _gt(_t.time() if s is None else s)
    _t.ctime = lambda s=None: _ct(_t.time() if s is None else s)
    _t.strftime = lambda f, tt=None: _sf(f, _lt(_t.time()) if tt is None else tt)
    _RDT, _RD, _DELTA = _d.datetime, _d.date, _d.timedelta(seconds=_OFF)

    class _Meta(type):
        def __instancecheck__(cls, o):
            return isinstance(o, cls.__bases__[0])

        def __subclasscheck__(cls, c):
            return issubclass(c, cls.__bases__[0])

    class datetime(_RDT, metaclass=_Meta):
        @classmethod
        def now(cls, tz=None):
            return _RDT.now(tz) + _DELTA

        @classmethod
        def utcnow(cls):
            return _RDT.utcnow() + _DELTA

        @classmethod
        def today(cls):
            return _RDT.today() + _DELTA

    class date(_RD, metaclass=_Meta):
        @classmethod
        def today(cls):
            return (_RDT.now() + _DELTA).date()

    _d.datetime, _d.date = datetime, date
    _st, _lst, _ut = os.stat, os.lstat, os.utime
    _NS = int(_OFF * 1e9)

    def _shift(st):
        try:
            v = list(st)
            v[7], v[8], v[9] = int(v[7] + _OFF), int(v[8] + _OFF), int(v[9] + _OFF)
            return os.stat_result(v, {"st_atime": st.st_atime + _OFF, "st_mtime": st.st_mtime + _OFF,
                                      "st_ctime": st.st_ctime + _OFF, "st_atime_ns": st.st_atime_ns + _NS,
                                      "st_mtime_ns": st.st_mtime_ns + _NS, "st_ctime_ns": st.st_ctime_ns + _NS,
                                      "st_blksize": getattr(st, "st_blksize", 0), "st_blocks": getattr(st, "st_blocks", 0),
                                      "st_rdev": getattr(st, "st_rdev", 0)})
        except Exception:
            return st

    def stat(*a, **k):
        return _shift(_st(*a, **k))

    def lstat(*a, **k):
        return _shift(_lst(*a, **k))

    def utime(path, times=None, *a, ns=None, **k):
        if ns is not None:
            return _ut(path, *a, ns=(ns[0] - _NS, ns[1] - _NS), **k)
        if times is not None:
            times = (times[0] - _OFF, times[1] - _OFF)
        return _ut(path, times, *a, **k)

    os.stat, os.lstat, os.utime = stat, lstat, utime
