"""The owner's approvals, one command for every channel (decision D-17).

    python3 -m smm.approve --account A list                       everything waiting: posts, weekly plan, pillars, reply drafts
    python3 -m smm.approve --account A show <id>                  the exact text and sha256 of one item
    python3 -m smm.approve --account A yes  <id> [--by owner-chat]
    python3 -m smm.approve --account A no   <id> --why "..."      (a no after a yes revokes it)
    python3 -m smm.approve --account A edit <id> --file new.md    the owner's own version, approved as given
    python3 -m smm.approve --account A relist <id>                restart the 48 h clock of an expired item

CUE runs it only after the owner's own words in chat ("haan", "nahi", or his edited text). Agents never run it, and
the runner reverts any change an AI job makes to the ledger. A Telegram bot later calls smm.approval.pending() and
smm.approval.decide() the same way (docs/ARCHITECTURE.md, "Approval channels").
Rules: a post or reply yes is valid 48 h; an item unanswered for 48 h expires; the Sunday plan yes is a 7-day pass.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from smm import approval


def _ig(account: str) -> Path:
    from smm.runner import Account
    return Account(account).ig


def _niche(account: str) -> str | None:
    from smm.runner import Account, niche_of
    return niche_of(Account(account))


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="smm.approve", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--account", required=True)
    ap.add_argument("cmd", choices=["list", "show", "yes", "no", "edit", "relist"])
    ap.add_argument("id", nargs="?")
    ap.add_argument("--why", default="")
    ap.add_argument("--file")
    ap.add_argument("--by", default=os.environ.get("SMM_APPROVER", "owner-chat"))
    ap.add_argument("--now", help="ISO time (tests)")
    a = ap.parse_args(argv)
    from smm.runner import now_ist
    now = now_ist(a.now) if a.now else None
    ig, niche = _ig(a.account), _niche(a.account)
    if a.cmd == "list":
        items = approval.pending(ig, niche, now)
        if not items:
            print("Kuch approve karna baaki nahi hai.")
        for i in items:
            flag = ("  WINDOW CLOSED (Meta no longer allows this reply)" if i.get("expired_why") == "window"
                    else "  EXPIRED (relist first)" if i["expired"] else "")
            media = f"  media missing: {', '.join(i['missing_media'])}" if i["missing_media"] else ""
            print(f"{i['id']}  {i['kind']:<7} {i['title'][:70]}  sha256:{i['sha256'][:12]}  waiting since {i['first_seen'][:16]}{flag}{media}")
            if i["kind"] == "reply":
                print(f"         to:   {i['recipient']}")
                print(f"         text: {i['text']}")
        return 0
    if not a.id:
        ap.error("this command needs an item id (see list)")
    if a.cmd == "show":
        i = approval.find(ig, a.id, niche)
        if not i:
            print(f"no item {a.id}")
            return 1
        print(f"{i['id']} {i['kind']} {i['path']} sha256:{i['sha256']}")
        if i["kind"] == "reply":
            print(f"TO: {i['recipient']}")
        for p in i["problems"]:
            print("PROBLEM", p)
        print(i["text"])
        return 0
    if a.cmd == "relist":
        approval.relist(ig, a.id, now)
        print(f"{a.id}: 48 h clock restarted")
        return 0
    if a.cmd == "no" and not a.why:
        ap.error("no needs --why (it becomes a lesson for the team)")
    text = Path(a.file).read_text(encoding="utf-8") if a.cmd == "edit" and a.file else None
    try:
        row = approval.decide(ig, a.id, a.cmd, by=a.by, why=a.why, new_text=text, niche=niche, now=now)
    except approval.Refused as e:
        print(f"REFUSED: {e}")
        return 1
    if row["decision"] == "yes":
        print(f"APPROVED {row['id']} ({row['kind']}) sha256:{row['sha256'][:12]} valid until {row['expires_at'][:16]} UTC")
    else:
        print(f"NO recorded for {row['id']} ({row['kind']}): {row['why']}")
    if row.get("withdraw"):
        print("This post's earlier version is already scheduled in Postiz: removing it now (D-20, never two versions).")
        print(withdraw_now(a.account, now))
    return 0


def withdraw_now(account: str, now=None) -> str:
    """Run tools/postiz_publish.py withdraw right away (the owner's own decision); the hourly tick retries if Postiz is down."""
    import json
    import subprocess
    from smm.runner import TEAM, Account
    acc = Account(account)
    env = {k: v for k, v in os.environ.items() if k not in ("SMM_AGENT_RUN", "HIVE_AGENT_RUN")}
    cmd = [sys.executable, str(TEAM / "tools" / "postiz_publish.py"), "--account", account] + (["--now", now.isoformat()] if now else []) + ["withdraw"]
    try:
        p = subprocess.run(cmd, cwd=acc.root, capture_output=True, text=True, timeout=300, env=dict(env, SMM_ROOT=str(acc.root)))
    except subprocess.TimeoutExpired:
        return "Postiz did not answer; the next hourly tick removes it (CUE's report shows it until then)."
    out = []
    for line in p.stdout.splitlines():
        if line.startswith("{"):
            d = json.loads(line)
            if d.get("path"):
                out.append(f"{d['path']}: {d['status']} ({d.get('note', '')})")
    return "\n".join(out) or (p.stdout + p.stderr).strip()[-200:] or "nothing to remove"


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
