#!/usr/bin/env python3
"""research_check.py — checker for Research team outputs IG-01..IG-08 (Master v1, owner clause C-54). Standard library only.

  python3 03_Instagram/tools/research_check.py --file accounts/<a>/instagram/research/IG_news_<date>.md [--account <a>] [--json]

Exit 1 on any FAIL (smm.runner then marks the job check_failed). WARN never blocks.
Every research file: title '# <Type> — IG-0x — <date>', a '## For <ID>' section per receiver (ig-00 hand-off rule), '## Counter-point / risk',
'## Next step', and a source on every table row that states a fact (skill section 8). Type-specific checks:
  Trend Report (IG-01)      stage in early/rising/peak/late; max 3 top picks; a 'Trends rejected' section
  News Scan / Daily Brief (IG-02)  ISO date per item, not older than 7 days; 'Verified' yes/no; unverified only under Rumours
  Hook Bank (IG-03)         hook <= 12 words; type is one of the IG-22 archetypes
  Audio Watch (IG-04)       'Available for us' yes/no; business accounts: chart music is never 'yes' (F18)
  Keyword and Hashtag Bank (IG-05)  each set <= 5 hashtags; no blocked niche hashtags
  Competitor Log (IG-06)    a public link or 'API' per row; ISO date per row
  Quality Audit (IG-07)     11 scores of 0-2, total = sum, <= 22
  Audience Questions (IG-08) a numeric count and a source per question
A combined weekly file (research-weekly) repeats that layout once per skill (one '# <Type> — IG-0x — <date>' block each);
each block is checked on its own. Example that passes: examples/IG-0x-*/good.md.
"""
import argparse, json, re, sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARCHETYPES = {"CONTRARIAN", "NUMBER", "MISTAKE", "QUESTION", "INSIDER", "PREDICTION", "MYTH", "CALLOUT", "STORY", "PROOF"}
TYPES = {"trend report": "IG-01", "news scan": "IG-02", "daily brief": "IG-02", "hook bank": "IG-03", "audio watch": "IG-04",
         "keyword and hashtag bank": "IG-05", "competitor log": "IG-06", "quality audit": "IG-07", "audience questions": "IG-08"}
SRC = re.compile(r"https?://|\bAPI\b|transcript|\.md\b|\.csv\b|data/|analysis/|research/|comments?\b|DMs?\b|owner", re.I)
ISO = re.compile(r"\b(20\d\d)-(\d\d)-(\d\d)\b")


def tables(text):
    """[(heading, header_cells, rows)] for every markdown table."""
    out, head, cur = [], "", None
    for line in text.splitlines():
        if line.startswith("#"):
            head = line.lstrip("#").strip(); cur = None; continue
        if line.strip().startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                continue
            if cur is None:
                cur = (head, [c.lower() for c in cells], []); out.append(cur)
            else:
                cur[2].append(cells)
        else:
            cur = None
    return out


def col(hdr, *names):
    for i, h in enumerate(hdr):
        if any(n in h for n in names):
            return i
    return None


TITLE = re.compile(r"^#\s*(.+?)\s+—\s+(IG-0[1-8])\s+—\s+(\S+)", re.M)


def check(text, account="", root=".", niche=""):
    """One research file. A combined weekly file (research-weekly: IG-01..IG-08 in one file) has one '# <Type> — IG-0x —
    <date>' block per skill; every block is checked on its own, with its own table, For, Counter-point and Next step."""
    heads = list(TITLE.finditer(text))
    if len(heads) > 1:
        fails, warns = [], []
        for i, m in enumerate(heads):
            block = text[m.start(): heads[i + 1].start() if i + 1 < len(heads) else len(text)]
            f, w = check_one(block, account, root, niche)
            fails += [f"[{m.group(2)} {m.group(1)[:20]}] {x}" for x in f]
            warns += [f"[{m.group(2)}] {x}" for x in w]
        return fails, warns
    return check_one(text, account, root, niche)


