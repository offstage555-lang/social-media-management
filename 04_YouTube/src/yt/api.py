"""YouTube Data API v3 + YouTube Analytics API v2 client (platform.json hook "api"). Standard library only.

Owner OAuth only (YC-03): tools/yt_oauth.py runs in the OWNER's terminal, he signs in to Google in his own browser and
the refresh token goes to accounts/<a>/.env (YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN). No password is ever
typed by the system, and no agent run may call this module (SMM_AGENT_RUN refuses).

Quota (Google "Quota calculator", updated 3 Dec 2026; rules/PLATFORM_FACTS.md YF-01..YF-04):
  default 10,000 units/day per project, shared by most calls; videos.insert and search.list each have their OWN bucket
  of 100 calls/day (1 unit each). thumbnails.set, videos.update, playlistItems.insert 50; captions.insert 400; list calls 1.
  Days reset at midnight Pacific Time. The ledger (accounts/<a>/youtube/board/yt_quota.json) counts every call before it
  is made and refuses a call that would pass the cap minus a reserve (QUOTA_RESERVE) kept for the owner's emergencies.
  The old figure "1,600 units per upload" is outdated (V #7); `SMM_YT_UPLOAD_COST=1600` restores it if Google changes back.

Unverified API projects (created after 28 Jul 2020, not audited): Google may lock uploads to private. After every insert
the client compares the returned privacy and publishAt with the request and reports `audit_locked` (owner step: the
API compliance audit, INSTALL_GUIDE YouTube part).

SMM_OFFLINE=1 (dry runs, tests): no network at all; every call fails as a network error ("offline ...").
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from smm_core import fileio

API = "https://www.googleapis.com/youtube/v3"
UPLOAD = "https://www.googleapis.com/upload/youtube/v3"
ANALYTICS = "https://youtubeanalytics.googleapis.com/v2/reports"
TOKEN_URL = "https://oauth2.googleapis.com/token"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube",
          "https://www.googleapis.com/auth/youtube.force-ssl", "https://www.googleapis.com/auth/yt-analytics.readonly"]
DAILY_UNITS = 10_000
QUOTA_RESERVE = 500
BUCKETS = {"videos.insert": 100, "search.list": 100}            # their own daily call caps
COSTS = {"videos.insert": 1, "search.list": 1, "thumbnails.set": 50, "videos.update": 50, "playlistItems.insert": 50,
         "playlists.insert": 50, "captions.insert": 400, "captions.list": 50, "commentThreads.insert": 50,
         "videos.list": 1, "channels.list": 1, "playlistItems.list": 1, "playlists.list": 1, "commentThreads.list": 1,
         "analytics.query": 0}
PACIFIC = ZoneInfo("America/Los_Angeles")
CHUNK = 8 * 1024 * 1024


class ApiError(Exception):
    def __init__(self, msg: str, code: int = 0, reason: str = ""):
        super().__init__(msg)
        self.code, self.reason = code, reason


class QuotaRefused(Exception):
    pass


def offline() -> bool:
    return os.environ.get("SMM_OFFLINE") == "1"


def _urlopen(req, timeout=60):            # tests replace this (no network in tests)
    if offline():                          # SMM_OFFLINE=1 (dry runs, tests): no network at all, like the other teams' clients
        raise urllib.error.URLError("offline: SMM_OFFLINE=1 (dry run, no network)")
    stop = fileio.net_refused(req.full_url if hasattr(req, "full_url") else str(req))
    if stop:                               # round 8: a time override never reaches the real platform
        raise urllib.error.URLError(stop)
    return urllib.request.urlopen(req, timeout=timeout)


def bucket(method: str) -> int | None:
    """The daily call cap of a method with its own bucket. videos.insert: SMM_YT_UPLOADS_PER_DAY (default 100, Google's
    quota page of 3 Dec 2026). The same Google project's Postiz uploads use the same bucket: they are counted too."""
    if method == "videos.insert" and os.environ.get("SMM_YT_UPLOADS_PER_DAY"):
        return int(os.environ["SMM_YT_UPLOADS_PER_DAY"])
    return BUCKETS.get(method)


def cost(method: str) -> int:
    if method == "videos.insert" and os.environ.get("SMM_YT_UPLOAD_COST"):
        return int(os.environ["SMM_YT_UPLOAD_COST"])
    return COSTS.get(method, 1)


