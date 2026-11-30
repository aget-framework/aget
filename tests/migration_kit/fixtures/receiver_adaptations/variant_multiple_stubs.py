"""Synthetic alternate module spelling and several selector candidates."""


def test_wind_down_preserves_verified_denominator_and_skips(monkeypatch):
    monkeypatch.setattr(wind_down.subprocess, 'run', lambda *args, **kwargs: None)
    monkeypatch.setattr(wd.subprocess, "run", lambda *args, **kwargs: None)
    monkeypatch.setattr(wd.subprocess, 'run', lambda *args, **kwargs: None)
