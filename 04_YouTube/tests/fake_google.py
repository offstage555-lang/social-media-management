"""A fake Google (OAuth token endpoint, Data API, resumable upload, Analytics) for yt.api._urlopen. No network."""
import io
import json
import urllib.error
import urllib.parse


class Resp(io.BytesIO):
    def __init__(self, body: bytes, headers: dict | None = None, status: int = 200):
        super().__init__(body)
        self.headers = headers or {}
        self.status = status

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class FakeGoogle:
    def __init__(self, force_private: bool = False):
        self.calls = []
        self.force_private = force_private
        self.uploaded = {}
        self.n = 0
        self.pending = {}

    def __call__(self, req, timeout=60):
        url = req if isinstance(req, str) else req.full_url
        method = "GET" if isinstance(req, str) else req.get_method()
        data = None if isinstance(req, str) else req.data
        self.calls.append((method, url))
        u = urllib.parse.urlparse(url)
        q = dict(urllib.parse.parse_qsl(u.query))
        if "oauth2.googleapis.com/token" in url:
            body = dict(urllib.parse.parse_qsl(data.decode()))
            if body.get("refresh_token") == "BAD":
                raise urllib.error.HTTPError(url, 400, "bad", {}, io.BytesIO(b'{"error": {"status": "invalid_grant", "message": "expired"}}'))
            return Resp(json.dumps({"access_token": "at-1", "expires_in": 3600, "refresh_token": "rt-new"}).encode())
        if u.path.endswith("/upload/youtube/v3/videos") and method == "POST":
            self.n += 1
            meta = json.loads(data)
            loc = f"https://upload.example/session/{self.n}"
            self.pending[loc] = meta
            return Resp(b"", {"Location": loc})
        if url.startswith("https://upload.example/session/"):
            meta = self.pending[url]
            st = dict(meta["status"])
            if self.force_private:
                st = {"privacyStatus": "private"}
            vid = f"vid{self.n}"
            self.uploaded[vid] = {"bytes": len(data or b""), **meta}
            return Resp(json.dumps({"id": vid, "snippet": meta["snippet"], "status": st}).encode())
        if "/thumbnails/set" in url:
            return Resp(json.dumps({"items": [{"default": {"url": "x"}}]}).encode())
        if "/upload/youtube/v3/captions" in url:
            return Resp(json.dumps({"id": "cap1"}).encode())
        if u.path.endswith("/playlistItems") and method == "POST":
            return Resp(json.dumps({"id": "pli1"}).encode())
        if u.path.endswith("/channels"):
            return Resp(json.dumps({"items": [{"id": "UCme", "snippet": {"title": "Testcast"}, "statistics": {"subscriberCount": "120", "viewCount": "5000"},
                                               "contentDetails": {"relatedPlaylists": {"uploads": "UUme"}}}]}).encode())
        if u.path.endswith("/playlists") and method == "GET":          # playlists.list mine=true (paged by 2)
            lists = getattr(self, "playlists", [])
            start = int(q.get("pageToken") or 0)
            page = lists[start:start + 2]
            body = {"items": [{"id": i, "snippet": {"title": n}} for n, i in page]}
            if start + 2 < len(lists):
                body["nextPageToken"] = str(start + 2)
            return Resp(json.dumps(body).encode())
        if u.path.endswith("/playlistItems"):
            return Resp(json.dumps({"items": [{"contentDetails": {"videoId": "vidA"}}, {"contentDetails": {"videoId": "vidB"}}]}).encode())
        if u.path.endswith("/videos"):
            return Resp(json.dumps({"items": [
                {"id": "vidA", "snippet": {"title": "Why a third of new customers leave in week one", "publishedAt": "2026-12-01T13:00:00Z", "description": ""},
                 "contentDetails": {"duration": "PT58M12S"}, "status": {"privacyStatus": "public"}},
                {"id": "vidB", "snippet": {"title": "One setting halved our week-one customer loss", "publishedAt": "2026-12-20T13:00:00Z", "description": "#shorts"},
                 "contentDetails": {"duration": "PT49S"}, "status": {"privacyStatus": "public"}}]}).encode())
        if u.path.endswith("/commentThreads"):
            return Resp(json.dumps({"items": [{"snippet": {"topLevelComment": {"id": f"c-{q.get('videoId')}", "snippet": {
                "authorDisplayName": "viewer", "textDisplay": "How long should onboarding take?", "publishedAt": "2026-12-27T10:00:00Z",
                "authorChannelId": {"value": "UCviewer"}}}}}]}).encode())
        if "youtubeanalytics" in url:
            dims = q.get("dimensions", "")
            if dims == "elapsedVideoTimeRatio":
                rows = [[round(i / 10, 2), round(1 - i / 15, 3), 0.5] for i in range(1, 11)]
                head = ["elapsedVideoTimeRatio", "audienceWatchRatio", "relativeRetentionPerformance"]
            elif dims:
                rows = [["YT_SEARCH", 300, 2000], ["SUGGESTED", 200, 1500]] if dims != "deviceType" else [["TV", 100, 1800], ["MOBILE", 400, 900]]
                head = [dims, "views", "estimatedMinutesWatched"]
            elif "videoThumbnailImpressions" in q.get("metrics", ""):
                head, rows = ["videoThumbnailImpressions", "videoThumbnailImpressionsClickRate"], [[5100, 4.2]]
            else:
                head = q["metrics"].split(",")
                rows = [[420, 380, 4270, 610, 17.1, 22, 5, 3, 6]]
            return Resp(json.dumps({"columnHeaders": [{"name": h} for h in head], "rows": rows}).encode())
        raise AssertionError(f"unexpected call {method} {url}")
