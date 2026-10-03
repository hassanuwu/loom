import sys
from pathlib import Path

# Make sure the project root (parent of app/) is importable so
# `from app.main import app` works the same way it does locally.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.main import app  # noqa: E402
