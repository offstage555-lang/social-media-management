"""Data collectors for agents (no AI, no tokens). Standard library only; every collector fails soft and says why.

Each returns (items, notes): items is a list of dicts, notes a list of short strings about what could not be read.
Official sources only: RSS/Atom feeds, the Instagram Graph API (through ig_collect), our own files (C-21: no scraping, no logins).
"""
import csv, hashlib, json, os, re, sys, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

UA = {"User-Agent": "Mozilla/5.0 (research collector; +https://github.com/)"}


def key_of(*parts):
    return hashlib.sha1("|".join(str(p) for p in parts).encode()).hexdigest()[:16]


def _date(txt):
    if not txt:
        return None
    for fn in (parsedate_to_datetime, lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))):
        try:
            d = fn(txt.strip())
            return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
        except Exception:
            pass
    return None


def rss(urls, since_hours=24, keywords=(), timeout=15, max_items=60):
    """Read RSS/Atom feeds. Keep items newer than since_hours; keep only items matching a keyword if keywords given."""
    items, notes = [], []
    if os.environ.get("HIVE_OFFLINE"):
        return [], ["offline mode (tests): feeds not read"]
    cut = datetime.now(timezone.utc) - timedelta(hours=since_hours)
    kws = [k.lower() for k in keywords if k]
    for url in urls:
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                root = ET.fromstring(r.read())
        except Exception as e:
            notes.append(f"feed down: {url} ({e.__class__.__name__})"); continue
        ns = {"a": "http://www.w3.org/2005/Atom"}
        entries = root.findall(".//item") or root.findall(".//a:entry", ns)
        for e in entries:
            title = (e.findtext("title") or e.findtext("a:title", namespaces=ns) or "").strip()
            link = (e.findtext("link") or "").strip()
            if not link:
                le = e.find("a:link", ns); link = le.get("href", "") if le is not None else ""
            d = _date(e.findtext("pubDate") or e.findtext("a:updated", namespaces=ns) or e.findtext("a:published", namespaces=ns))
            summ = re.sub(r"<[^>]+>", " ", e.findtext("description") or e.findtext("a:summary", namespaces=ns) or "")[:400]
            if d and d < cut:
                continue
            text = f"{title} {summ}".lower()
            if kws and not any(k in text for k in kws):
                continue
            items.append({"title": title, "link": link, "date": d.date().isoformat() if d else "", "source": url,
                          "summary": " ".join(summ.split())[:300], "key": key_of(link or title)})
    items.sort(key=lambda x: x["date"], reverse=True)
    return items[:max_items], notes


def _ig(root, account):
    """Import ig_collect lazily; returns (module, env) or (None, reason)."""
    if os.environ.get("HIVE_OFFLINE"):
        return None, "offline mode (tests): Instagram API not called"
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    cwd = os.getcwd(); os.chdir(root)                      # ig_collect reads accounts/<a>/.env relative to the project
    try:
        import ig_collect
    except Exception as e:
        return None, f"ig_collect not importable: {e}"
    try:
        env = ig_collect.load_env(account)
    except SystemExit as e:
        return None, str(e)
    except Exception as e:
        return None, f"no Instagram token: {e}"
    finally:
        os.chdir(cwd)
    if not env.get("IG_USER_ID"):
        return None, "IG_USER_ID missing in .env"
    return (ig_collect, env), ""


def own_media(root, account, days=30, fields="id,caption,timestamp,media_type,media_product_type,permalink,comments_count,like_count"):
    got, why = _ig(root, account)
    if not got:
        return [], [why]
    m, env = got
    page = m.get(env, f"{env['IG_USER_ID']}/media", {"fields": fields, "limit": 50})
    if "error" in page:
        return [], [f"media read failed: {page['error']}"]
    cut = datetime.now(timezone.utc) - timedelta(days=days)
    out = [x for x in page.get("data", []) if (_date(x.get("timestamp", "")) or cut) >= cut]
    return out, []


def comments(root, account, media_ids, per_media=50):
    got, why = _ig(root, account)
    if not got:
        return [], [why]
    m, env = got
    out, notes = [], []
    for mid in media_ids:
        r = m.get(env, f"{mid}/comments", {"fields": "id,text,timestamp", "limit": per_media})
        if "error" in r:
            notes.append(f"comments {mid}: {r['error']}"); continue
        out += [{"media": mid, "text": c.get("text", ""), "date": c.get("timestamp", "")[:10], "key": key_of(c.get("id"))} for c in r.get("data", [])]
    return out, notes


def profile(root, account):
    got, why = _ig(root, account)
    if not got:
        return {}, [why]
    m, env = got
    r = m.get(env, env["IG_USER_ID"], {"fields": "username,name,biography,website,followers_count,media_count"})
    return ({} if "error" in r else r), ([f"profile: {r['error']}"] if "error" in r else [])


def competitor(root, account, username, limit=20):
    got, why = _ig(root, account)
    if not got:
        return {}, [why]
    m, env = got
    f = f"business_discovery.username({username}){{followers_count,media_count,media.limit({limit}){{id,caption,timestamp,media_type,permalink,comments_count,like_count}}}}"
    r = m.get(env, env["IG_USER_ID"], {"fields": f})
    if "error" in r:
        return {}, [f"{username}: {r['error']}"]
    return r.get("business_discovery", {}), []


def read_csv(path):
    p = Path(path)
    if not p.exists():
        return []
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_json(path, default=None):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return default


QUESTION = re.compile(r"\?|\b(how|which|what|why|when|where|can|kaise|kya|kyun|kab|kahan|kaun)\b", re.I)


def questions(texts):
    """Find questions in free text (comments, DMs) and count repeats by normalised wording."""
    groups = {}
    for t in texts:
        for s in re.split(r"(?<=[?.!])\s+", t or ""):
            s = s.strip()
            if len(s) < 8 or not QUESTION.search(s):
                continue
            norm = re.sub(r"[^a-z0-9 ]", "", s.lower())
            norm = " ".join(w for w in norm.split() if len(w) > 2)[:80]
            if not norm:
                continue
            g = groups.setdefault(norm, {"question": s[:200], "count": 0})
            g["count"] += 1
    return sorted(groups.values(), key=lambda g: -g["count"])
