"""Tests for Bonus B1: StickyRouter canary assignment and abort."""

from lab.canary import StickyRouter


def _find_session_in_bucket(router: StickyRouter, low: int, high: int) -> str:
    i = 0
    while True:
        sid = f"ticket-{i}"
        if low <= router.bucket(sid) < high:
            return sid
        i += 1


def test_sticky_session_survives_percent_changes():
    router = StickyRouter(salt="test-salt")
    sid_low = _find_session_in_bucket(router, 0, 5)
    sid_mid = _find_session_in_bucket(router, 5, 25)

    router.set_percent(5)
    assert router.assign(sid_low) == "canary"
    assert router.assign(sid_mid) == "stable"

    # Increasing canary_percent must not flip an existing stable session to canary.
    router.set_percent(25)
    assert router.assign(sid_mid) == "stable"

    # Decreasing canary_percent must not flip an existing canary session to stable.
    router.set_percent(0)
    assert router.assign(sid_low) == "canary"


def test_abort_drains_existing_and_routes_new_to_stable():
    router = StickyRouter(salt="test-abort")
    c1 = _find_session_in_bucket(router, 0, 20)
    c2 = _find_session_in_bucket(router, 20, 50)
    if c1 == c2:
        c2 = f"{c2}-alt"
    s1 = _find_session_in_bucket(router, 50, 100)

    router.set_percent(50)
    assert router.assign(c1) == "canary"
    assert router.assign(c2) == "canary"
    assert router.assign(s1) == "stable"

    drained = router.abort()
    assert router.aborted is True
    assert router.canary_percent == 0
    assert drained == sorted([c1, c2])

    # Existing canary sessions remain sticky until closed.
    assert router.assign(c1) == "canary"
    assert router.assign(c2) == "canary"

    # New sessions always go to stable even if bucket < 50.
    new_low = _find_session_in_bucket(router, 0, 5)
    if new_low in (c1, c2):
        i = 1000
        while True:
            cand = f"new-ticket-{i}"
            if 0 <= router.bucket(cand) < 5:
                new_low = cand
                break
            i += 1
    assert router.assign(new_low) == "stable"


def test_end_session_releases_assignment():
    router = StickyRouter(salt="test-end")
    sid = _find_session_in_bucket(router, 10, 30)

    router.set_percent(5)
    assert router.assign(sid) == "stable"

    router.set_percent(50)
    assert router.assign(sid) == "stable"

    router.end_session(sid)
    assert router.assign(sid) == "canary"
