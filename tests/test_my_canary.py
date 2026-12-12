from lab.canary import StickyRouter


def test_assignment_does_not_change_when_percent_increases():
    router = StickyRouter(salt="test")
    router.set_percent(5)
    session_id = "session-sticky"
    first = router.assign(session_id)
    router.set_percent(100)

    assert router.assign(session_id) == first


def test_abort_drains_canary_and_new_sessions_are_stable():
    router = StickyRouter(salt="test")
    router.set_percent(100)
    assert router.assign("b") == "canary"
    assert router.assign("a") == "canary"

    assert router.abort() == ["a", "b"]
    assert router.assign("c") == "stable"
