"""Lets `pytest` run every lab together: each lab has its own blockchain.py."""
import sys
from pathlib import Path

for name in ("blockchain", "merkle", "transactions", "nonce_reuse", "node"):
    sys.modules.pop(name, None)
sys.path.insert(0, str(Path(__file__).parent))
