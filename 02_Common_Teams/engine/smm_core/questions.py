"""Open questions for the owner, one id each, from every platform team (the platform.json "jobs" hook D-27).

    python3 -m smm_core.questions --account A list                 this platform team's open questions (id, about, text)
    python3 -m smm_core.questions --account A done <id> [--answer "<the owner's own words>"] [--by owner-chat]
          answer (or, without --answer, clear) one question; CUE routes it: python3 -m smm.cue done <id> [answer]

A team gives `owner_questions(acc) -> [{"id", "text", "about"}]` and `answer_question(acc, id, text, by) -> str` in its
jobs hook (YouTube: the guest research's "Missing info", GQ-<hash>, D-30: asked, never guessed; an answer reruns the
research and the interview script). A team without them has no questions. Only the owner's own words are recorded; an
agent run is refused (SMM_AGENT_RUN). Exit 0 done; 1 unknown id or refused; 2 bad use.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

from smm_core.messages import M


def hooks():
    from smm_core import runner
    return runner.jobs_hook


def open_questions(account: str) -> list[dict]:
    from smm_core import runner
    acc = runner.Account(account)
    fn = getattr(hooks(), "owner_questions", None)
    return list(fn(acc) or []) if fn else []


def done(account: str, qid: str, answer: str = "", by: str = "owner-chat") -> tuple[int, str]:
    from smm_core import runner
    if os.environ.get("SMM_AGENT_RUN") or os.environ.get("HIVE_AGENT_RUN"):
        return 1, M("questions.agent")
    fn = getattr(hooks(), "answer_question", None)
    if not fn:
        return 1, M("questions.none", p0=qid)
    try:
        return 0, fn(runner.Account(account), qid, answer, by)
    except KeyError:
        return 1, M("questions.unknown", p0=qid)
    except ValueError as e:
        return 1, M("questions.refused", p0=qid, p1=e)


def main(argv=None) -> int:
    from smm_core import fileio, platforms
    rc, argv = platforms.reexec(list(argv if argv is not None else sys.argv[1:]), "smm_core.questions")
    if rc is not None:
        return rc
    ap = argparse.ArgumentParser(prog="smm_core.questions", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--account", required=True)
    ap.add_argument("cmd", choices=["list", "done"])
    ap.add_argument("id", nargs="?")
    ap.add_argument("--answer", default="")
    ap.add_argument("--by", default=os.environ.get("SMM_APPROVER", "owner-chat"))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--now", help="ISO time (the runner's clock; tests)")
    a = ap.parse_args(argv)
    if a.now:
        os.environ["SMM_NOW"] = a.now                 # the team's hooks read fileio.utcnow()
    try:
        fileio.check_account(a.account)
    except fileio.BadName as e:
        ap.error(str(e))
    if a.cmd == "list":
        qs = open_questions(a.account)
        if a.json:
            print(json.dumps(qs, ensure_ascii=False))
        for q in [] if a.json else qs:
            print(f"{q['id']}  {q.get('about', '')}: {q['text']}")
        return 0
    if not a.id:
        ap.error("done needs a question id")
    rc, out = done(a.account, a.id, a.answer, a.by)
    print(out)
    return rc


if __name__ == "__main__":
    sys.exit(main())
