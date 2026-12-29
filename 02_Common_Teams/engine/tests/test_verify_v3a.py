"""V3-A probes: the combined CPK covers IG+YT+FB; any change, a stale id, a mixed id list or one team refusing records nothing."""
from conftest import write_profile
from smm_core import cue

H = {"instagram": "11111111", "youtube": "22222222", "facebook": "33333333"}


class R:
    def __init__(self, out="", rc=0):
        self.stdout, self.stderr, self.returncode = out, "", rc


def _setup(tmp_path, monkeypatch, state):
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    write_profile(tmp_path / "accounts" / "a", approval_mode="pack",
                  platforms={"instagram": {"enabled": True}, "youtube": {"enabled": True}, "facebook": {"enabled": True}})
    calls = []

    def fake(p, module, args, extra_env=None, timeout=3600):
        sha = state.get(p.id, H[p.id])
        if module == "smm_core.approve" and "yes" in args:
            calls.append(("yes", p.id, args))
            return R("refused", 1) if state.get("refuse") == p.id else R("ok")
        if module == "smm_core.approve" and "undo" in args:
            calls.append(("undo", p.id, args))
            return R("undone")
        if "--pack" in args:
            return R(f"Pack PK-2027-01-05-{sha[:8]} (1 post(s), 2027-01-05).\n")
        if "show" in args:
            return R("", 1)
        return R(f"P-{H[p.id]}aaaa  post    item (2027-W01 2027-01-05 #1)  sha256:{sha}aaaa media:abcd1234  waiting\n")
    monkeypatch.setattr(cue, "_run", fake)
    return calls


def test_v3_cpk_any_team_change_refused(tmp_path, monkeypatch):
    for team in ("instagram", "youtube", "facebook"):
        state = {}
        calls = _setup(tmp_path, monkeypatch, state)
        cid = cue.combined_id(cue.combined_members("a"), "2027-01-05")
        state[team] = "99999999"                      # that team's post changed after the owner saw the list
        rc, out = cue.decide("a", "yes", cid)
        assert rc != 0 and not [c for c in calls if c[0] == "yes"], (team, out)


def test_v3_cpk_mixed_with_pack_id_or_no_refused(tmp_path, monkeypatch):
    calls = _setup(tmp_path, monkeypatch, {})
    cid = cue.combined_id(cue.combined_members("a"), "2027-01-05")
    assert cue.decide("a", "yes", cid, packs="PK-2027-01-05-11111111")[0] != 0
    assert cue.decide("a", "no", cid)[0] != 0
    assert cue.decide("a", "yes", cid[:-1] + ("0" if cid[-1] != "0" else "1"))[0] != 0
    assert not [c for c in calls if c[0] == "yes"]


def test_v3_cpk_one_team_refuses_all_undone(tmp_path, monkeypatch):
    state = {"refuse": "facebook"}
    calls = _setup(tmp_path, monkeypatch, state)
    cid = cue.combined_id(cue.combined_members("a"), "2027-01-05")
    rc, out = cue.decide("a", "yes", cid)
    yes = [c[1] for c in calls if c[0] == "yes"]
    undo = [c[1] for c in calls if c[0] == "undo"]
    assert rc != 0 and set(undo) == set(yes) - {"facebook"}, (yes, undo, out)
