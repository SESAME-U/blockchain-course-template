"""Lab 6: a 2-of-3 corporate treasury on Bitcoin Core regtest (starter).

Three officers each keep their own wallet. The treasury itself is a WATCH-ONLY wallet: it knows the
three account xpubs, so it can show the balance and draft payments, but it holds no private key.
A payment moves as a PSBT (BIP 174): drafted by the treasury, signed by two officers, then broadcast.
"""
from __future__ import annotations

from utxo_tools import to_btc


# ---- Step 4: what you write -----------------------------------------------------------------------
def cosigner_key(wallet) -> str:
    """The officer's account key with its origin, as Bitcoin Core writes it: "[fingerprint/84h/1h/0h]tpub...".

    Take the wallet's active, external (not internal) wpkh descriptor from listdescriptors and keep what is
    between "wpkh(" and the "/0/*)" that ends it.
    """
    # TODO Step 4: the active, external wpkh descriptor from listdescriptors, between 'wpkh(' and '/0/*)'
    raise NotImplementedError


def treasury_descriptor(rpc, m: int, keys: list[str], change: bool = False) -> str:
    """wsh(sortedmulti(m, key1/0/*, key2/0/*, ...)) with its checksum. /1/* for the change branch.

    sortedmulti sorts the public keys at each index, so the officers' order doesn't change the address.
    """
    # TODO Step 4: wsh(sortedmulti(m, key/0/*, ...)), /1/* for change; checksum from getdescriptorinfo
    raise NotImplementedError


def sign(wallet, psbt: str) -> str:
    """Add this wallet's signatures to the PSBT, WITHOUT finalizing it, and return the new PSBT."""
    # TODO Step 4: walletprocesspsbt with sign=True, 'ALL', bip32derivs=True, finalize=False
    raise NotImplementedError


def signature_count(rpc, psbt: str) -> int:
    """Signatures collected so far: the smallest number of partial signatures on any input."""
    # TODO Step 4: decodepsbt, then the smallest len(partial_signatures) over the inputs
    raise NotImplementedError


def finalize_and_send(rpc, psbt: str) -> str:
    """Finalize the PSBT and broadcast it. Raise ValueError("not enough signatures") if it is incomplete."""
    # TODO Step 4: finalizepsbt; ValueError('not enough signatures') unless complete; sendrawtransaction
    raise NotImplementedError


# ---- provided ---------------------------------------------------------------------------------------
def create_treasury(node, name: str, m: int, officer_wallets: list) -> object:
    """A blank, watch-only descriptor wallet that tracks the m-of-n treasury (receive and change branches)."""
    rpc = node.rpc()
    keys = [cosigner_key(w) for w in officer_wallets]
    rpc.createwallet(name, True, True)  # disable_private_keys=True, blank=True
    treasury = node.wallet(name)
    result = treasury.importdescriptors([
        {"desc": treasury_descriptor(rpc, m, keys), "active": True, "internal": False, "timestamp": "now"},
        {"desc": treasury_descriptor(rpc, m, keys, change=True), "active": True, "internal": True, "timestamp": "now"},
    ])
    if not all(r["success"] for r in result):
        raise RuntimeError(f"import failed: {result}")
    return treasury


def propose_payment(treasury, to_address: str, amount_sats: int, fee_rate: int = 10) -> str:
    """The treasury drafts a payment: inputs, change and fee chosen by Bitcoin Core. Returns an unsigned PSBT."""
    return treasury.walletcreatefundedpsbt([], [{to_address: str(to_btc(amount_sats))}], 0,
                                           {"fee_rate": fee_rate})["psbt"]
