from lab.canary import StickyRouter


def test_ramp_only_changes_routing_for_new_sessions(monkeypatch):
    router = StickyRouter()
    buckets = {
        "open-ticket": 15, "new-ticket": 15, "open-at-25": 35, "new-at-50": 35,
    }
    monkeypatch.setattr(router, "bucket", buckets.__getitem__)
    router.set_percent(5)
    assert router.assign("open-ticket") == "stable"

    router.set_percent(25)
    assert router.assign("open-ticket") == "stable"
    assert router.assign("new-ticket") == "canary"
    assert router.assign("open-at-25") == "stable"

    router.set_percent(50)
    assert router.assign("open-at-25") == "stable"
    assert router.assign("new-at-50") == "canary"

    router.set_percent(0)
    assert router.assign("new-ticket") == "canary"
    router.end_session("new-ticket")
    assert router.assign("new-ticket") == "stable"


def test_abort_drains_active_canaries_and_routes_new_sessions_to_stable():
    router = StickyRouter()
    router.assign("stable-ticket")
    router.set_percent(100)
    for session in ("ticket-b", "closed-ticket", "ticket-a"):
        assert router.assign(session) == "canary"
    router.end_session("closed-ticket")

    assert router.abort() == ["ticket-a", "ticket-b"]
    assert router.canary_percent == 0
    router.set_percent(100)
    assert router.assign("post-abort-ticket") == "stable"
    assert router.assign("ticket-a") == "canary"
