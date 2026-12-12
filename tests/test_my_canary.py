"""Unit tests cho Bonus B1: StickyRouter (canary giữ nguyên bundle theo session)."""

from lab.canary import StickyRouter


def test_sticky_assignment_survives_percent_increase():
    """Tăng tỉ lệ canary 5% -> 25% -> 50% không được làm đổi bundle của session đang mở."""
    router = StickyRouter(salt="test-inc")
    router.set_percent(5)

    # Tìm các session có bucket nằm trong [5, 50): lúc 5% là stable, nếu bốc thăm lại ở 50% sẽ bị đổi sang canary.
    sessions = [f"ticket-{i}" for i in range(200)]
    initial = {sid: router.assign(sid) for sid in sessions}
    mid_bucket_sessions = [sid for sid in sessions if 5 <= router.bucket(sid) < 50]
    assert mid_bucket_sessions, "Cần có session nằm trong khoảng bucket [5, 50)"
    assert all(initial[sid] == "stable" for sid in mid_bucket_sessions)

    for pct in (25, 50):
        router.set_percent(pct)
        for sid in sessions:
            assert router.assign(sid) == initial[sid]


def test_sticky_assignment_survives_percent_decrease():
    """Giảm tỉ lệ canary 50% -> 5% không được làm session đang ở canary nhảy về stable giữa chừng."""
    router = StickyRouter(salt="test-dec")
    router.set_percent(50)

    sessions = [f"ticket-{i}" for i in range(200)]
    initial = {sid: router.assign(sid) for sid in sessions}
    canary_sessions = [sid for sid, c in initial.items() if c == "canary"]
    assert canary_sessions

    router.set_percent(5)
    for sid in canary_sessions:
        assert router.assign(sid) == "canary"


def test_abort_drains_canary_and_routes_new_sessions_to_stable():
    """Khi abort: trả danh sách canary đang mở (sắp xếp tăng dần), session mới đi stable, session cũ giữ nguyên đến khi đóng."""
    router = StickyRouter(salt="test-abort")
    router.set_percent(50)

    active = [f"sess-{i:03d}" for i in range(40)]
    assigned = {sid: router.assign(sid) for sid in active}
    expected_canary = sorted(sid for sid, c in assigned.items() if c == "canary")
    assert expected_canary

    draining = router.abort()
    assert draining == expected_canary
    assert router.aborted is True
    assert router.canary_percent == 0

    # Session cũ vẫn giữ cohort cũ (không đổi đột ngột giữa hội thoại)
    for sid in expected_canary:
        assert router.assign(sid) == "canary"

    # Session mới hoàn toàn đi stable
    for i in range(100, 150):
        assert router.assign(f"sess-{i:03d}") == "stable"

    # Sau khi đóng session và mở lại, session đó đi stable
    closed = expected_canary[0]
    router.end_session(closed)
    assert router.assign(closed) == "stable"
