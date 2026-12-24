#!/usr/bin/env python3
"""
input_master.py  v1.1  (Main Manager kit)

The Main Manager's link to the INPUT MASTER SHEET.  Every owner input goes through here, so it
lands in one organised place: the sheet plus the INPUT folder in Drive.

  pull                      read the whole sheet once, save a local cache, print a short summary
  add      --title --why [--url | --file PATH | --text] [--type --category --use-for]
  strategy --topic --decision [--details --reason --by]     (old value goes to Strategy Log)
  brief    --field --answer [--section --by]
  ask      --question [--why]                               (logs an open question)
  answer   --qid --answer [--saved-to]
  competitor --handle [--link --why --notes]        (fixed list; never removed automatically)
  source   --source --link --what                   (fixed list of places to find ideas)
  propose  --link --what --how --why [--creator --platform --found-in --format]
                                                     (an idea for the owner; waits as Pending)
  decide   --id IDEA-000n --status Approved|Changes asked|Rejected [--comment]
                                                     (owner's answer; Approved -> References)
  mark     --id [--status --notes --use-for]
  rule     --area --rule --why [--replaces C-nn]        (owner's rule as a new Rulebook clause)
  sync                                                       (run the folder <-> sheet sync now)
  launch                                                     (v2.0: if LET'S BEGIN is ticked, start the team in the chosen mode)
  activity --who --what [--status]                           (v2.0: one line on the Live Activity tab)
  init                                                       (one time: create and register the token)

Settings live in accounts/<account>/.env :
  INPUT_SHEET_URL   = web app URL of the "Input Master Sync" script (ends in /exec)
  INPUT_SHEET_TOKEN = written by "init"; never print it, never paste it in chat
Uses only the Python standard library (3.9+).
"""
import argparse, base64, json, mimetypes, os, secrets, sys, urllib.parse, urllib.request
from pathlib import Path

MAX_MB = 35


def find_root(start=None):
    r = Path(start or os.environ.get("HIVE_ROOT") or os.getcwd()).resolve()
    for p in [r, *r.parents]:
        if (p / "accounts").is_dir():
            return p
    sys.exit("input_master: project root not found (no accounts/ folder). Use --root.")


def env_path(root, acct):
    return Path(root) / "accounts" / acct / ".env"


def read_env(p):
    env = {}
    try:
        for line in Path(p).read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    except FileNotFoundError:
        pass
    return env


def write_env_key(p, key, value):
    p = Path(p)
    lines = p.read_text(encoding="utf-8").splitlines() if p.exists() else []
    lines = [l for l in lines if not l.strip().startswith(key + "=")]
    lines.append(f"{key}={value}")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    try:
        os.chmod(p, 0o600)
    except OSError:
        pass


def call(url, payload=None, params=None, timeout=60):
    """POST json (or GET with params). Apps Script answers POST with a redirect; urllib follows it as GET."""
    if params is not None:
        req = urllib.request.Request(url + "?" + urllib.parse.urlencode(params))
    else:
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"),
                                     headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read().decode("utf-8", "replace")
    except Exception as e:  # network down, 5xx
        return {"ok": False, "error": f"network: {e}"}
    try:
        return json.loads(body)
    except ValueError:
        return {"ok": False, "error": "not json (is the web app deployed with access 'Anyone'?)", "body": body[:200]}


class Client:
    def __init__(self, root, acct):
        self.root, self.acct = Path(root), acct
        self.envp = env_path(root, acct)
        env = read_env(self.envp)
        self.url = os.environ.get("INPUT_SHEET_URL") or env.get("INPUT_SHEET_URL", "")
        self.token = os.environ.get("INPUT_SHEET_TOKEN") or env.get("INPUT_SHEET_TOKEN", "")
        self.cache = self.root / "accounts" / acct / "cache" / "input_master.json"

    def need(self, token=True):
        if not self.url:
            sys.exit("INPUT_SHEET_URL missing in accounts/%s/.env (deploy the Input Master Sync web app first)." % self.acct)
        if token and not self.token:
            sys.exit("INPUT_SHEET_TOKEN missing. Run: input_master.py init")

    def post(self, action, **kw):
        self.need()
        kw = {k: v for k, v in kw.items() if v is not None}
        res = call(self.url, dict(kw, action=action, token=self.token))
        if not res.get("ok"):
            sys.exit(f"input_master {action} failed: {res.get('error')}")
        return res.get("result")