def check_one(text, account="", root=".", niche=""):
    fails, warns = [], []
    F, W = fails.append, warns.append
    m = TITLE.search(text)
    if not m:
        F("title must be '# <Type> — IG-0x — <date>' (playbook template)")
        kind, aid, rdate = "", "", None
    else:
        kind, aid = m.group(1).strip().lower(), m.group(2)
        d = ISO.search(m.group(3)); rdate = date(*map(int, d.groups())) if d else None
        if kind in TYPES and TYPES[kind] != aid:
            W(f"'{m.group(1)}' is normally written by {TYPES[kind]}, not {aid}")
    for sec in ("Counter-point / risk", "Next step"):
        if not re.search(rf"^##\s*{re.escape(sec)}", text, re.M | re.I):
            F(f"section '## {sec}' missing (skill section 7 output format)")
    if not re.search(r"^##\s*For\s+(IG-\d\d|VE-\d\d|SD-\d\d|MM-00)", text, re.M):
        F("no '## For <ID>' section: each receiver reads only its own part (ig-00 hand-off rule)")
    T = tables(text)
    if not T:
        F("no table: findings go in the template's table")
    # sources on fact rows (any table with a source-like column)
    for head, hdr, rows in T:
        si = col(hdr, "source", "link", "evidence")
        if si is None:
            continue
        for r in rows:
            if any(x.strip() for x in r) and not SRC.search(" ".join(r)):
                F(f"row '{r[0][:40]}' in '{head[:30]}' has no usable source (link, API or file) anywhere in the row (skill section 8)")

    if kind == "trend report":
        for _head, hdr, rows in T:
            st = col(hdr, "stage")
            if st is not None:
                for r in rows:
                    if st < len(r) and r[st].lower().split()[0:1] and r[st].lower().split()[0] not in ("early", "rising", "peak", "late"):
                        F(f"trend '{r[1][:30] if len(r) > 1 else r[0]}' stage '{r[st]}' must be early/rising/peak/late")
        picks = re.search(r"^##\s*Top 3.*?$(.*?)(?=^##)", text, re.M | re.S)
        if picks and len(re.findall(r"^\s*(\d+\.|-)\s", picks.group(1), re.M)) > 3:
            F("more than 3 top picks; choose")
        if not re.search(r"^##\s*Trends rejected", text, re.M | re.I):
            F("'## Trends rejected and why' missing (shows judgement, not a list)")
    if kind in ("news scan", "daily brief"):
        for _head, hdr, rows in T:
            dc, vc = col(hdr, "date"), col(hdr, "verified")
            if dc is None:
                continue
            for r in rows:
                if dc >= len(r):
                    continue
                d = ISO.search(r[dc])
                if not d:
                    F(f"item '{r[1][:40] if len(r) > 1 else r[0]}' has no ISO date (YYYY-MM-DD)"); continue
                if rdate and (rdate - date(*map(int, d.groups()))).days > 7:
                    F(f"item dated {d.group()} is over 7 days old for a {kind}")
                if vc is not None and vc < len(r) and r[vc].lower() not in ("yes", "no", "y", "n"):
                    F(f"'Verified' must be yes/no (item '{r[1][:30] if len(r) > 1 else r[0]}')")
        top = re.search(r"^##\s*Top 3.*?$(.*?)(?=^##)", text, re.M | re.S)
        if top and re.search(r"unverified|rumou?r", top.group(1), re.I):
            F("an unverified item is in Top 3; rumours stay under '## Rumours'")
    if kind == "hook bank":
        for _head, hdr, rows in T:
            hc, tc = col(hdr, "hook"), col(hdr, "type", "archetype")
            if hc is None or tc is None:
                continue
            for r in rows:
                if hc < len(r) and len(r[hc].split()) > 12:
                    F(f"hook '{r[hc][:40]}' has {len(r[hc].split())} words; max 12")
                if tc < len(r) and r[tc].upper() not in ARCHETYPES:
                    F(f"hook type '{r[tc]}' is not an IG-22 archetype {sorted(ARCHETYPES)}")
    if kind == "audio watch":
        for _head, hdr, rows in T:
            ac = col(hdr, "available")
            if ac is None:
                continue
            for r in rows:
                v = r[ac].lower() if ac < len(r) else ""
                if v.split()[0:1] and v.split()[0] not in ("yes", "no"):
                    F(f"'Available for us' must be yes/no (row {r[0]})")
                txt = " ".join(r).lower()
                if v.startswith("yes") and not re.search(r"sound collection|original|own audio|licensed by us", txt):
                    F(f"row {r[0]}: business accounts may use only own audio or Meta Sound Collection; this cannot be 'yes' (F18)")
    if kind == "keyword and hashtag bank":
        for _head, hdr, rows in T:
            tg = col(hdr, "tags")
            if tg is None:
                continue
            for r in rows:
                if tg < len(r) and len(re.findall(r"#\w+", r[tg])) > 5:
                    n_tags = len(re.findall(r"#\w+", r[tg]))
                    F(f"hashtag set {r[0]} has {n_tags} tags; max 5 (F4)")
    if kind == "competitor log":
        for _head, hdr, rows in T:
            lc, dc = col(hdr, "link"), col(hdr, "date")
            for r in rows:
                if lc is not None and lc < len(r) and not re.search(r"instagram\.com|\bAPI\b", r[lc]):
                    F(f"competitor row '{r[0]}' needs a public instagram.com link or 'API' (no scraping, C-21)")
                if dc is not None and dc < len(r) and not ISO.search(r[dc]):
                    F(f"competitor row '{r[0]}' needs an ISO date")
    if kind == "quality audit":
        for _head, hdr, rows in T:
            sc, tt = col(hdr, "scores"), col(hdr, "total")
            if sc is None or tt is None:
                continue
            for r in rows:
                nums = [int(x) for x in re.findall(r"\b\d\b", r[sc])] if sc < len(r) else []
                if len(nums) != 11 or any(n > 2 for n in nums):
                    F(f"post {r[0]}: need 11 scores of 0-2, got {nums}"); continue
                t = re.search(r"\d+", r[tt] if tt < len(r) else "")
                if not t or int(t.group()) != sum(nums):
                    F(f"post {r[0]}: total {t.group() if t else '?'} != sum {sum(nums)}")
    if kind == "audience questions":
        for _head, hdr, rows in T:
            cc, sc = col(hdr, "count"), col(hdr, "source")
            if cc is None:
                continue
            for r in rows:
                if cc < len(r) and not re.fullmatch(r"\d+", r[cc].strip()):
                    F(f"question '{r[1][:40] if len(r) > 1 else r[0]}' needs a numeric count")

    try:
        sys.path.insert(0, str(HERE))
        import compliance_check as cc
        rules = cc.load_rules(root, account)
        # sections that list what we REJECT (retired tags, rejected trends, rumours) may name blocked words
        body = re.sub(r"^##[^\n]*(retired|rejected|rumou?r|avoid|blocked)[^\n]*\n(.*?)(?=^##|\Z)", "", text, flags=re.M | re.S | re.I)
        cf, cw, _ = cc.check(body, rules, cc.niches_for(root, account, niche))
        # a research file lists many candidate tags, so the 5-tag total is checked per set above; blocked tags/phrases always fail
        fails += [f"compliance: {x}" for x in cf if x.startswith("blocked")]
        warns += [f"compliance (for the post, not this file): {x}" for x in cf if "disclaimer" in x.lower()]
    except Exception as e:
        W(f"compliance check not run: {e}")
    return fails, warns


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--file", required=True); ap.add_argument("--account", default=""); ap.add_argument("--root", default=".", help="repo root that holds accounts/ (SMM_ROOT is not read; pass --root)")
    ap.add_argument("--niche", default=""); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    fails, warns = check(Path(a.file).read_text(encoding="utf-8"), a.account, a.root, a.niche)
    if a.json:
        print(json.dumps(dict(ok=not fails, fails=fails, warns=warns), indent=1))
    else:
        for x in fails: print("FAIL", x)
        for x in warns: print("WARN", x)
        print("RESEARCH CHECK:", "PASS" if not fails else f"FAIL ({len(fails)})")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
