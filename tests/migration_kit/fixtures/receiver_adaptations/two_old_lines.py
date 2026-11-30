"""Synthetic ambiguous receiver with two exact legacy lines."""


def test_wind_down_preserves_verified_denominator_and_skips(monkeypatch):
    monkeypatch.setattr(wd.subprocess, 'run', lambda *args, **kwargs:
        None)
    monkeypatch.setattr(wd.subprocess, 'run', lambda *args, **kwargs:
        None)
