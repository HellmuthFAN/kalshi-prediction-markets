"""Where the scripts read and write their working files."""
from pathlib import Path

WORK = Path(__file__).resolve().parents[2] / "work"


def work_path(name):
    """Path to a file in the repo's work/ folder, which is created on first use."""
    WORK.mkdir(exist_ok=True)
    return str(WORK / name)
