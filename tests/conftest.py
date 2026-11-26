"""The suite out of the owner's list (the expectation of P6, K): every test runs with a home folder and a current folder of
its own, both empty, so that the kit's default terms list, which it takes from the home folder, is never the owner's, and the
scan mode's configuration, which it reads under the current folder, is never the repository's own, in process, in a
subprocess, and in each mutant's copy, which runs this same suite. The output the tests check is so the same on the owner's
machine, where the list exists, and in the CI, where it does not (HM1 to HM4)."""
import pytest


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
