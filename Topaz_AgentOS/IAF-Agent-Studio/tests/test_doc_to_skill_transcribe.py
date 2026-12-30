"""Audio/video transcription must return the transcript (it used sys without importing it)."""
import os
import subprocess
import sys
import types

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import routers.doc_to_skill as doc_to_skill  # noqa: E402


def test_transcript_is_returned(monkeypatch):
    class FakeModel:
        def transcribe(self, path, **kwargs):
            return {"language": "en", "segments": [{"start": 0, "end": 65, "text": " Hello team "}]}

    fake_whisper = types.ModuleType("whisper")
    fake_whisper.load_model = lambda name: FakeModel()
    monkeypatch.setitem(sys.modules, "whisper", fake_whisper)
    monkeypatch.setattr(doc_to_skill.shutil, "which", lambda name: "/usr/bin/ffmpeg")
    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: None)
    monkeypatch.setattr(doc_to_skill, "_whisper_model_cache", {})

    text = doc_to_skill._transcribe_audio_video(b"fake audio", ".mp3", "standup.mp3")

    assert text.startswith("# Transcript: standup")
    assert "[00:00] Hello team" in text
    assert "**Duration:** 1m 5s" in text
