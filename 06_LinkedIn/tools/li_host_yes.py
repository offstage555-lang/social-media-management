#!/usr/bin/env python3
"""The host's own yes for HOST posts and replies, when the host is not the owner (LD-03; V3 LI-L2). The HOST himself runs:

    python3 06_LinkedIn/tools/li_host_yes.py --account A set-pin           once: he types a PIN of 10+ characters (twice)
    python3 06_LinkedIn/tools/li_host_yes.py --account A list              the HOST items waiting for his yes
    python3 06_LinkedIn/tools/li_host_yes.py --account A show LQ-host-xxxxxxxx    the exact text he approves
    python3 06_LinkedIn/tools/li_host_yes.py --account A answer LQ-host-xxxxxxxx yes|no    he types his PIN

Only this path records the host's yes (board/li_host_yes.csv, by "host-pin"): CUE's chat and `smm.cue done` refuse an
LQ-host answer, so an owner yes can never stand in for the host's. The PIN is typed by the host at the prompt, never
given as an argument, never in chat, never by an agent (refused inside an agent run). Only a salted scrypt verifier is
kept, in the account's local secrets store (accounts/<a>/.env, LI_HOST_PIN_VERIFIER: never in git, the state repo or
cloud state). 5 wrong PINs lock it for an hour. Changing the PIN needs the old one; a PIN set again without it (the
verifier was deleted) is a RESET: it is logged (board/li_host_pin_events.csv), CUE's report says so, and this tool shows
it to the host at his next answer. On the owner's own machine a reset cannot be prevented, only made visible (LD-03).
"""
import argparse
import getpass
import os
import sys

import _common


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--account", required=True)
    ap.add_argument("cmd", choices=["set-pin", "list", "show", "answer"])
    ap.add_argument("qid", nargs="?", default="")
    ap.add_argument("word", nargs="?", default="")
    a = ap.parse_args(argv)
    if os.environ.get("SMM_AGENT_RUN"):
        print("REFUSED inside an agent run: only the host himself answers here")
        return 2
    _common.root()
    from smm_core import approval, fileio, runner
    from li import li_jobs, permissions
    acc = runner.Account(fileio.check_account(a.account))
    li = acc.ig
    if permissions.host_approves() != "host":
        print("The owner approves HOST posts himself (profile platforms.linkedin.host_approves: owner): nothing to do here.")
        return 0
    if a.cmd == "set-pin":
        if not sys.stdin.isatty():
            print("REFUSED: the host sets his PIN himself, typing it at this prompt (not piped, not by a script)")
            return 2
        from smm_core import sendguard
        if sendguard.why_refused():
            print(f"REFUSED: the host sets his PIN in his own terminal, not {sendguard.why_refused()}")
            return 2
        old = getpass.getpass("Current host PIN: ") if permissions.pin_set(li) else None
        p1 = getpass.getpass(f"New host PIN ({permissions.PIN_MIN}+ characters with a letter and a digit or symbol; a passphrase is best): ")
        if p1 != getpass.getpass("Same PIN again: "):
            print("The two PINs differ: not set")
            return 1
        try:
            ev = permissions.set_pin(li, p1, old_pin=old)       # the old PIN is checked inside set_pin itself
        except (ValueError, PermissionError) as e:
            print(e)
            return 1
        print({"set": "Host PIN set.", "changed": "Host PIN changed."}.get(ev, "Host PIN RESET (no old PIN): logged, and CUE's report shows it."))
        return 0
    if a.cmd == "answer":                 # round 7: refused first, before any lookup (a piped or scripted answer never
        from smm_core import sendguard    # reaches the item list, whatever the clock says)
        if sendguard.why_refused():
            print(f"REFUSED: the host answers in his own terminal, not {sendguard.why_refused()}")
            return 2
        if not sys.stdin.isatty():
            print("REFUSED: the host types his PIN himself at this prompt (not piped, not by a script)")
            return 2
    r = permissions.reset_since_last_answer(li)
    if r:
        print(f"NOTE: the host PIN was RESET on {r['time'][:16]} without the old PIN. If you did not do this, stop and tell the owner.")
    waiting = [q for q in li_jobs.owner_questions(acc) if q["id"].startswith("LQ-host-")]
    if a.cmd == "list":
        for q in waiting:
            print(f"{q['id']}  {q['about']}")
        print(f"{len(waiting)} HOST item(s) wait for your own yes")
        return 0
    q = next((x for x in waiting if x["id"] == a.qid.strip()), None)
    if q is None:
        print(f"{a.qid}: not a HOST item waiting for your yes (list shows them)")
        return 1
    if a.cmd == "show":
        now = fileio.utcnow()
        row = next((r for r in approval.approved(li, "post", now) + approval.approved(li, "reply", now) if r["sha256"] == q.get("sha256")), None)
        if row is None:
            print(f"{q['id']}: not found any more")
            return 1
        print((li / row["path"].partition("#")[0]).read_text(encoding="utf-8", errors="replace"))
        return 0
    if not li_jobs.exact(a.word, li_jobs.YES_NO):
        print("Answer exactly yes or no")
        return 1
    if not permissions.pin_set(li):
        print(f"No host PIN yet: the host runs  python3 06_LinkedIn/tools/li_host_yes.py --account {acc.name} set-pin")
        return 1
    from smm_core import sendguard
    if sendguard.why_refused():           # never from an agent run or CUE's Claude Code session, whatever the wrapper
        print(f"REFUSED: the host answers in his own terminal, not {sendguard.why_refused()}")
        return 2
    if not sys.stdin.isatty():           # like set-pin: the host types it; a script (or CUE told the PIN in chat) cannot pipe it
        print("REFUSED: the host types his PIN himself at this prompt (not piped, not by a script)")
        return 2
    try:
        print(li_jobs.host_answer(acc, q["id"], a.word, getpass.getpass("Host PIN: ")))
    except (PermissionError, KeyError, ValueError) as e:
        print(e)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
