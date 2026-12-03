"""Provided: the money helpers from Lab 4, so Lab 6 stands on its own."""
from __future__ import annotations

from decimal import Decimal

SATS_PER_BTC = 100_000_000


def to_sats(btc) -> int:
    if isinstance(btc, float):
        raise TypeError("float amounts lose satoshis: pass a Decimal or a str")
    sats = Decimal(str(btc)) * SATS_PER_BTC
    if sats != sats.to_integral_value():
        raise ValueError(f"{btc} BTC is not a whole number of satoshis")
    return int(sats)


def to_btc(sats: int) -> Decimal:
    return (Decimal(sats) / SATS_PER_BTC).quantize(Decimal("0.00000001"))
