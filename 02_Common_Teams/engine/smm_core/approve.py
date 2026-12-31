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
    python3 -m smm.approve --account A owner-pin                 the OWNER sets (or changes) his owner PIN, typed here
    python3 -m smm.approve --account A owner-confirm             the OWNER confirms the key list with his current PIN (after a
          reset, or when the report says OWNER KEY CHANGED; nothing is sent until then)
    python3 -m smm.approve --account A reseal                    the OWNER re-seals the decisions' high-water mark with his
          PIN after the report said HIGH-WATER MARK MISSING / REJECTED / NOT RE-SEALED (round 6-7; nothing is sent
          until then; refused from a Claude Code process; only his signed reseal row clears the STOP)
    python3 -m smm.approve --account A sign                      the OWNER signs, with his PIN, every grant CUE recorded
          from his chat words (owner mode, round 3: until then those yeses are requests and nothing is sent)
    python3 -m smm.approve --account A ledger-status             whether every signed ledger of the account decides
    python3 -m smm.approve --account A ledger-confirm            the OWNER, in his own terminal, after checking a ledger
          that was cut back or replaced (CUE's To do says "BLOCKED"): its current chain becomes the anchor again
    python3 -m smm.approve --account A ledger-new-key            the OWNER, after a LOST ledger key with no backup: a new
          key; every earlier decision is void and asked again
          (both refuse inside CUE's Claude Code session, an agent run or without a terminal. Round 4: a terminal is NOT
          proof that a person is there (script(1) or a Python pty can provide one); with the owner PIN set, both need
          that PIN, which is the real gate. Without it, a re-anchor is shown loudly in To do for 7 days)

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


def _waiting(ig: Path, row: dict) -> bool:
    from smm_core import owner
    return owner.is_on(Path(ig).parent.name) and not approval.ledger(ig).valid_yes(row["sha256"])


def _own_terminal() -> str:
    """'' when this is the owner's own terminal (a tty, no agent run, no Claude Code process above it)."""
    from smm_core import sendguard
    w = sendguard.why_refused()
    if w:
        return w
    return "" if sys.stdin.isatty() else "a pipe or script"


def _maybe_unlock(account: str) -> None:
    """Owner mode, the owner's own terminal: ask his PIN once, so his yes is signed at once (round 3)."""
    from smm_core import owner
    if not owner.is_on(account) or owner.unlocked(account) or _own_terminal():
        return
    import getpass
    try:
        if not owner.unlock(account, getpass.getpass("Owner PIN (signs this decision): ")):
            print("Wrong owner PIN: recorded as a request only (run `sign` again with the right PIN)")
    except PermissionError as e:
        print(e)


def _owner_cmd(a, ig: Path, now) -> int:
    import getpass
    from smm_core import owner
    why = _own_terminal()
    if why:
        print(f"REFUSED: only the owner, typing at his own terminal, runs {a.cmd} (not {why})")
        return 2
    acc = ig.parent
    if a.cmd == "reseal":                          # round 6: after HIGH-WATER MARK MISSING / REJECTED, once he checked
        print(approval.freshness(acc))
        if input("Type RESEAL after you checked board/approvals.csv: ").strip() != "RESEAL":
            print("Not done.")
            return 1
        if not owner.unlocked(acc.name):
            try:
                if not owner.unlock(acc.name, getpass.getpass("Owner PIN (re-seals the decisions' mark): ")):
                    print("Wrong owner PIN: not re-sealed")
                    return 1
            except PermissionError as e:
                print(e)
                return 1
        print("Re-sealed: " + ", ".join(approval.reseal(acc, "owner-terminal")))
        return 0
    if a.cmd == "owner-confirm":                   # round 4: after a reset (or a key change seen in the report)
        ks, why = owner.accepted(acc.name)
        if why:
            print(f"REFUSED: {why}")
            return 1
        for k in ks:
            print(f"  key {k['fp']}  {k.get('how')}  {k.get('at')}")
        if not owner.unlocked(acc.name):
            try:
                if not owner.unlock(acc.name, getpass.getpass("Current owner PIN (confirms these keys): ")):
                    print("Wrong owner PIN: not confirmed")
                    return 1
            except PermissionError as e:
                print(e)
                return 1
        print(f"Owner keys confirmed: {owner.confirm(acc.name)}")
        return 0
    if a.cmd == "owner-pin":
        old = getpass.getpass("Current owner PIN: ") if owner.is_on(acc.name) else None
        p1 = getpass.getpass(f"New owner PIN ({owner.PIN_MIN}+ characters with a letter and a digit or symbol; a passphrase is best): ")
        if p1 != getpass.getpass("Same PIN again: "):
            print("The two PINs differ: not set")
            return 1
        try:
            how = owner.set_pin(acc, p1, old_pin=old or None)
        except (ValueError, PermissionError) as e:
            print(e)
            return 1
        print(f"Owner PIN {how}. {owner.key_line(acc.name)}: write it down; every report, daily update and pack list "
              "shows this same line.")
        return 0
    items = approval.requests(acc, now)
    if not items:
        print("Nothing waits for your PIN.")
        return 0
    chosen = []                                    # round 4 C4-4: each request shown in full and answered one by one
    for n, it in enumerate(items, 1):
        r = it["row"]
        first = ""
        f = it["ig"] / str(r.get("path", "")).partition("#")[0] if r.get("path") else None
        if f is not None and f.is_file():
            first = next((ln.strip() for ln in f.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip()), "")[:100]
        print(f"[{n}/{len(items)}] {it['what']}")
        print(f"      recorded {approval.show_time(r.get('at') or r.get('time') or '')} by {r.get('by', '')}; "
              f"sha256 {str(r.get('sha256', ''))[:12]}; {first}")
        if input("      Did YOU say yes to this? Type yes to sign it, anything else skips it: ").strip().lower() == "yes":
            chosen.append(it)
    if not chosen:
        print("Nothing signed.")
        return 0
    items = chosen
    if not owner.unlocked(acc.name):
        try:
            if not owner.unlock(acc.name, getpass.getpass(f"Owner PIN (signs these {len(items)} decision(s)): ")):
                print("Wrong owner PIN: nothing signed")
                return 1
        except PermissionError as e:
            print(e)
            return 1
    for line in approval.sign_requests(acc, items, now):
        print(line)
    return 0


def _ledger_cmd(a, ig: Path) -> int:
    probs = approval.ledger_problems(ig.parent)
    if a.cmd == "ledger-status":
        for p in probs:
            print(f"BLOCKED {p}")
        print("All signed ledgers decide normally." if not probs else f"{len(probs)} ledger(s) blocked.")
        return 0 if not probs else 1
    from smm_core import sendguard
    why = sendguard.why_refused()
    if why or not sys.stdin.isatty():
        print(f"REFUSED: only the owner runs {a.cmd}, typing at his own terminal (not {why or 'a pipe or script'})")
        return 2
    word = "CONFIRM" if a.cmd == "ledger-confirm" else "NEW KEY"
    for p in probs:
        print(f"  {p}")
    if input(f"Type {word} to go on: ").strip() != word:
        print("Not done.")
        return 1
    try:
        if a.cmd == "ledger-confirm":
            out = approval.confirm_ledger(ig, a.by)
            print("Confirmed: " + (", ".join(f"{k} ({v} rows)" for k, v in out.items()) or "no signed ledger yet"))
        else:
            print(f"New ledger key {approval.new_key(ig, a.by)}: earlier decisions are void and will be asked again.")
    except approval.Refused as e:
        print(f"REFUSED: {e}")
        return 1
    return 0


def main(argv: list[str]) -> int:
    from smm_core import platforms
    rc, argv = platforms.reexec(list(argv if argv is not None else sys.argv[1:]), "smm_core.approve")     # --platform <id> (D-27)
    if rc is not None:
        return rc
    ap = argparse.ArgumentParser(prog="smm.approve", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--account", required=True)
    ap.add_argument("cmd", choices=["list", "show", "yes", "no", "edit", "relist", "undo",
                                       "ledger-status", "ledger-confirm", "ledger-new-key", "owner-pin", "sign",
                                       "owner-confirm", "reseal"])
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
    from smm_core import clockgate
    if clockgate.refused(a.now, "approve --now", a.account):        # round 8: decisions use the real clock only
        return 2
    ig, niche = _ig(a.account), _niche(a.account)          # the account (and its timezone) first: TZ is the ACTIVE account's
    now = now_ist(a.now) if a.now else None               # zone, so a --now parsed before would shift by the machine's offset
    if a.cmd in ("owner-pin", "sign", "owner-confirm", "reseal"):
        return _owner_cmd(a, ig, now)
    if a.cmd in ("yes", "edit", "ledger-confirm", "ledger-new-key"):
        _maybe_unlock(a.account)
    if a.cmd.startswith("ledger-"):
        return _ledger_cmd(a, ig)
    if a.cmd == "list" and a.pack:
        try:
            pid, its = approval.pack_items(ig, a.pack, niche, now)
        except approval.Refused as e:
            print(f"REFUSED: {e}")
            return 1
        if not its:
            print(f"Pack {a.pack}: no ready post waiting.")
            return 0
        from smm_core import owner
        if owner.is_on(ig.parent.name):                    # round 9: the same fingerprint line as at set-up
            print(M("runner.owner_keys", p0=owner.key_line(ig.parent.name)))
        for ln in approval.owner_watch(ig.parent):         # round 6: loud owner lines and freshness in every pack
            print(ln)
        print(M("runner.ledger_fresh", p0=approval.freshness(ig.parent)))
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
            if _waiting(ig, row):
                print(f"WAITING FOR THE OWNER'S PIN {row['id']} ({row['kind']}) sha256:{row['sha256'][:12]}")
            else:
                print(f"APPROVED {row['id']} ({row['kind']}) sha256:{row['sha256'][:12]} valid until {approval.show_time(row['expires_at'])}")
        if any(_waiting(ig, r) for r in out):
            print(f"Recorded as the owner's request: nothing is sent until he runs, in his own terminal: "
                  f"python3 -m smm.approve --account {a.account} sign")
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
        planned: set = set()                      # round 3 B R3-L1: each post its own slot, as decide_pack plans them
        for i in items:
            flag = ("  WINDOW CLOSED (Meta no longer allows this reply)" if i.get("expired_why") == "window"
                    else "  EXPIRED (relist first)" if i["expired"] else "")
            media = f"  media missing: {', '.join(i['missing_media'])}" if i["missing_media"] else ""
            packs = f"  pack:{','.join(i['pack'])}" if i.get("pack") else ""          # the day/week keys, never cut with the title
            if i["kind"] == "post" and approval.media_digest(ig, i["text"]):
                packs += f"  media:{approval.media_digest(ig, i['text'])}"         # the media bytes he approves (B3)
            if i["kind"] == "post" and not flag:                                # the slot his yes covers (V3 final B)
                from smm_core import publisher
                sl = publisher.planned_slot(ig, ig / i["path"].partition("#")[0], now or approval._now(None), planned)
                if sl is not None:
                    planned.add(publisher._slot_key(sl.isoformat()))
                    packs += f"  slot:{approval.show_time(sl.isoformat())}"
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
    if row["decision"] == "yes" and _waiting(ig, row):
        print(f"WAITING FOR THE OWNER'S PIN {row['id']} ({row['kind']}) sha256:{row['sha256'][:12]}: recorded as his "
              f"request; nothing is sent until he runs, in his own terminal: python3 -m smm.approve --account {a.account} sign")
    elif row["decision"] == "yes":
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
