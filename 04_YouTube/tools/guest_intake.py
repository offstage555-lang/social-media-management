#!/usr/bin/env python3
"""Add a CONFIRMED guest (the owner's words, through CUE). Python only; no network call of any kind.

    python3 04_YouTube/tools/guest_intake.py --account A --name "Full Name" --linkedin https://www.linkedin.com/in/<id>
        [--company "..."] [--role "..."] [--record-date YYYY-MM-DD] [--notes "..."] [--confirmed-by "<owner's words>"]
    python3 04_YouTube/tools/guest_intake.py --account A --list          every guest and where its pipeline stands

Writes accounts/A/youtube/inputs/guests/<slug>.md and copies the owner's own files about the guest from the guest
inbox (config.json "guest_inbox", or INPUT/04_GUESTS/<slug>/ next to the video inbox). The LinkedIn URL is kept as an
identifier only: it is never opened, fetched or scraped (YC-04). The next hourly tick starts the guest research (yt-08),
then the interview script and host prep (yt-09, yt-10) and the review (yt-07).
"""
import argparse
import sys
from pathlib import Path

import _common


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--account", required=True)
    ap.add_argument("--name")
    ap.add_argument("--linkedin")
    ap.add_argument("--company", default="")
    ap.add_argument("--role", default="")
    ap.add_argument("--record-date", default="")
    ap.add_argument("--notes", default="")
    ap.add_argument("--confirmed-by", default="")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args(argv)
    from smm_core import fileio
    from yt import guest
    acc = _common.root() / "accounts" / fileio.check_account(a.account)
    ig = acc / "youtube"
    if a.list:
        for c in guest.cards(ig):
            s = c.stem
            st = ("script reviewed" if guest.reviews_for(ig, s) else "script written" if guest.scripts_for(ig, s)
                  else "researched" if guest.research_for(ig, s) else "waiting for research")
            print(f"{s}\t{guest.card_fields(c).get('recording date', '')}\t{st}")
        return 0
    if not a.name or not a.linkedin:
        ap.error("--name and --linkedin are needed")
    from smm_core import profile
    profile.activate(acc)                                 # the account's timezone for "Added:" (VERIFY_YT B7)
    cfg = fileio.load_config(ig) if (ig / "config.json").exists() else {}
    inbox = cfg.get("guest_inbox") or (str(Path(cfg["video_inbox"]).parent / "04_GUESTS") if cfg.get("video_inbox") else "")
    try:
        card = guest.intake(ig, a.name, a.linkedin, a.company, a.role, a.record_date, a.notes, a.confirmed_by,
                            Path(inbox) if inbox else None)
    except ValueError as e:
        print(f"REFUSED: {e}")
        return 2
    print(f"guest card: {card.relative_to(_common.root()).as_posix()} (research starts at the next hourly tick)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
