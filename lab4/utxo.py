"""Lab 4: UTXOs on a real Bitcoin node (starter).

Every function takes an RPC client from regtest.py. Amounts inside this module are integers in
satoshis. Bitcoin Core speaks BTC with 8 decimals; convert at the edge, never with float.
"""
from __future__ import annotations

from decimal import Decimal

SATS_PER_BTC = 100_000_000
DUST_LIMIT = 294  # smallest P2WPKH output Bitcoin Core relays; smaller change goes to the miner


# Step 1: money
def to_sats(btc) -> int:
    """Exact BTC -> satoshis. Accepts Decimal, int or str. Refuses float, and anything finer than 1 sat."""
    # TODO Step 1: Decimal(str(btc)) * SATS_PER_BTC; refuse float (TypeError) and fractions of a satoshi (ValueError)
    raise NotImplementedError


def to_btc(sats: int) -> Decimal:
    """Satoshis -> BTC as an 8-decimal Decimal, the form Bitcoin Core expects."""
    return (Decimal(sats) / SATS_PER_BTC).quantize(Decimal("0.00000001"))


def value_sats(utxos: list[dict]) -> int:
    """Total value of a listunspent result, in satoshis."""
    # TODO Step 1: sum of to_sats(u['amount'])
    raise NotImplementedError


# Step 2: spending
def select_coins(utxos: list[dict], amount_sats: int, fee_sats: int) -> tuple[list[dict], int]:
    """Largest-first coin selection. Return (selected UTXOs, change in sats).

    Ties are broken by (txid, vout) so the choice is deterministic. Change below DUST_LIMIT is
    not worth an output: return 0 and let it go to the miner as extra fee.
    """
    # TODO Step 2: sort largest first, then txid, then vout; accumulate until amount + fee is covered
    raise NotImplementedError


def build_payment(wallet, utxos: list[dict], to_address: str, amount_sats: int, fee_sats: int,
                  change_address: str) -> str:
    """Choose inputs, build a raw transaction by hand, have the wallet sign it. Return the signed hex.

    Nothing is broadcast here. The fee is whatever the outputs leave unclaimed: there is no fee field.
    """
    # TODO Step 2: select_coins -> createrawtransaction -> signrawtransactionwithwallet; check 'complete'
    raise NotImplementedError


# Step 3: reading the chain
def fee_sats(rpc, txid: str) -> int:
    """Sum of the inputs minus sum of the outputs. Input values live in the PREVIOUS transactions."""
    # TODO Step 3: look up each input's value in the transaction it came from
    raise NotImplementedError


def fee_rate(rpc, txid: str) -> Decimal:
    """Fee per virtual byte, in sat/vB, rounded to 2 decimals."""
    # TODO Step 3: fee_sats / vsize, quantized to 0.01
    raise NotImplementedError


def trace_to_coinbase(rpc, txid: str, max_hops: int = 1000) -> list[str]:
    """Follow each transaction's FIRST input back until a coinbase. Return the txids, newest first."""
    # TODO Step 3: follow vin[0] until the transaction's first input has a 'coinbase' key
    raise NotImplementedError
