"""The one helper for a short limit that races a process's start (decision 108): the limit a test gives a call counts from the
call's child's own word that it is ready, its marker written, never from its start; never a longer limit, which only makes the
race rarer. The module under test gets, for the test alone, a `subprocess` whose Popen returns once the marker exists, the child
ended, or the wait passed; everything else is the real module's."""
import time
from pathlib import Path


class _Started:
    """A module's `subprocess`, its Popen waiting for the child's marker; the rest the real module's."""

    def __init__(self, real, marker, wait):
        self._real = real
        marker = Path(marker)

        class Popen(real.Popen):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                deadline = time.monotonic() + wait
                while not marker.exists() and self.poll() is None and time.monotonic() < deadline:
                    time.sleep(0.01)
        self.Popen = Popen

    def __getattr__(self, name):
        return getattr(self._real, name)


def ready_first(monkeypatch, module, marker, wait=10.0):
    """`module`'s calls start their limit once their child has written `marker`."""
    monkeypatch.setattr(module, "subprocess", _Started(module.subprocess, marker, wait))
