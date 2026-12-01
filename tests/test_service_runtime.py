"""Collector supervision: retries with growing delays, and no overlap when a collector restarts."""
import asyncio
import unittest
from unittest.mock import patch

from backend import service_runtime as sr


def reset_state():
    sr._factories.clear()
    sr._tasks.clear()
    sr._states.clear()
    sr._lock = None
    sr._stopping = False
    sr._stop_event.clear()


async def let_tasks_run(rounds=3):
    for _ in range(rounds):
        await asyncio.sleep(0)


class SupervisionTests(unittest.TestCase):
    def setUp(self):
        reset_state()
        self.addCleanup(reset_state)
        self.events = []
        patcher = patch.object(
            sr, "_event", side_effect=lambda level, name, message: self.events.append((level, name)))
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_failures_retry_with_doubling_delay_capped_at_five_minutes(self):
        sr._states["collector"] = {"state": "starting", "started_at": None, "error": None, "restarts": 0}
        attempts, sleeps = [], []

        async def failing():
            attempts.append(1)
            raise ConnectionError("dropped")

        async def fake_sleep(seconds):
            sleeps.append(seconds)
            if len(sleeps) == 6:
                sr._stopping = True

        async def run():
            with patch.object(sr.asyncio, "sleep", side_effect=fake_sleep):
                await sr._supervise("collector", failing)

        asyncio.run(run())
        self.assertEqual(sleeps, [10, 20, 40, 80, 160, 300])
        self.assertEqual(len(attempts), 6)
        state = sr._states["collector"]
        self.assertEqual((state["state"], state["failures"], state["error"]),
                         ("retrying", 6, "ConnectionError"))
        self.assertEqual(self.events, [("warning", "collector")] * 6)

    def test_restart_cancels_the_old_worker_before_starting_a_new_one(self):
        log = []

        async def worker():
            log.append("start")
            try:
                await asyncio.sleep(3600)
            except asyncio.CancelledError:
                log.append("cancelled")
                raise

        async def run():
            sr.start({"collector": worker})
            await let_tasks_run()
            await sr.restart(["collector"])
            await let_tasks_run()
            self.assertEqual(log, ["start", "cancelled", "start"])
            await sr.stop()

        asyncio.run(run())
        self.assertEqual(sr._tasks, {})
        self.assertEqual(sr._states["collector"]["restarts"], 1)


if __name__ == "__main__":
    unittest.main()