def quota_day(now: datetime | None = None) -> str:
    return (now or fileio.utcnow()).astimezone(PACIFIC).date().isoformat()


class Quota:
    """board/yt_quota.json: {"day": "YYYY-MM-DD" (Pacific), "units": n, "calls": {"videos.insert": n, ...}}."""

    def __init__(self, ig: Path, daily: int | None = None, reserve: int = QUOTA_RESERVE):
        self.path = Path(ig) / "board" / "yt_quota.json"
        self.daily = int(daily or os.environ.get("SMM_YT_DAILY_UNITS") or DAILY_UNITS)
        self.reserve = reserve

    def load(self, now: datetime | None = None) -> dict:
        try:
            d = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            d = {}
        if d.get("day") != quota_day(now):
            d = {"day": quota_day(now), "units": 0, "calls": {}}
        return d

    def left(self, now: datetime | None = None) -> int:
        return self.daily - self.load(now)["units"]

    def take(self, method: str, now: datetime | None = None, owner: bool = False) -> dict:
        d = self.load(now)
        c = cost(method) if method not in BUCKETS or os.environ.get("SMM_YT_UPLOAD_COST") else 0
        cap = bucket(method)
        if cap is not None and d["calls"].get(method, 0) + 1 > cap:
            raise QuotaRefused(f"{method}: the daily bucket of {cap} calls is used up (resets at midnight Pacific)")
        keep = 0 if owner else self.reserve
        if c and d["units"] + c > self.daily - keep:
            raise QuotaRefused(f"{method} needs {c} units, {self.daily - d['units']} left today (reserve {keep}); resets at midnight Pacific")
        d["units"] += c
        d["calls"][method] = d["calls"].get(method, 0) + 1
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(d, indent=1), encoding="utf-8")
        os.replace(tmp, self.path)
        return d


def _refuse_agent():
    if os.environ.get("SMM_AGENT_RUN") or os.environ.get("HIVE_AGENT_RUN"):
        raise SystemExit("REFUSED: the YouTube API is never called inside an agent run (YC-03)")


