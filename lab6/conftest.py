"""Lets `pytest` run every lab together, and gives Lab 6's tests a throwaway regtest node."""
import itertools
import shutil
import sys
from pathlib import Path

import pytest

for name in ("blockchain", "merkle", "transactions", "nonce_reuse", "node", "regtest", "utxo", "script",
             "header", "economics", "hdwallet", "multisig", "explorer", "utxo_tools"):
    sys.modules.pop(name, None)
sys.path.insert(0, str(Path(__file__).parent))

from regtest import Regtest  # noqa: E402

_ids = itertools.count(1)


@pytest.fixture(scope="session")
def node():
    """A private regtest node; the 'bank' wallet owns mature coins to fund each test."""
    if not shutil.which("bitcoind"):
        pytest.skip("bitcoind is not installed (it is in the course Codespace)")
    with Regtest() as n:
        n.rpc().createwallet("bank")
        bank = n.wallet("bank")
        bank.generatetoaddress(110, bank.getnewaddress())
        yield n


@pytest.fixture
def officers(node):
    """Fresh wallets for one test: three treasury officers and an outsider."""
    k = next(_ids)
    names = [f"{who}{k}" for who in ("leila", "karim", "nour", "mallory")]
    for nm in names:
        node.rpc().createwallet(nm)
    return [node.wallet(nm) for nm in names]
