"""Macht die Module im Wurzelordner für die Tests importierbar."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
