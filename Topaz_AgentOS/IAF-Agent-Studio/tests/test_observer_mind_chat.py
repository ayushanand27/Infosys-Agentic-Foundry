"""Observer "mind" chat must return the live mind's reply (it used time without importing it)."""
import os
import subprocess
import sys
import types

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import routers.observers as observers_router  # noqa: E402


def test_mind_chat_returns_new_reply(monkeypatch):
    fake_runtime = types.ModuleType("observers.runtime")
    fake_runtime._identity_dir = lambda spec: "/tmp/observer-identity"
    fake_runtime._headlong_env = lambda: {}
    fake_runtime._read_console_state = lambda *args, **kwargs: {}
    monkeypatch.setitem(sys.modules, "observers.runtime", fake_runtime)
    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: None)

    old_step = {"step_id": "s1", "type": "message", "from": "watcher", "source": "chat", "content": "old"}
    new_step = {"step_id": "s2", "type": "message", "from": "watcher", "source": "chat", "content": "All quiet"}
    tails = iter([[old_step], [old_step, new_step]])
    monkeypatch.setattr(observers_router, "_read_trajectory_tail", lambda spec, n: next(tails))

    spec = types.SimpleNamespace(name="watcher")
    assert observers_router._observer_mind_chat(spec, "status?", wait=5) == "All quiet"
