#!/usr/bin/env python3
"""Tests for the analytics team on the engine (C-67): numbers blocks, analytics_check.py, gates, hand-offs, E-19 retry.
Run: python3 03_Instagram/install/tests/test_analytics.py   (fake model + offline: no tokens, no network)"""
import csv, datetime as dt, json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent.parent
ACCT = "t1"
sys.path.insert(0, str(KIT / "tools"))
import analytics_check  # noqa: E402
import analytics as A  # noqa: E402

COLS = ["post_id", "permalink", "published_at", "format", "snapshot", "age_hours", "reach", "views", "likes", "comments", "shares", "saves",
        "reposts", "profile_visits", "follows", "avg_watch_s", "skip_rate", "crossposted_views", "facebook_views", "boosted", "source", "note", "pulled_at"]
NOW = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)


def metrics_rows(n_reels=12, n_posts=3):
    out = []
    for i in range(n_reels):
        pulled = NOW - dt.timedelta(days=n_reels - i) if i < n_reels - 1 else NOW - dt.timedelta(hours=2)   # last reel is new
        out.append(dict(post_id=f"r{i}", permalink=f"https://www.instagram.com/reel/r{i}/", published_at=(pulled - dt.timedelta(hours=72)).strftime("%Y-%m-%dT%H:%M:%S+0000"),
                        format="reel", snapshot="S72", age_hours=72, reach=1000, views=1500, likes=40, comments=3, shares=10 if i < n_reels - 1 else 35,
                        saves=8, reposts=0, profile_visits=5, follows=2, avg_watch_s=6.0, skip_rate=0.45, crossposted_views=0, facebook_views=0,
                        boosted="check", source="api", note="", pulled_at=pulled.strftime("%Y-%m-%dT%H:%MZ")))
    for i in range(n_posts):
        out.append(dict(post_id=f"c{i}", permalink=f"https://www.instagram.com/p/c{i}/", published_at=(NOW - dt.timedelta(hours=75)).strftime("%Y-%m-%dT%H:%M:%S+0000"),
                        format="carousel", snapshot="S72", age_hours=72, reach=800, views="not available", likes=30, comments=2, shares=4, saves=20,
                        reposts=0, profile_visits=3, follows=1, avg_watch_s="not available", skip_rate="not available", crossposted_views=0, facebook_views=0,
                        boosted="check", source="api", note="", pulled_at=(NOW - dt.timedelta(hours=3)).strftime("%Y-%m-%dT%H:%MZ")))
    return out


if __name__ == "__main__":
    unittest.main()
