"""Lets `pytest` run every lab together: Lab 9's Python lives in lab9/py."""
import sys
from pathlib import Path

for name in ("amm",):
    sys.modules.pop(name, None)
sys.path.insert(0, str(Path(__file__).parent))
