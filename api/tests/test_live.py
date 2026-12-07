import asyncio

from app.workflow import live, stream


def test_new_viewer_gets_state_first_then_events():
    async def go():
        live.publish("AUTH-L1", "browser_started", {"session_id": 7, "portal": "northwind", "url": "u"})
        live.publish("AUTH-L1", "browser_frame", {"data": "f1"})
        w = live.watch("AUTH-L1", running=True)
        first = await anext(w)
        live.publish("AUTH-L1", "browser_step", {"n": 1, "action": "open"})
        second = await anext(w)
        await w.aclose()
        return first, second

    (name, data), second = asyncio.run(go())
    assert name == "state" and data["running"] and data["frame"] == "f1"
    assert data["browser"]["session_id"] == 7 and data["browser"]["status"] == "running"
    assert second == ("browser_step", {"n": 1, "action": "open"})


def test_slow_viewer_skips_frames_but_keeps_steps():
    async def go():
        w = live.watch("AUTH-L2", running=False)
        await anext(w)  # state
        for i in range(live.MAX_QUEUED_FRAMES + 20):
            live.publish("AUTH-L2", "browser_frame", {"data": str(i)})
        live.publish("AUTH-L2", "browser_step", {"n": 1})
        got = [await anext(w) for _ in range(live.MAX_QUEUED_FRAMES + 1)]
        await w.aclose()
        return got

    got = asyncio.run(go())
    assert sum(1 for e in got if e[0] == "browser_frame") == live.MAX_QUEUED_FRAMES
    assert got[-1] == ("browser_step", {"n": 1})


def test_start_run_refuses_a_busy_case():
    stream.RUNNING.add("AUTH-L3")
    try:
        async def go():
            return stream.start_run("AUTH-L3")
        assert asyncio.run(go()) is False
    finally:
        stream.RUNNING.discard("AUTH-L3")
