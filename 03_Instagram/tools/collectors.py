"""RSS/Atom feed collector for the news scout (no AI, no tokens). Standard library only; fails soft and says why.

rss() returns (items, notes): items is a list of dicts, notes a list of short strings about what could not be read.
Official sources only (C-21: no scraping, no logins). SMM_OFFLINE=1 (dry runs; the old HIVE_OFFLINE=1 too): no network.
The old Graph API helpers here were never called; the Instagram data comes from tools/ig_collect.py.
"""
import hashlib, os, re, urllib.error, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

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


class _NoBlockedRedirect(urllib.request.HTTPRedirectHandler):
    """Every redirect hop is checked: a feed that answers 301/302 to a logged-in site is refused there (V3 final F-L3)."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        from smm_core import platforms
        if platforms.no_fetch_host(newurl):
            raise urllib.error.URLError(f"redirect to a logged-in site refused (D-30): {newurl[:80]}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _open(url, timeout):
    return urllib.request.build_opener(_NoBlockedRedirect).open(urllib.request.Request(url, headers=UA), timeout=timeout)


def rss(urls, since_hours=24, keywords=(), timeout=15, max_items=60):
    """Read RSS/Atom feeds. Keep items newer than since_hours; keep only items matching a keyword if keywords given."""
    items, notes = [], []
    if os.environ.get("SMM_OFFLINE") == "1" or os.environ.get("HIVE_OFFLINE"):
        return [], ["offline mode (dry run): feeds not read"]
    cut = datetime.now(timezone.utc) - timedelta(hours=since_hours)
    kws = [k.lower() for k in keywords if k]
    from smm_core import platforms
    for url in urls:
        if platforms.no_fetch_host(url):                 # D-30: never a logged-in site, even as an owner's feed URL
            notes.append(f"feed refused: {url} (a logged-in site: only its official API is used, D-30)"); continue
        try:
            with _open(url, timeout) as r:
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
