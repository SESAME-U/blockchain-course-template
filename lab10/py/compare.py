"""Lab 10, step 4: turn two results/<network>.json files into the comparison table for your report.

    python lab10/py/compare.py lab10/results/sepolia.json lab10/results/opSepolia.json

All amounts in the JSON are wei, as strings. Work in integers and Fractions: no floats until printing.
"""
import json
import sys
from fractions import Fraction

WEI = 10**18


def load(path: str) -> dict:
    """Read one results file. Turn every wei amount and gasUsed into int, seconds into float."""
    with open(path) as f:
        data = json.load(f)
    for row in data["rows"]:
        for key in ("gasUsed", "gasPrice", "executionFee", "l1DataFee", "totalFee"):
            row[key] = int(row[key])
        row["seconds"] = float(row["seconds"])
    return data


def eth(wei: int, digits: int = 9) -> str:
    """wei as ETH with `digits` decimals, rounded down: 1234567890123 -> '0.000001234'."""
    units = wei // 10 ** (18 - digits)
    return f"{units // 10**digits}.{units % 10**digits:0{digits}d}"


def l1_share(row: dict) -> Fraction:
    """The part of the total fee that paid for posting data to Ethereum. 0 on an L1."""
    raise NotImplementedError("TODO")


def compare(l1: dict, l2: dict) -> list[dict]:
    """One dict per transaction, in order: label, gas on each layer, fee on each layer (wei), how many times
    cheaper the L2 was (Fraction, None if the L2 fee is 0), seconds on each layer, and the L2's L1 data share.
    Raise ValueError if the two files do not hold the same transactions in the same order."""
    raise NotImplementedError("TODO")


def totals(rows: list[dict]) -> dict:
    """Sum the fees and seconds over all rows; `cheaper` for the totals too."""
    raise NotImplementedError("TODO")


def markdown(rows: list[dict], name_l1: str = "L1", name_l2: str = "L2") -> str:
    """The report table: one line per transaction and a Total line. Fees in ETH with 9 decimals,
    'cheaper' as e.g. '41.7x' (one decimal), seconds with one decimal, L1 data share as a whole percent."""
    raise NotImplementedError("TODO")


# Stretch -----------------------------------------------------------------------------------------
def l1_fee_from_receipt(op: dict) -> int:
    """Recompute an OP Stack L1 data fee (Ecotone and later) from the receipt's own fields, in wei:

        l1Fee = l1GasUsed * (16 * l1BaseFeeScalar * l1GasPrice + l1BlobBaseFeeScalar * l1BlobBaseFee) / 16 / 1e6

    l1GasUsed is the chain's estimate of the compressed transaction size, times 16, already rounded down; so for a
    large transaction your result can differ from the receipt's l1Fee by a few parts in a hundred thousand.
    `op` holds the fields as ints or decimal strings (results JSON keeps them as a JSON string under "op").
    """
    raise NotImplementedError("TODO")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: python compare.py <l1 results.json> <l2 results.json>")
    a, b = load(sys.argv[1]), load(sys.argv[2])
    print(markdown(compare(a, b), a["network"], b["network"]))
