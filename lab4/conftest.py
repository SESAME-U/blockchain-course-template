"""Lets `pytest` run every lab together, and gives Lab 4's tests a throwaway regtest node."""
import shutil
import sys
from pathlib import Path

import pytest

for name in ("blockchain", "merkle", "transactions", "nonce_reuse", "node", "regtest", "utxo", "script"):
    sys.modules.pop(name, None)
sys.path.insert(0, str(Path(__file__).parent))

from regtest import Regtest  # noqa: E402


@pytest.fixture(scope="session")
def node():
    """One private regtest node for the whole test run, deleted afterwards. A 'miner' wallet owns the coins."""
    if not shutil.which("bitcoind"):
        pytest.skip("bitcoind is not installed (it is in the course Codespace)")
    with Regtest() as n:
        n.rpc().createwallet("miner")
        miner = n.wallet("miner")
        miner.generatetoaddress(110, miner.getnewaddress())
        yield n


_count = 0


@pytest.fixture
def funded(node):
    """Fresh wallets for one test: Imen holds three UTXOs of 2.0, 1.0 and 0.5 BTC; Sami holds nothing."""
    global _count
    _count += 1
    rpc = node.rpc()
    imen_name, sami_name = f"imen{_count}", f"sami{_count}"
    rpc.createwallet(imen_name)
    rpc.createwallet(sami_name)
    imen, sami, miner = node.wallet(imen_name), node.wallet(sami_name), node.wallet("miner")
    for amount in ("2.0", "1.0", "0.5"):
        miner.sendtoaddress(imen.getnewaddress(), amount)
    miner.generatetoaddress(1, miner.getnewaddress())
    return node, imen, sami
