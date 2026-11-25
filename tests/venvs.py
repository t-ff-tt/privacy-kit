"""The tests' own installation of the kit: a venv with no pip, made in a test's temporary folder,
whose only addition is a .pth file that puts a `src/` folder on its path (the expectation of P3).
Its Python runs the kit as the hooks do, `python -I -m privacy_kit`; it takes 3 ms to make."""
import venv
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"


def make_venv(folder, src=SRC):
    """The venv's Python, whose `privacy_kit` is the one under `src`."""
    venv.EnvBuilder(with_pip=False, symlinks=True).create(folder)
    site = next(Path(folder).glob("lib/python3*/site-packages"))
    (site / "kit_src.pth").write_text(f"{src}\n")
    return Path(folder) / "bin" / "python"
