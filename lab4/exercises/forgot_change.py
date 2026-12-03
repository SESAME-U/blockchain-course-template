"""Exercise for Q2: what happens when a wallet forgets the change output?

Builds a payment of 1 BTC from a 50 BTC coin with NO change output, then tries to broadcast it twice:
once with Bitcoin Core's default safety limit, once with the limit switched off.
Run with: python lab4/exercises/forgot_change.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from regtest import Regtest, RPCError  # noqa: E402
from utxo import fee_sats, to_btc  # noqa: E402

with Regtest() as node:
    rpc, imen, sami = node.rpc(), node.wallet("imen"), node.wallet("sami")
    imen.generatetoaddress(101, imen.getnewaddress())
    coin = imen.listunspent()[0]
    raw = imen.createrawtransaction([{"txid": coin["txid"], "vout": coin["vout"]}],
                                    [{sami.getnewaddress(): "1.00000000"}])     # where is the change?
    signed = imen.signrawtransactionwithwallet(raw)["hex"]
    vsize = rpc.decoderawtransaction(signed)["vsize"]
    print(f"input 50 BTC, output 1 BTC, vsize {vsize} vB: the fee would be 49 BTC")
    try:
        rpc.sendrawtransaction(signed)
    except RPCError as e:
        print(f"sendrawtransaction (default maxfeerate): REFUSED ({e.message})")
    txid = rpc.sendrawtransaction(signed, 0)  # maxfeerate=0 turns the safety check off
    imen.generatetoaddress(1, imen.getnewaddress())
    block = rpc.getblock(rpc.getbestblockhash(), 2)
    reward = sum(o["value"] for o in block["tx"][0]["vout"])
    print(f"sendrawtransaction (maxfeerate=0): accepted, fee = {to_btc(fee_sats(rpc, txid))} BTC")
    print(f"the miner of the next block collected {reward} BTC: 50 subsidy + 49 BTC of Imen's money")
