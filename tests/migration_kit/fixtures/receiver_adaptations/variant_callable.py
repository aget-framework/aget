"""Synthetic selector with a named replacement callable."""


def fake_run(*args, **kwargs):
    return None


def test_wind_down_preserves_verified_denominator_and_skips(monkeypatch):
    monkeypatch.setattr(wd.subprocess, 'run', fake_run)
