"""V340-09: a second wind-down in the same minute must not overwrite the earlier session record.

Before the fix `create_session_file` named the record `session_YYYY-MM-DD_HHMM.md` and wrote it with
`write_text`, so a second close inside one minute silently replaced the first (small data loss).
Now the name is claimed by exclusive create and a clash takes the next free suffix (`_2`, `_3`, ...).

Both polarities: the first close keeps the bare name and its exact bytes; later closes keep their own.
"""

import importlib.util
import pathlib
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location("wind_down_same_minute_test", str(ROOT / "scripts" / "wind_down.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FrozenClock(datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 12, 10, 23, 17)


def _freeze(monkeypatch):
    wd = _load()
    monkeypatch.setattr(wd, "datetime", FrozenClock)
    return wd


def test_same_minute_closes_each_keep_their_record(tmp_path, monkeypatch):
    """requirement-pending: no requirement ID exists yet for the same-minute session-record rule (V340-09)"""
    wd = _freeze(monkeypatch)

    def close(note):
        return tmp_path / wd.create_session_file(tmp_path, {"handoff_notes": note})

    first = close("earlier sitting")
    assert first.name == "session_2026-12-10_2317.md"
    original = first.read_bytes()
    notes = ["second sitting", "third sitting", "fourth sitting"]
    with ThreadPoolExecutor(max_workers=len(notes)) as pool:
        paths = list(pool.map(close, notes))
    assert first.read_bytes() == original, "the earlier record was overwritten"
    assert {p.stem for p in paths} == {f"{first.stem}_{n}" for n in (2, 3, 4)}
    for path, note in zip(paths, notes):
        text = path.read_text()
        assert f"session_id: {path.stem}\n" in text
        assert f"## Notes\n\n{note}\n" in text


def test_existing_record_with_foreign_content_is_never_touched(tmp_path, monkeypatch):
    """requirement-pending: no requirement ID exists yet for the same-minute session-record rule (V340-09)"""
    wd = _freeze(monkeypatch)
    sessions = tmp_path / "sessions"
    sessions.mkdir()
    existing = sessions / "session_2026-12-10_2317.md"
    existing.write_bytes(b"hand-written record, not produced by wind_down\n")
    rel = wd.create_session_file(tmp_path, {"handoff_notes": "new"})
    assert rel == "sessions/session_2026-12-10_2317_2.md"
    assert existing.read_bytes() == b"hand-written record, not produced by wind_down\n"


def test_failed_write_removes_its_partial_file_and_returns_none(tmp_path, monkeypatch):
    """requirement-pending: no requirement ID exists yet for the same-minute session-record rule (V340-09)"""
    wd = _freeze(monkeypatch)
    real_open = pathlib.Path.open

    class BrokenStream:
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def write(self, text):
            raise OSError("disk full")

    def fake_open(self, mode="r", *args, **kwargs):
        if mode == "x" and self.parent.name == "sessions":
            real_open(self, mode, *args, **kwargs).close()  # the file exists, as after a partial write
            return BrokenStream()
        return real_open(self, mode, *args, **kwargs)

    monkeypatch.setattr(pathlib.Path, "open", fake_open)
    assert wd.create_session_file(tmp_path, {"handoff_notes": "x"}) is None
    assert not list((tmp_path / "sessions").glob("session_*.md"))


def test_failed_write_returns_none_even_when_cleanup_fails(tmp_path, monkeypatch):
    """requirement-pending: no requirement ID exists yet for the same-minute session-record rule (V340-09)"""
    wd = _freeze(monkeypatch)
    real_open, real_unlink = pathlib.Path.open, pathlib.Path.unlink

    class BrokenStream:
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def write(self, text):
            raise OSError("disk full")

    def fake_open(self, mode="r", *args, **kwargs):
        if mode == "x" and self.parent.name == "sessions":
            real_open(self, mode, *args, **kwargs).close()
            return BrokenStream()
        return real_open(self, mode, *args, **kwargs)

    def failing_unlink(self, missing_ok=False):
        if self.parent.name == "sessions":
            raise OSError("read-only folder")
        return real_unlink(self, missing_ok=missing_ok)

    monkeypatch.setattr(pathlib.Path, "open", fake_open)
    monkeypatch.setattr(pathlib.Path, "unlink", failing_unlink)
    assert wd.create_session_file(tmp_path, {"handoff_notes": "x"}) is None
