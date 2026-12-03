"""Lab 6: reading transactions the way a block explorer, or a chain analyst, does (starter).

normalize() accepts either Bitcoin Core's getrawtransaction(txid, 2) or the JSON of a mempool.space /
Blockstream Esplora /api/tx/<txid> call, and returns one simple shape:
    {"txid", "vsize", "fee", "inputs": [{"type", "value", "address", "witness_script"}], "outputs": [{"type", "value", "address"}]}
Values are in satoshis. Types are short names: p2pkh, p2sh, p2wpkh, p2wsh, p2tr, op_return, other.
"""
from __future__ import annotations

from utxo_tools import to_sats

_CORE = {"pubkeyhash": "p2pkh", "scripthash": "p2sh", "witness_v0_keyhash": "p2wpkh",
         "witness_v0_scripthash": "p2wsh", "witness_v1_taproot": "p2tr", "nulldata": "op_return", "pubkey": "p2pk"}
_ESPLORA = {"p2pkh": "p2pkh", "p2sh": "p2sh", "v0_p2wpkh": "p2wpkh", "v0_p2wsh": "p2wsh", "v1_p2tr": "p2tr",
            "op_return": "op_return", "p2pk": "p2pk"}


# ---- provided ---------------------------------------------------------------------------------------
def normalize(tx: dict, rpc=None) -> dict:
    """With Bitcoin Core input, pass rpc so the witness script of P2WSH inputs can be decoded."""
    if "is_coinbase" in tx["vin"][0]:  # Esplora / mempool.space
        ins = [{"type": _ESPLORA.get(v["prevout"]["scriptpubkey_type"], "other") if v.get("prevout") else "coinbase",
                "value": v["prevout"]["value"] if v.get("prevout") else 0,
                "address": (v.get("prevout") or {}).get("scriptpubkey_address"),
                "witness_script": v.get("inner_witnessscript_asm")} for v in tx["vin"]]
        outs = [{"type": _ESPLORA.get(o["scriptpubkey_type"], "other"), "value": o["value"],
                 "address": o.get("scriptpubkey_address")} for o in tx["vout"]]
        return {"txid": tx["txid"], "vsize": (tx["weight"] + 3) // 4, "fee": tx["fee"], "inputs": ins, "outputs": outs}
    ins = []
    for v in tx["vin"]:
        if "coinbase" in v:
            ins.append({"type": "coinbase", "value": 0, "address": None, "witness_script": None})
            continue
        prevout = v.get("prevout")
        if prevout is None:  # unconfirmed: Core has no undo data yet, so look the previous output up
            if rpc is None:
                raise ValueError("unconfirmed transaction: pass rpc so its inputs can be looked up")
            prevout = rpc.getrawtransaction(v["txid"], True)["vout"][v["vout"]]
            v = {**v, "prevout": prevout}
        spk = prevout["scriptPubKey"]
        script_asm = None
        if spk["type"] == "witness_v0_scripthash" and rpc is not None and v.get("txinwitness"):
            script_asm = rpc.decodescript(v["txinwitness"][-1])["asm"]
        ins.append({"type": _CORE.get(spk["type"], "other"), "value": to_sats(v["prevout"]["value"]),
                    "address": spk.get("address"), "witness_script": script_asm})
    outs = [{"type": _CORE.get(o["scriptPubKey"]["type"], "other"), "value": to_sats(o["value"]),
             "address": o["scriptPubKey"].get("address")} for o in tx["vout"]]
    fee = sum(i["value"] for i in ins) - sum(o["value"] for o in outs) if ins[0]["type"] != "coinbase" else 0
    return {"txid": tx["txid"], "vsize": tx["vsize"], "fee": fee, "inputs": ins, "outputs": outs}


# ---- Step 5: what you write -----------------------------------------------------------------------
def multisig_policy(witness_script_asm: str | None) -> tuple[int, int] | None:
    """(m, n) for an m-of-n OP_CHECKMULTISIG script, else None.

    Accept both spellings: Bitcoin Core writes "2 02ab.. 03cd.. 03ef.. 3 OP_CHECKMULTISIG",
    Esplora writes "OP_PUSHNUM_2 OP_PUSHBYTES_33 02ab.. ... OP_PUSHNUM_3 OP_CHECKMULTISIG".
    """
    # TODO Step 5: drop OP_PUSHBYTES_ tokens, read m and n (with or without OP_PUSHNUM_), check the key count
    raise NotImplementedError


# ---- Step 6 (stretch) ----------------------------------------------------------------------------
def change_guess(tx: dict) -> tuple[int | None, str]:
    """Guess which output of a normalized two-output payment is the change. Return (index or None, reason).

    Two common heuristics, in this order:
      1. script type: if exactly one output has the same type as ALL the inputs, it is probably the change;
      2. round amount: if exactly one output is a round number of sats (a multiple of 100,000), the OTHER is the change.
    Anything else: (None, "ambiguous").
    """
    # TODO Step 6 (stretch)
    raise NotImplementedError


def describe(tx: dict) -> str:
    """Provided: a short human-readable summary of a normalized transaction."""
    lines = [f"txid {tx['txid']}", f"vsize {tx['vsize']} vB, fee {tx['fee']} sats"
             + (f" ({tx['fee'] / tx['vsize']:.2f} sat/vB)" if tx["vsize"] else "")]
    for k, i in enumerate(tx["inputs"]):
        pol = multisig_policy(i.get("witness_script"))
        lines.append(f"  in  {k}: {i['type']:<8} {i['value']:>15,} sats" + (f"  {pol[0]}-of-{pol[1]} multisig" if pol else ""))
    for k, o in enumerate(tx["outputs"]):
        lines.append(f"  out {k}: {o['type']:<8} {o['value']:>15,} sats  {o['address'] or ''}")
    idx, why = change_guess(tx)
    lines.append(f"  change guess: {'output ' + str(idx) if idx is not None else 'none'} ({why})")
    return "\n".join(lines)
