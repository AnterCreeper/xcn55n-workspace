from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASE_DIR = ROOT / "release"
OUT_DIR = ROOT / "out"


def ensure_dirs():
    RELEASE_DIR.mkdir(exist_ok=True)
    OUT_DIR.mkdir(exist_ok=True)
