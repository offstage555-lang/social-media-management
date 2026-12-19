from smm.collector import due_snapshots


def test_due_snapshots():
    assert due_snapshots(10, set()) == []
    assert due_snapshots(30, set()) == [24]
    assert due_snapshots(80, {24}) == [72]
    assert due_snapshots(200, {24, 72, 168}) == []
