"""Synthetic receiver used only for adaptation tests."""

LABEL = "base"


def unrelated_value():
    return LABEL


def test_wind_down_preserves_verified_denominator_and_skips(monkeypatch):
    monkeypatch.setattr(wd.subprocess, 'run', lambda *args, **kwargs:
        None)
