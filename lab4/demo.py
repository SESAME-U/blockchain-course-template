"""Lab 4 demo: coins, change, fees and a double spend, on a throwaway regtest node.

Run with: python lab4/demo.py      (needs your utxo.py from steps 1 to 3)
"""
from regtest import Regtest, RPCError
from utxo import build_payment, fee_rate, fee_sats, to_btc, to_sats, trace_to_coinbase, value_sats


def show_tx(rpc, txid, label):
    tx = rpc.getrawtransaction(txid, True)
    print(f"  {label} {txid[:16]}…  vsize={tx['vsize']} vB  fee={fee_sats(rpc, txid)} sats  ({fee_rate(rpc, txid)} sat/vB)")
    for v in tx["vin"]:
        prev = rpc.getrawtransaction(v["txid"], True)["vout"][v["vout"]]
        print(f"     in : {v['txid'][:16]}…:{v['vout']}  {to_btc(to_sats(prev['value']))} BTC")
    for o in tx["vout"]:
        print(f"     out: {o['n']}  {to_btc(to_sats(o['value']))} BTC  -> {o['scriptPubKey']['address'][:20]}…  ({o['scriptPubKey']['type']})")


with Regtest() as node:
    rpc, imen, sami = node.rpc(), node.wallet("imen"), node.wallet("sami")
    mine = lambda n=1: imen.generatetoaddress(n, imen.getnewaddress())

    print("1. Imen mines 101 blocks")
    mine(101)
    b = imen.getbalances()["mine"]
    print(f"  spendable={b['trusted']} BTC  immature={b['immature']} BTC  UTXOs={len(imen.listunspent())}")

    print("\n2. Imen pays Sami 1.2 BTC with a 1,410 sat fee, from a transaction she builds by hand")
    pay = build_payment(imen, imen.listunspent(), sami.getnewaddress(), 120_000_000, 1_410, imen.getrawchangeaddress())
    txid = rpc.sendrawtransaction(pay)
    show_tx(rpc, txid, "payment")
    mine()
    print(f"  after 1 block: Sami has {sami.getbalance()} BTC; Imen has {len(imen.listunspent())} spendable UTXOs")

    print("\n3. Double spend in the mempool")
    change = [u for u in imen.listunspent() if u["txid"] == txid]
    honest = build_payment(imen, change, sami.getnewaddress(), 50_000_000, 1_410, imen.getrawchangeaddress())
    honest_id = rpc.sendrawtransaction(honest)
    print(f"  Imen pays Sami 0.5 BTC from her change: {honest_id[:16]}… in mempool")
    same_fee = build_payment(imen, change, imen.getnewaddress(), 50_000_000, 1_410, imen.getrawchangeaddress())
    try:
        rpc.sendrawtransaction(same_fee)
        print("  same coins back to Imen, same fee: ACCEPTED")
    except RPCError as e:
        print(f"  same coins back to Imen, same fee: REFUSED ({e.message})")
    bumped = build_payment(imen, change, imen.getnewaddress(), 50_000_000, 5_000, imen.getrawchangeaddress())
    bumped_id = rpc.sendrawtransaction(bumped)
    in_pool = rpc.getrawmempool()
    print(f"  same coins back to Imen, fee 5,000 sats: ACCEPTED, replaces the payment (RBF). "
          f"Sami's tx still in mempool: {honest_id in in_pool}")
    mine()
    print(f"  after 1 block: Sami has {sami.getbalance()} BTC. The 0.5 BTC never arrived.")

    print("\n4. Spending a confirmed coin twice")
    try:
        rpc.sendrawtransaction(honest)
        print("  rebroadcast Sami's payment: ACCEPTED")
    except RPCError as e:
        print(f"  rebroadcast Sami's payment: REFUSED ({e.message})")

    print("\n5. Where did Imen's coins come from?")
    path = trace_to_coinbase(rpc, bumped_id)
    print("  " + "  <-  ".join(t[:10] + "…" for t in path))
    print(f"  {len(path)} transactions; the last one is a coinbase: a block reward Imen mined in step 1.")
