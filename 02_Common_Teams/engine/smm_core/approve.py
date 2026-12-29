"""The owner's approvals, one command for every channel (decision D-17).

    python3 -m smm.approve --account A list                       everything waiting: posts, weekly plan, pillars, reply drafts
    python3 -m smm.approve --account A show <id>                  the exact text and sha256 of one item
    python3 -m smm.approve --account A yes  <id> [--by owner-chat]
    python3 -m smm.approve --account A no   <id> --why "..."      (a no after a yes revokes it)
    python3 -m smm.approve --account A edit <id> --file new.md    the owner's own version, approved as given
    python3 -m smm.approve --account A relist <id>                restart the 48 h clock of an expired item
    python3 -m smm.approve --account A relist --pack <day|week>   the same for every expired post of one pack (M5)
    python3 -m smm.approve --account A list --pack <YYYY-MM-DD | YYYY-Www>   one day's or one week's ready posts, with a pack id
    python3 -m smm.approve --account A yes --pack <pack id> [--skip <id>,<id>]
          the owner's one yes for exactly the list he was shown: one ledger row PER POST, each with its own sha256;
          refused when any post changed, was added or expired since the list (list it again). --skip leaves posts for
          their own answer; single items still get yes / no / edit one by one (D-23, volume)

CUE runs it only after the owner's own words in chat ("yes", "no", "yes to the whole pack", in any language, or his edited text). Agents never run it, and
the runner reverts any change an AI job makes to the ledger. A Telegram bot later calls smm.approval.pending() and
smm.approval.decide() the same way (docs/ARCHITECTURE.md, "Approval channels").
Rules: a post or reply yes is valid 48 h; an item unanswered for 48 h expires; the Sunday plan yes is a 7-day pass.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from smm_core.messages import L, M  # noqa: F401  (owner-facing lines: 02_Common_Teams/messages/catalogue.json)
from smm_core import approval


def _ig(account: str) -> Path:
    from smm_core.runner import Account
    return Account(account).ig


def _niche(account: str) -> str | None:
    from smm_core.runner import Account, niche_of
    return niche_of(Account(account))


def main(argv: list[str]) -> int:
    from smm_core import platforms
    rc, argv = platforms.reexec(list(argv if argv is not None else sys.argv[1:]), "smm_core.approve")     # --platform <id> (D-27)
    if rc is not None:
        return rc
    ap = argparse.ArgumentParser(prog="smm.approve", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--account", required=True)
    ap.add_argument("cmd", choices=["list", "show", "yes", "no", "edit", "relist", "undo"])
    ap.add_argument("id", nargs="?")
    ap.add_argument("--why", default="")
    ap.add_argument("--file")
    ap.add_argument("--by", default=os.environ.get("SMM_APPROVER", "owner-chat"))
    ap.add_argument("--now", help="ISO time (tests)")
    ap.add_argument("--pack", help="list: a day YYYY-MM-DD or week YYYY-Www; yes: the pack id from list --pack")
    ap.add_argument("--skip", default="", help="yes --pack: item ids to leave out (comma separated)")
    a = ap.parse_args(argv)
    from smm_core import fileio
    from smm_core.runner import now_ist
    try:
        fileio.check_account(a.account)
    except fileio.BadName as e:
        ap.error(str(e))
    ig, niche = _ig(a.account), _niche(a.account)          # the account (and its timezone) first: TZ is the ACTIVE account's
    now = now_ist(a.now) if a.now else None               # zone, so a --now parsed before would shift by the machine's offset
    if a.cmd == "list" and a.pack:
        try:
            pid, its = approval.pack_items(ig, a.pack, niche, now)
        except approval.Refused as e:
            print(f"REFUSED: {e}")
            return 1
        if not its:
            print(f"Pack {a.pack}: no ready post waiting.")
            return 0
        print(f"Pack {pid} ({len(its)} post(s), {a.pack}). The owner's one yes covers exactly these versions:")
        for i in its:
            print(f"  {i['id']}  {i['title'][:70]}  sha256:{i['sha256'][:12]}  media:{approval.media_digest(ig, i['text'])}")
        print(f"yes: python3 -m smm.approve --account {a.account} yes --pack {pid}   (leave some out: --skip <id>,<id>)")
        return 0
    if a.cmd == "yes" and a.pack:
        try:
            out = approval.decide_pack(ig, a.pack, by=a.by, why=a.why, skip=a.skip.split(","), niche=niche, now=now)
        except approval.Refused as e:
            print(f"REFUSED: {e}")
            return 1
        for row in out:
            print(f"APPROVED {row['id']} ({row['kind']}) sha256:{row['sha256'][:12]} valid until {approval.show_time(row['expires_at'])}")
        print(f"{len(out)} post(s) approved from {a.pack}; each has its own ledger row.")
        return 0
    if a.cmd == "undo":                              # CUE only: a combined yes (D-32) that could not be recorded for every team
        if not a.pack:
            ap.error("undo needs --pack <pack id>")
        rows = approval.undo_pack(ig, a.pack, by=a.by, why=a.why or "combined yes not recorded for every team", now=now)
        print(f"UNDONE {len(rows)} post(s) of {a.pack}: not sent; offered again")
        return 0
    if a.cmd == "list":
        items = approval.pending(ig, niche, now)
        if not items:
            print(M("approve.0a3fb806"))
        for i in items:
            flag = ("  WINDOW CLOSED (Meta no longer allows this reply)" if i.get("expired_why") == "window"
                    else "  EXPIRED (relist first)" if i["expired"] else "")
            media = f"  media missing: {', '.join(i['missing_media'])}" if i["missing_media"] else ""
            packs = f"  pack:{','.join(i['pack'])}" if i.get("pack") else ""          # the day/week keys, never cut with the title
            if i["kind"] == "post" and approval.media_digest(ig, i["text"]):
                packs += f"  media:{approval.media_digest(ig, i['text'])}"         # the media bytes he approves (B3)
            print(f"{i['id']}  {i['kind']:<7} {i['title'][:70]}  sha256:{i['sha256'][:12]}  waiting since {approval.show_time(i['first_seen'])}{flag}{media}{packs}")
            if i["kind"] == "reply":
                print(f"         to:   {i['recipient']}")
                print(f"         text: {i['text']}")
        return 0
    if not a.id and not (a.cmd == "relist" and a.pack):
        ap.error("this command needs an item id (see list)")
    if a.cmd == "show":
        try:
            i = approval.find(ig, a.id, niche)
        except approval.Refused as e:
            print(f"REFUSED: {e}")
            return 1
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
    if a.cmd == "relist" and a.pack:
        try:
            ids = approval.relist_pack(ig, a.pack, niche, now)
        except approval.Refused as e:
            print(f"REFUSED: {e}")
            return 1
        print(f"{len(ids)} expired post(s) of {a.pack} listed again (48 h clock restarted); show it: list --pack {a.pack}")
        return 0
    if a.cmd == "relist":
        try:
            iid = approval.relist(ig, a.id, now)
        except approval.Refused as e:
            print(f"REFUSED: {e}")
            return 1
        print(f"{iid}: 48 h clock restarted")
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
        print(f"APPROVED {row['id']} ({row['kind']}) sha256:{row['sha256'][:12]} valid until {approval.show_time(row['expires_at'])}")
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
    from smm_core.runner import TEAM, Account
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
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("path"):
                out.append(f"{d['path']}: {d['status']} ({d.get('note', '')})")
    return "\n".join(out) or (p.stdout + p.stderr).strip()[-200:] or "nothing to remove"


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