def summary(d):
    brief = d.get("Account Brief", [])
    filled = [r for r in brief if str(r.get("Your answer", "")).strip()]
    strat = [r for r in d.get("Strategy", []) if str(r.get("Current decision", "")).strip()]
    inputs = d.get("All Inputs", [])
    new = [r for r in inputs if str(r.get("Status", "")) == "New"]
    open_q = [r for r in d.get("AI Questions", []) if str(r.get("Status", "")) == "Open"]
    print(f"Input Master read at {d.get('read_at')}")
    rules = [r for r in d.get("Rulebook", []) if str(r.get("Status", "")) == "Active"]
    print(f"  Rulebook      : {len(rules)} active clauses (read them all before acting)")
    print(f"  Account Brief : {len(filled)}/{len(brief)} fields filled")
    print(f"  Strategy      : {len(strat)} decisions set")
    for r in strat:
        print(f"    - {r.get('Topic')}: {r.get('Current decision')}")
    print(f"  Inputs        : {len(inputs)} total, {len(new)} new (not yet read by AI)")
    for r in new[:15]:
        print(f"    - {r.get('Input ID')} [{r.get('Type')}] {r.get('Title') or r.get('Drive file or URL')}")
    pend = [r for r in d.get("Idea Proposals", []) if str(r.get("Status", "")) in ("Pending", "Changes asked")]
    print(f"  Ideas waiting : {len(pend)}")
    for r in pend[:10]:
        print(f"    - {r.get('Idea ID')} [{r.get('Status')}] {r.get('What it is')}  comment: {r.get('Owner comment', '')}")
    print(f"  References (approved): {len(d.get('References', []))}   Competitors: {len(d.get('Competitors', []))}"
          f"   Content sources: {len(d.get('Content Sources', []))}")
    print(f"  Open questions: {len(open_q)}")
    for r in open_q:
        print(f"    - {r.get('Q ID')}: {r.get('Question')}")


