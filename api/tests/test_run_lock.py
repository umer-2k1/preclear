import asyncio

from app.workflow import stream


def test_second_run_on_a_busy_case_is_refused():
    stream.RUNNING.add("AUTH-9999")
    try:
        async def collect():
            return [e async for e in stream.run_events("AUTH-9999")]
        events = asyncio.run(collect())
    finally:
        stream.RUNNING.discard("AUTH-9999")
    assert events[0].startswith("event: error") and "already working" in events[0]
    assert events[-1].startswith("event: run_finished")
