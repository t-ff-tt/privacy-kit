"""The suite out of the owner's list (the expectation of P6, K): every test runs with a home folder and a current folder of
its own, both empty, so that the kit's default terms list, which it takes from the home folder, is never the owner's, and the
scan mode's configuration, which it reads under the current folder, is never the repository's own, in process, in a
subprocess, and in each mutant's copy, which runs this same suite. The output the tests check is so the same on the owner's
machine, where the list exists, and in the CI, where it does not (HM1 to HM4)."""
import os
import sys
from pathlib import Path

import pytest

OWN = str(Path(__file__).resolve().parent.parent / ".privacy-kit")


class OwnConfigReached(Exception):
    """A test or a tool, in the test run's process, opened or listed the repository's own `.privacy-kit`."""


def refuse_own_config(event, args):
    """The guard of the class (the expectation of P6, F11): the repository's own configuration, which holds the owner's
    identity, is no data of any test or tool; every test is so the guard, in the test run's process."""
    if event in ("open", "os.listdir", "os.scandir") and args and isinstance(args[0], (str, bytes, os.PathLike)):
        name = os.fsdecode(args[0])
        if not os.path.isabs(name):
            if event == "open" and args[1] is None:  # os.open, with no mode: its name may be relative to a folder's descriptor
                return                                 # (dir_fd, as pytest's clean-up opens its old folders), which the event lacks
            name = os.path.join(os.getcwd(), name)  # the current folder at the moment of the read
        path = os.path.normpath(name)
        if path == OWN or path.startswith(OWN + os.sep):
            raise OwnConfigReached("the repository's own .privacy-kit, reached by a test or a tool")


sys.addaudithook(refuse_own_config)


@pytest.fixture(autouse=True)
def own_home(tmp_path_factory, monkeypatch):
    home = tmp_path_factory.mktemp("home")
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
    return home


@pytest.fixture(autouse=True)
def own_folder(tmp_path_factory, monkeypatch):
    folder = tmp_path_factory.mktemp("folder")
    monkeypatch.chdir(folder)
    return folder
