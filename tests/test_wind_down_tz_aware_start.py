"""wind_down.py: a session start stored with a UTC offset no longer crashes the wind-down (v3.38.0 pre-tag proof).

`now` is naive (datetime.now()); `.aget/session_state.json` may store `current_session.started` with an offset (an
agent stamping 2026-10-24T20:46:58-07:00). Subtracting the two raised TypeError, which the `except ValueError` did not
catch, so the whole wind-down failed. The duration is now computed in a common frame; an unparseable start is still
skipped."""
import importlib.util
import json
from datetime import datetime, timedelta
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/wind_down.py"
spec = importlib.util.spec_from_file_location("wind_down_tz_aware_start", SCRIPT)
WD = importlib.util.module_from_spec(spec)
spec.loader.exec_module(WD)


@pytest.fixture
def agent(tmp_path, monkeypatch):
    (tmp_path / ".aget").mkdir()
    (tmp_path / "scripts").mkdir()
    monkeypatch.setenv("HOME", str(tmp_path))
    return tmp_path


def state(agent, started):
    (agent / ".aget/session_state.json").write_text(json.dumps({"current_session": {"started": started}}))


@pytest.mark.parametrize("aware", [True, False])
def test_duration_from_a_start_with_or_without_an_offset(agent, aware):
    start = datetime.now() - timedelta(minutes=5)
    started = start.astimezone().isoformat() if aware else start.isoformat()
    state(agent, started)
    data = WD.get_wind_down_data(agent, skip_health=True)
    assert data["session"]["started"] == started
    assert 290 <= data["session"]["duration_seconds"] <= 330


def test_a_start_in_another_offset_is_the_same_instant(agent):
    start = (datetime.now().astimezone() - timedelta(minutes=5)).astimezone(
        __import__("datetime").timezone(timedelta(hours=9)))
    state(agent, start.isoformat())
    data = WD.get_wind_down_data(agent, skip_health=True)
    assert 290 <= data["session"]["duration_seconds"] <= 330


def test_an_unparseable_start_is_skipped(agent):
    state(agent, "not a time")
    data = WD.get_wind_down_data(agent, skip_health=True)
    assert data["session"]["duration_seconds"] is None
