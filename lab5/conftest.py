"""Lets `pytest` run every lab together, and gives Lab 5's tests a throwaway regtest node."""
import shutil
import sys
from pathlib import Path

import pytest

for name in ("blockchain", "merkle", "transactions", "nonce_reuse", "node", "regtest", "utxo", "script",
             "header", "economics"):
    sys.modules.pop(name, None)
sys.path.insert(0, str(Path(__file__).parent))

from regtest import Regtest  # noqa: E402


@pytest.fixture(scope="session")
def node():
    """A private regtest node with 151 blocks: one past regtest's first halving at height 150."""
    if not shutil.which("bitcoind"):
        pytest.skip("bitcoind is not installed (it is in the course Codespace)")
    with Regtest() as n:
        w = n.wallet("imen")
        w.generatetoaddress(151, w.getnewaddress())
        yield n
