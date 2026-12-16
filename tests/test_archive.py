from types import SimpleNamespace

from app import archive


def test_window_includes_the_current_observation_in_the_average():
    window = archive.RecentWindow()

    assert window.observe(10) is None
    assert window.observe(20) is None
    assert window.observe(30) == 20.0


def test_window_keeps_only_new_observations_across_rotations(monkeypatch):
    now = 0.0
    monkeypatch.setattr(archive, "time", SimpleNamespace(monotonic=lambda: now))
    window = archive.RecentWindow()

    assert window.observe(10) is None
    assert window.observe(20) is None

    now += archive.WINDOW_SECONDS
    assert window.observe(30) == 30.0
    assert window.observe(40) is None
    assert window.observe(50) is None
    assert window.observe(60) == 45.0

    now += archive.WINDOW_SECONDS
    assert window.observe(0) is None
    assert window.observe(0) is None
    assert window.observe(0) == 0.0
