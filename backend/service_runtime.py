"""Supervise local collectors and restart them without overlapping old workers."""

from __future__ import annotations

import asyncio
import threading
from datetime import datetime
from zoneinfo import ZoneInfo

from backend import config as C

_factories = {}
_tasks: dict[str, asyncio.Task] = {}
_states: dict[str, dict] = {}
_lock: asyncio.Lock | None = None
_stopping = False
_stop_event = threading.Event()


def stopping() -> bool:
    return _stop_event.is_set()


def wait_for_stop(seconds: float) -> bool:
    return _stop_event.wait(seconds)


def _stamp() -> str:
    return datetime.now(ZoneInfo(C.IST)).isoformat()


def status() -> dict:
    return {
        name: dict(value, task_done=bool(_tasks.get(name) and _tasks[name].done()))
        for name, value in _states.items()
    }


def _event(level: str, name: str, message: str) -> None:
    from backend.collection_monitor import event

    event(level, name, message)


async def _supervise(name, factory):
    failures = 0
    while not _stopping:
        _states[name].update(state="running", started_at=_stamp(), error=None)
        try:
            await factory()
            if _stopping:
                return
            _states[name].update(state="waiting", error=None)
            delay = 60
        except asyncio.CancelledError:
            _states[name]["state"] = "stopped"
            raise
        except Exception as exc:
            failures += 1
            delay = min(300, 10 * 2 ** min(failures - 1, 5))
            _states[name].update(state="retrying", error=type(exc).__name__, failures=failures)
            _event(
                "warning",
                name,
                f"Service interrupted ({type(exc).__name__}); retrying in {delay}s.",
            )
        await asyncio.sleep(delay)


def start(factories: dict) -> None:
    global _lock, _stopping
    if _tasks:
        return
    _lock = asyncio.Lock()
    _stopping = False
    _stop_event.clear()
    _factories.update(factories)
    for name, factory in factories.items():
        _states[name] = {"state": "starting", "started_at": None, "error": None, "restarts": 0}
        _tasks[name] = asyncio.create_task(_supervise(name, factory), name=f"tradesage:{name}")


async def _cancel_and_drain(task: asyncio.Task):
    if not task.done() and not task.cancelling():
        task.cancel()
    waiter = asyncio.gather(task, return_exceptions=True)
    try:
        return (await asyncio.shield(waiter))[0]
    except asyncio.CancelledError:
        # Cancelling the monitor during a restart must not cancel a worker's flush again.
        while not waiter.done():
            try:
                await asyncio.shield(waiter)
            except asyncio.CancelledError:
                continue
        waiter.result()
        raise


async def restart(names: list[str]) -> None:
    if _lock is None or _stopping:
        return
    async with _lock:
        for name in dict.fromkeys(names):
            old = _tasks.get(name)
            if old is None or name not in _factories:
                continue
            result = await _cancel_and_drain(old)
            if isinstance(result, Exception):
                _event(
                    "warning",
                    name,
                    "Previous worker could not finish cleanly; inspect pending records.",
                )
            if _stopping:
                return
            _states[name]["restarts"] += 1
            _tasks[name] = asyncio.create_task(
                _supervise(name, _factories[name]), name=f"tradesage:{name}"
            )
            _event("info", name, "Collector restarted; waiting for its next scheduled observation.")


async def stop() -> None:
    global _stopping
    _stopping = True
    _stop_event.set()
    tasks = dict(_tasks)
    # Stop scheduling everywhere before any worker's durable cleanup is awaited.
    for task in tasks.values():
        if not task.done() and not task.cancelling():
            task.cancel()
    names = ["monitor"] + [name for name in tasks if name != "monitor"]
    for name in names:
        task = tasks.get(name)
        if task is not None:
            result = await _cancel_and_drain(task)
            if isinstance(result, Exception):
                _event("warning", name, f"Shutdown needs inspection ({type(result).__name__}).")
    _tasks.clear()
    _factories.clear()
