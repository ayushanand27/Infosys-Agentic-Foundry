"""search_episodes_agentic must return the episodes it finds (it used os without importing it)."""
import importlib.util
from pathlib import Path

_PATH = Path(__file__).resolve().parents[1] / "iaf_agent_skills" / "memory_search.py"
_spec = importlib.util.spec_from_file_location("memory_search_under_test", _PATH)
memory_search = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(memory_search)


def test_found_episodes_are_returned(monkeypatch, tmp_path):
    episode = {"id": "ep1", "skill": "invoice", "_source_file": str(tmp_path / "2026-12-30.jsonl"),
               "_relevance_score": 3}
    monkeypatch.setattr(memory_search, "get_files_to_search", lambda *args, **kwargs: [tmp_path / "2026-12-30.jsonl"])
    monkeypatch.setattr(memory_search, "grep_jsonl_files", lambda **kwargs: [episode])

    results = memory_search.search_episodes_agentic(
        "overdue invoice for vendor", history_path=tmp_path, session_id="s1",
        compute_relevance_fn=lambda *args, **kwargs: 1, expand_keywords=False,
    )

    assert results == [episode]