def main():
    ap = argparse.ArgumentParser(description="Main Manager link to the INPUT MASTER SHEET")
    ap.add_argument("--root")
    ap.add_argument("--account", default=os.environ.get("HIVE_ACCOUNT", ""))
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("pull"); sub.add_parser("sync"); sub.add_parser("init"); sub.add_parser("launch")
    ac = sub.add_parser("activity"); ac.add_argument("--who", required=True); ac.add_argument("--what", required=True); ac.add_argument("--status", default="")
    a = sub.add_parser("add")
    for f in ("title", "why", "url", "file", "text", "type", "category", "use-for", "notes"):
        a.add_argument("--" + f)
    a.add_argument("--via", default="Chat")
    s = sub.add_parser("strategy")
    for f in ("topic", "decision", "details", "reason"):
        s.add_argument("--" + f)
    s.add_argument("--by", default="Owner (chat)")
    b = sub.add_parser("brief")
    for f in ("field", "answer", "section"):
        b.add_argument("--" + f)
    b.add_argument("--by", default="Owner (chat)")
    q = sub.add_parser("ask"); q.add_argument("--question", required=True); q.add_argument("--why", default="")
    an = sub.add_parser("answer"); an.add_argument("--qid", required=True); an.add_argument("--answer", required=True); an.add_argument("--saved-to", default="")
    c = sub.add_parser("competitor")
    for f in ("handle", "link", "why", "notes", "platform"):
        c.add_argument("--" + f)
    ru = sub.add_parser("rule")
    for f in ("area", "rule", "why", "replaces", "source"):
        ru.add_argument("--" + f)
    so = sub.add_parser("source")
    for f in ("source", "link", "what", "platform", "notes"):
        so.add_argument("--" + f)
    pr = sub.add_parser("propose")
    for f in ("link", "what", "how", "why", "creator", "platform", "found-in", "format"):
        pr.add_argument("--" + f)
    de = sub.add_parser("decide"); de.add_argument("--id", required=True)
    de.add_argument("--status", required=True, choices=["Approved", "Changes asked", "Rejected", "Pending"]); de.add_argument("--comment", default="")
    m = sub.add_parser("mark"); m.add_argument("--id", required=True)
    for f in ("status", "notes", "use-for"):
        m.add_argument("--" + f)
    a_ = ap.parse_args()

    root = find_root(a_.root)
    acct = a_.account
    if not acct:
        accts = [p.name for p in (root / "accounts").iterdir() if p.is_dir()]
        if len(accts) != 1:
            sys.exit("Use --account (found: %s)" % ", ".join(accts))
        acct = accts[0]
    cl = Client(root, acct)

    if a_.cmd == "init":
        cl.need(token=False)
        if cl.token:
            sys.exit("A token is already saved. Nothing to do.")
        tok = secrets.token_urlsafe(32)
        res = call(cl.url, {"action": "init", "token": tok})
        if not res.get("ok"):
            sys.exit(f"init failed: {res.get('error')}")
        write_env_key(cl.envp, "INPUT_SHEET_TOKEN", tok)
        print("Token created and saved to the account .env (not shown).")
        return

    if a_.cmd == "pull":
        cl.need()
        res = call(cl.url, params={"action": "read", "token": cl.token})
        if not res.get("ok"):
            sys.exit(f"pull failed: {res.get('error')}")
        cl.cache.parent.mkdir(parents=True, exist_ok=True)
        cl.cache.write_text(json.dumps(res["data"], ensure_ascii=False, indent=1), encoding="utf-8")
        summary(res["data"])
        print(f"  cache: {cl.cache}")
        return

    if a_.cmd == "launch":                               # C-57: the sheet's LET'S BEGIN box starts the team
        cl.need()
        res = call(cl.url, params={"action": "read", "token": cl.token})
        if not res.get("ok"):
            sys.exit(f"launch: could not read the sheet: {res.get('error')}")
        cl.cache.parent.mkdir(parents=True, exist_ok=True)
        cl.cache.write_text(json.dumps(res["data"], ensure_ascii=False, indent=1), encoding="utf-8")
        f = {str(r.get("Field", "")).strip(): r.get("Value", "") for r in (res["data"].get("Start Here") or res["data"].get("Launch") or [])}
        go = f.get("LET'S BEGIN") in (True, "TRUE", "true", "yes")
        mode = str(f.get("Mode") or "Autopilot").strip().lower()
        started = str(f.get("Started at") or "").strip()
        if not go:
            print("LET'S BEGIN is not ticked yet."); return
        if mode not in ("manual", "autopilot", "pause"):
            sys.exit(f"Mode must be Manual, Autopilot or Pause (sheet says {mode!r}).")
        missing = [k for k in ("Instagram handle", "Company / brand", "Main goal") if not str(f.get(k) or "").strip()]
        if missing:
            cl.post("launch_ack", status="Fill first: " + ", ".join(missing)); sys.exit("Fill first: " + ", ".join(missing))
        mf = root / "accounts" / acct / "instagram" / "hive" / "mode.json"
        cur = json.loads(mf.read_text(encoding="utf-8")).get("mode") if mf.exists() else ""
        if started and cur == mode:
            print(f"Already started at {started} ({mode})."); return
        import subprocess
        team = Path(__file__).resolve().parents[2] / "03_Instagram"
        env = dict(os.environ, PYTHONPATH=str(team / "src"), SMM_ROOT=str(root))
        cmd = [sys.executable, "-m", "smm.runner", "pause" if mode == "pause" else "start", "--account", acct]
        if mode == "pause":
            cmd += ["--why", "sheet Mode = Pause", "--by", "sheet"]
        r = subprocess.run(cmd, cwd=team, capture_output=True, text=True, env=env)
        mf.parent.mkdir(parents=True, exist_ok=True)
        mf.write_text(json.dumps({"mode": mode}), encoding="utf-8")
        out = (r.stdout + r.stderr).strip()
        cl.post("launch_ack", started=started or __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M"),
                status=("Running: " if r.returncode == 0 else "Problem: ") + out[:180])
        print(out); return

    if a_.cmd == "activity":
        cl.need(); cl.post("log_activity", who=a_.who, what=a_.what, status=a_.status); print("logged"); return

    if a_.cmd == "sync":
        print(json.dumps(cl.post("sync"), indent=1)); return

    if a_.cmd == "add":
        body = dict(title=a_.title, why=a_.why, url=a_.url, text=a_.text, type=a_.type, category=a_.category,
                    use_for=a_.use_for, notes=a_.notes, via=a_.via)
        if a_.file:
            p = Path(a_.file).expanduser()
            if not p.is_file():
                sys.exit(f"file not found: {p}")
            if p.stat().st_size > MAX_MB * 1024 * 1024:
                sys.exit(f"{p.name} is over {MAX_MB} MB. Ask the owner to drop it in the INPUT folder in Drive instead.")
            mime = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
            body["file"] = {"name": p.name, "mime": mime, "b64": base64.b64encode(p.read_bytes()).decode("ascii")}
        if not (a_.url or a_.file or a_.text or a_.why or a_.title):
            sys.exit("add needs at least one of --url, --file, --text, --why, --title")
        r = cl.post("add_input", **body)
        print(f"Saved as {r['id']}  {r.get('url', '')}"); return

    if a_.cmd == "strategy":
        if not (a_.topic and a_.decision is not None):
            sys.exit("strategy needs --topic and --decision")
        r = cl.post("set_strategy", topic=a_.topic, decision=a_.decision, details=a_.details, reason=a_.reason, by=a_.by)
        print(f"Strategy '{r['topic']}': '{r['old']}' -> '{r['now']}' (logged)"); return

    if a_.cmd == "brief":
        if not (a_.field and a_.answer is not None):
            sys.exit("brief needs --field and --answer")
        r = cl.post("set_brief", field=a_.field, answer=a_.answer, section=a_.section, by=a_.by)
        print(f"Account Brief '{r['field']}' saved (row {r['row']})"); return

    if a_.cmd == "ask":
        r = cl.post("ask", question=a_.question, why=a_.why); print(f"Logged question {r['id']}"); return
    if a_.cmd == "answer":
        cl.post("answer", qid=a_.qid, answer=a_.answer, saved_to=a_.saved_to); print(f"Answer saved for {a_.qid}"); return
    if a_.cmd == "competitor":
        if not a_.handle:
            sys.exit("competitor needs --handle")
        cl.post("add_competitor", handle=a_.handle, link=a_.link, why=a_.why, notes=a_.notes, platform=a_.platform)
        print(f"Competitor {a_.handle} saved"); return
    if a_.cmd == "rule":
        if not a_.rule:
            sys.exit("rule needs --rule")
        r = cl.post("add_rule", area=a_.area, rule=a_.rule, why=a_.why, replaces=a_.replaces, source=a_.source)
        print(f"Clause {r['clause']} written" + (f" (replaces {r['replaced']})" if r.get("replaced") else "")); return
    if a_.cmd == "source":
        if not a_.source:
            sys.exit("source needs --source")
        cl.post("add_source", source=a_.source, link=a_.link, what=a_.what, platform=a_.platform, notes=a_.notes)
        print(f"Content source {a_.source} saved"); return
    if a_.cmd == "propose":
        if not (a_.how and a_.why and (a_.link or a_.what)):
            sys.exit("propose needs --how and --why, plus --link or --what")
        r = cl.post("propose_idea", link=a_.link, what=a_.what, how=a_.how, why=a_.why, creator=a_.creator,
                    platform=a_.platform, found_in=a_.found_in, format=a_.format)
        print(f"Idea {r['id']} waiting for owner approval"); return
    if a_.cmd == "decide":
        r = cl.post("decide_idea", id=a_.id, status=a_.status, comment=a_.comment)
        print(f"{r['id']}: {r['status']}" + (f" -> {r['ref']} in References" if r.get("ref") else "")); return
    if a_.cmd == "mark":
        cl.post("update_input", id=a_.id, status=a_.status, notes=a_.notes, use_for=a_.use_for)
        print(f"{a_.id} updated"); return


if __name__ == "__main__":
    main()
