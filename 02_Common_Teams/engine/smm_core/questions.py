"""Open questions for the owner, one id each, from every platform team (the platform.json "jobs" hook D-27).

    python3 -m smm_core.questions --account A list                 this platform team's open questions (id, about, text)
    python3 -m smm_core.questions --account A done <id> [--answer "<the owner's own words>"] [--by owner-chat]
          answer (or, without --answer, clear: fact questions only; a decision needs its word) one question;
          CUE routes it: python3 -m smm.cue done <id> [answer]

A team gives `owner_questions(acc) -> [{"id", "text", "about", "choices"?}]` and `answer_question(acc, id, text, by) -> str` in its
jobs hook (YouTube: the guest research's "Missing info", GQ-<hash>, D-30: asked, never guessed; an answer reruns the
research and the interview script). A team without them has no questions. Only the owner's own words are recorded; an
agent run is refused (SMM_AGENT_RUN). A question with "choices" is a decision: the answer must be exactly one of them
(case-insensitive); anything else, or no answer, is no decision and the question stays open (V3: no free-text parsing).
Exit 0 done; 1 unknown id, refused or not one of the choices; 2 bad use.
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


POSTIZ_DECISIONS = ("posted", "resend", "drop")


def postiz_held(acc) -> list[dict]:
    """Posts whose Postiz create got no clear answer and that Postiz does not show (published.csv 'lost'): the owner
    decides (V3 R5: never sent again by itself). [{"qid": "PQ-send-<sha8>", "path", "sha256"}]."""
    from smm_core import fileio
    last: dict = {}
    for r in fileio.read_rows(acc.board / "published.csv"):
        last[r.get("sha256", "")] = r
    from smm_core import lost_answer
    return [{"qid": f"PQ-send-{sha[:8]}", "path": r.get("path", ""), "sha256": sha} for sha, r in last.items()
            if r.get("mode") == "lost" and not lost_answer.decided(acc.ig, lost_answer.post_key(sha))]


def open_questions(account: str) -> list[dict]:
    from smm_core import runner
    acc = runner.Account(account)
    fn = getattr(hooks(), "owner_questions", None)
    out = list(fn(acc) or []) if fn else []
    out += [{"id": h["qid"], "about": f"{acc.platform.name} post ({h['path']})", "choices": list(POSTIZ_DECISIONS),
             "text": M("questions.postiz_held", p0=h["path"])} for h in postiz_held(acc)]
    return out


def postiz_decide(acc, h: dict, word: str, by: str) -> str:
    """The owner's exact word for a post held after a lost Postiz answer: posted (it is in Postiz or live: recorded),
    resend (exactly one more create) or drop (never sent)."""
    from smm_core import fileio, lost_answer, postiz_publish
    now = fileio.utcnow()
    t = now.isoformat(timespec="minutes")
    w = word.strip().lower()
    mode = {"posted": "owner_posted", "resend": "owner_resend", "drop": "owner_dropped"}[w]      # R6-3: his word, not a refusal
    note = f"owner ({by}): {w}"
    fileio.append_row(acc.board / "published.csv", runner_fields(), {"time": t, "path": h["path"], "sha256": h["sha256"], "mode": mode,
                                                                     "scheduled_at": "", "postiz_post_id": "", "note": note})
    rel = f"accounts/{acc.name}/{acc.platform.data_dir}/{h['path']}"
    fileio.append_row(acc.board / "postiz_log.csv", postiz_publish.LOG_FIELDS, {"time": t, "file": rel, "sha256": h["sha256"],
                                                                                 "platform": acc.platform.id, "mode": mode, "note": note})
    lost_answer.record(acc.ig, lost_answer.post_key(h["sha256"]), "owner", {"posted": "owner_posted", "resend": "owner_resend"}.get(w, "owner_drop"), by, now)
    return {"posted": "posted", "resend": "resend", "drop": "dropped"}[w]


def runner_fields() -> list[str]:
    from smm_core import runner
    return runner.PUB_FIELDS


def done(account: str, qid: str, answer: str = "", by: str = "owner-chat") -> tuple[int, str]:
    from smm_core import runner
    if os.environ.get("SMM_AGENT_RUN") or os.environ.get("HIVE_AGENT_RUN"):
        return 1, M("questions.agent")
    fn = getattr(hooks(), "answer_question", None)
    q = next((x for x in open_questions(account) if x.get("id") == qid.strip()), None)
    choices = [str(c).lower() for c in ((q or {}).get("choices") or [])]
    if choices and (answer or "").strip().lower() not in choices:     # V3: an owner DECISION is one exact word, never
        return 1, M("questions.choose", p0=qid, p1=" | ".join(choices))  # parsed from free text; else asked again
    if qid.strip().startswith("PQ-send-"):
        acc = runner.Account(account)
        h = next((x for x in postiz_held(acc) if x["qid"] == qid.strip()), None)
        if h is None:
            return 1, M("questions.unknown", p0=qid)
        return 0, M("questions.postiz_decided", p0=qid, p1=postiz_decide(acc, h, answer, by), p2=h["path"])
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
    from smm_core import clockgate
    if clockgate.refused(a.now, "questions --now", a.account):
        return 2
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
            print(f"{q['id']}  {q.get('about', '')}: {q['text']}" + (f"  [answer exactly: {' | '.join(q['choices'])}]" if q.get("choices") else ""))
        return 0
    if not a.id:
        ap.error("done needs a question id")
    rc, out = done(a.account, a.id, a.answer, a.by)
    print(out)
    return rc


if __name__ == "__main__":
    sys.exit(main())