class Client:
    def __init__(self, env: dict, ig: Path, now: datetime | None = None):
        _refuse_agent()
        self.env, self.ig = env, Path(ig)
        self.quota = Quota(ig)
        self.now = now
        self._token, self._exp = "", 0.0

    @classmethod
    def ready(cls, env: dict) -> bool:
        return bool(env.get("YT_CLIENT_ID") and env.get("YT_CLIENT_SECRET") and env.get("YT_REFRESH_TOKEN"))

    def token(self) -> str:
        if self._token and time.time() < self._exp - 60:
            return self._token
        if not self.ready(self.env):
            raise ApiError("NEED YT_OAUTH: the owner signs in once with python3 04_YouTube/tools/yt_oauth.py --account <a>", 0, "need")
        body = urllib.parse.urlencode({"client_id": self.env["YT_CLIENT_ID"], "client_secret": self.env["YT_CLIENT_SECRET"],
                                       "refresh_token": self.env["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
        d = self._send(urllib.request.Request(TOKEN_URL, data=body, method="POST",
                                              headers={"Content-Type": "application/x-www-form-urlencoded"}))
        if "access_token" not in d:
            raise ApiError("token_expired: the refresh token was refused; the owner runs tools/yt_oauth.py again", 401, "token_expired")
        self._token, self._exp = d["access_token"], time.time() + float(d.get("expires_in", 3600))
        return self._token

    def _send(self, req, raw: bool = False):
        try:
            with _urlopen(req, timeout=120) as r:
                data = r.read()
                if raw:
                    return r
                return json.loads(data or b"{}")
        except urllib.error.HTTPError as e:
            try:
                err = json.loads(e.read() or b"{}").get("error", {})
            except ValueError:
                err = {}
            # the OAuth token endpoint answers {"error": "invalid_grant", "error_description": ...} (a string, not an object):
            # a revoked or expired refresh token must be token_expired (owner re-runs yt_oauth.py), never a retry loop
            reason = ((err.get("errors") or [{}])[0].get("reason") or err.get("status") or "") if isinstance(err, dict) else str(err)
            msg = err.get("message", "") if isinstance(err, dict) else str(err)
            if e.code == 401 or reason in ("authError", "invalid_grant", "unauthorized_client", "invalid_client"):
                raise ApiError(f"token_expired: HTTP {e.code} {msg[:120]}", e.code, "token_expired") from None
            raise ApiError(f"HTTP {e.code} {reason} {msg[:150]}", e.code, reason) from None
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            raise ApiError(f"network: {type(e).__name__}: {str(e)[:120]}", 0, "network") from None

    def call(self, method: str, http: str, path: str, query: dict | None = None, body: dict | None = None, base: str = API,
             owner: bool = False):
        self.quota.take(method, self.now, owner=owner)
        url = f"{base}{path}" + ("?" + urllib.parse.urlencode(query, doseq=True) if query else "")
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(url, data=data, method=http, headers={"Authorization": f"Bearer {self.token()}",
                                                                           **({"Content-Type": "application/json"} if data else {})})
        return self._send(req)

    # ---- reads (1 unit each)
    def channel(self) -> dict:
        r = self.call("channels.list", "GET", "/channels", {"part": "snippet,statistics,contentDetails", "mine": "true"})
        return (r.get("items") or [{}])[0]

    def uploads(self, playlist_id: str, max_results: int = 50) -> list[dict]:
        r = self.call("playlistItems.list", "GET", "/playlistItems", {"part": "snippet,contentDetails", "playlistId": playlist_id,
                                                                     "maxResults": max_results})
        return r.get("items", [])

    def playlists(self, max_pages: int = 4) -> list[dict]:
        """The channel's own playlists (playlists.list mine=true, 1 unit a page of 50): [{"id", "title"}]."""
        out, token = [], ""
        for _ in range(max_pages):
            q = {"part": "snippet", "mine": "true", "maxResults": 50}
            if token:
                q["pageToken"] = token
            r = self.call("playlists.list", "GET", "/playlists", q)
            out += [{"id": i.get("id", ""), "title": (i.get("snippet") or {}).get("title", "")} for i in r.get("items", []) if i.get("id")]
            token = r.get("nextPageToken", "")
            if not token:
                break
        return out

    def videos(self, ids: list[str]) -> list[dict]:
        if not ids:
            return []
        r = self.call("videos.list", "GET", "/videos", {"part": "snippet,status,statistics,contentDetails", "id": ",".join(ids[:50])})
        return r.get("items", [])

    def analytics(self, start: str, end: str, metrics: str, dimensions: str = "", filters: str = "", sort: str = "",
                  max_results: int = 200) -> dict:
        q = {"ids": "channel==MINE", "startDate": start, "endDate": end, "metrics": metrics}
        for k, v in (("dimensions", dimensions), ("filters", filters), ("sort", sort)):
            if v:
                q[k] = v
        if dimensions:
            q["maxResults"] = max_results
        return self.call("analytics.query", "GET", "", q, base=ANALYTICS)

    # ---- writes (only from the senders, after the owner's yes)
    def insert_video(self, path: Path, snippet: dict, status: dict, notify: bool = False) -> dict:
        """Resumable upload (videos.insert). status: privacyStatus, publishAt (needs private), selfDeclaredMadeForKids,
        containsSyntheticMedia. Returns the video resource plus 'audit_locked' when Google forced it private."""
        self.quota.take("videos.insert", self.now)
        body = {"snippet": snippet, "status": status}
        size = Path(path).stat().st_size
        q = urllib.parse.urlencode({"uploadType": "resumable", "part": "snippet,status", "notifySubscribers": str(notify).lower()})
        req = urllib.request.Request(f"{UPLOAD}/videos?{q}", data=json.dumps(body).encode(), method="POST",
                                     headers={"Authorization": f"Bearer {self.token()}", "Content-Type": "application/json; charset=UTF-8",
                                              "X-Upload-Content-Length": str(size), "X-Upload-Content-Type": "video/*"})
        try:
            with _urlopen(req, timeout=120) as r:
                loc = r.headers.get("Location", "")
        except urllib.error.HTTPError as e:
            raise ApiError(f"HTTP {e.code} upload start refused", e.code, "upload_start") from None
        except (urllib.error.URLError, TimeoutError, OSError) as e:        # no session URL: nothing was made
            raise ApiError(f"network at upload start: {type(e).__name__}", 0, "upload_start") from None
        if not loc:
            raise ApiError("no resumable upload URL in Google's answer", 0, "upload_start")
        res: dict = {}
        with open(path, "rb") as fh:
            sent = 0
            while True:
                chunk = fh.read(CHUNK)
                end = sent + len(chunk) - 1
                hdr = {"Content-Length": str(len(chunk)), "Content-Range": f"bytes {sent}-{end}/{size}" if chunk else f"bytes */{size}"}
                r = urllib.request.Request(loc, data=chunk, method="PUT", headers=hdr)
                try:
                    with _urlopen(r, timeout=600) as resp:
                        res = json.loads(resp.read() or b"{}")
                        break
                except urllib.error.HTTPError as e:
                    if e.code == 308:                         # resume incomplete: next chunk
                        sent = end + 1
                        if not chunk:
                            break
                        continue
                    raise ApiError(f"HTTP {e.code} during upload", e.code, "upload") from None
                except (urllib.error.URLError, TimeoutError, OSError) as e:   # the answer may be lost: Google may have the video
                    raise ApiError(f"network during upload: {type(e).__name__}: {str(e)[:100]}", 0, "network") from None
        got = res.get("status", {}) or {}
        want_priv = status.get("privacyStatus", "private")
        locked = (want_priv != "private" and got.get("privacyStatus") == "private") or \
                 (bool(status.get("publishAt")) and not got.get("publishAt"))
        res["audit_locked"] = bool(locked and res.get("id"))
        return res

    def set_thumbnail(self, video_id: str, path: Path) -> dict:
        self.quota.take("thumbnails.set", self.now)
        ctype = "image/png" if str(path).lower().endswith(".png") else "image/jpeg"
        req = urllib.request.Request(f"{UPLOAD}/thumbnails/set?videoId={urllib.parse.quote(video_id)}", data=Path(path).read_bytes(),
                                     method="POST", headers={"Authorization": f"Bearer {self.token()}", "Content-Type": ctype})
        return self._send(req)

    def insert_caption(self, video_id: str, path: Path, language: str, name: str = "") -> dict:
        self.quota.take("captions.insert", self.now)
        boundary = uuid.uuid4().hex
        meta = json.dumps({"snippet": {"videoId": video_id, "language": language, "name": name, "isDraft": False}})
        body = (f"--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{meta}\r\n"
                f"--{boundary}\r\nContent-Type: application/octet-stream\r\n\r\n").encode() + Path(path).read_bytes() + f"\r\n--{boundary}--\r\n".encode()
        req = urllib.request.Request(f"{UPLOAD}/captions?uploadType=multipart&part=snippet", data=body, method="POST",
                                     headers={"Authorization": f"Bearer {self.token()}", "Content-Type": f"multipart/related; boundary={boundary}"})
        return self._send(req)

    def in_playlist(self, playlist_id: str, video_id: str) -> bool:
        """Is the video already in the playlist (a lost answer of an earlier insert)? 1 unit."""
        r = self.call("playlistItems.list", "GET", "/playlistItems", {"part": "id", "playlistId": playlist_id, "videoId": video_id, "maxResults": 5})
        return bool(r.get("items"))

    def has_caption(self, video_id: str) -> bool:
        """Does the video already have a caption track we uploaded (a lost answer of an earlier insert)? 50 units."""
        r = self.call("captions.list", "GET", "/captions", {"part": "snippet", "videoId": video_id})
        return any((i.get("snippet") or {}).get("trackKind", "standard") != "asr" for i in r.get("items", []))

    def add_to_playlist(self, playlist_id: str, video_id: str) -> dict:
        return self.call("playlistItems.insert", "POST", "/playlistItems", {"part": "snippet"},
                         {"snippet": {"playlistId": playlist_id, "resourceId": {"kind": "youtube#video", "videoId": video_id}}})


def get(env: dict, path: str, params: dict | None = None, ig: Path | None = None, **_) -> dict:
    """The engine's api hook, same contract as Instagram's graph.get(env, path, params): one GET on the Data API.
    Returns the JSON, or {"error": {...}} (never raises) (VERIFY_YT B11)."""
    try:
        c = Client(env or {}, ig or Path("."))
        return c.call(path.strip("/").replace("/", ".") + ".list", "GET", "/" + path.strip("/"), params or {})
    except (ApiError, QuotaRefused) as e:
        return {"error": {"message": str(e)[:200], "reason": getattr(e, "reason", "")}}


def iso_z(t: datetime) -> str:
    return t.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
