"""Lets `pytest` run every lab together: Lab 10's Python lives in lab10/py."""
import sys
from pathlib import Path

for name in ("compare",):
    sys.modules.pop(name, None)
sys.path.insert(0, str(Path(__file__).parent))
