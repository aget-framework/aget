"""Synthetic receiver used only for adaptation tests."""

LABEL = "base"


def unrelated_value():
    return LABEL


def test_wind_down_preserves_verified_denominator_and_skips(monkeypatch):
    monkeypatch.setattr(wd if hasattr(wd, 'run_health_process') else wd.subprocess, 'run_health_process' if hasattr(wd, 'run_health_process') else 'run', lambda *args, **kwargs:
        None)
