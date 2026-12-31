"""Regressions from the full 5-layer test and the V3 final checks (30 Dec 2026)."""
from fb import collab
from smm_core import fileio


def test_v3_a_a_collab_permission_not_written_by_the_owner_command_counts_for_nothing(tmp_path):
    """V3 final ('same idea for any approval file'): a 'granted' row any shell appends to board/fb_collab_permissions.csv
    used to count as the guest's permission; rows now carry the ledger mac and only collab.record writes one."""
    fb = tmp_path / "accounts" / "a" / "facebook"
    (fb / "board").mkdir(parents=True)
    fileio.append_row(fb / collab.PERM, collab.PERM_FIELDS, {"page_id": "123", "guest": "Dana", "status": "granted", "by": "owner",
                                                             "at": "2027-01-04T10:00:00+00:00", "words": "yes"})
    assert "123" not in collab.permissions(fb)
    collab.record(fb, "456", "Dana", "granted", "owner-chat", "yes")
    assert collab.permissions(fb)["456"]["status"] == "granted"
