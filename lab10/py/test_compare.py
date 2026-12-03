"""Core tests for Lab 10, step 4. Run with: pytest -q lab10"""
from fractions import Fraction
from pathlib import Path

import pytest

from compare import compare, eth, l1_share, load, markdown, totals

FIX = Path(__file__).parent / "fixtures"


@pytest.fixture
def runs():
    return load(FIX / "l1.json"), load(FIX / "l2.json")


def test_load_turns_amounts_into_integers(runs):
    l1, _ = runs
    assert len(l1["rows"]) == 5
    assert l1["rows"][0]["gasUsed"] == 1996491 and isinstance(l1["rows"][0]["totalFee"], int)


def test_eth_rounds_down():
    assert eth(1_234_567_890_123) == "0.000001234"
    assert eth(10**18) == "1.000000000"
    assert eth(1_999_999_999_999_999_999, 2) == "1.99"


def test_l1_share(runs):
    l1, l2 = runs
    assert l1_share(l1["rows"][2]) == 0
    row = l2["rows"][2]
    assert l1_share(row) == Fraction(row["l1DataFee"], row["totalFee"])
    assert l1_share({"l1DataFee": 0, "totalFee": 0}) == 0


def test_compare_pairs_the_transactions(runs):
    rows = compare(*runs)
    assert [r["label"][:2] for r in rows] == ["1.", "2.", "3.", "4.", "5."]
    assert all(r["gas_l1"] == r["gas_l2"] for r in rows), "same EVM, same gas"
    r = rows[2]
    assert r["cheaper"] == Fraction(r["fee_l1"], r["fee_l2"])


def test_compare_refuses_different_runs(runs):
    l1, l2 = runs
    l2["rows"] = l2["rows"][:4]
    with pytest.raises(ValueError):
        compare(l1, l2)


def test_cheaper_is_none_when_the_l2_was_free(runs):
    l1, l2 = runs
    for row in l2["rows"]:
        row["totalFee"] = 0
    assert compare(l1, l2)[0]["cheaper"] is None


def test_totals_sum_the_fees(runs):
    rows = compare(*runs)
    t = totals(rows)
    assert t["fee_l1"] == sum(r["totalFee"] for r in runs[0]["rows"])
    assert t["fee_l2"] == sum(r["totalFee"] for r in runs[1]["rows"])


def test_markdown_table(runs):
    table = markdown(compare(*runs), "sepolia", "opSepolia")
    lines = table.splitlines()
    assert len(lines) == 8, "header, separator, 5 transactions, total"
    assert lines[0].startswith("| Transaction | Gas sepolia | Gas opSepolia |")
    assert lines[-1].startswith("| Total |")
    assert "| 1996491 | 1996491 |" in lines[2]
    assert lines[2].count("|") == lines[0].count("|")


@pytest.mark.stretch
def test_l1_fee_is_rebuilt_from_the_receipt(runs):
    import json
    from compare import l1_fee_from_receipt
    _, l2 = runs
    for row in l2["rows"]:
        rebuilt = l1_fee_from_receipt(json.loads(row["op"]))
        # l1GasUsed is itself rounded by the chain, so allow 0.01 %
        assert abs(rebuilt - row["l1DataFee"]) <= row["l1DataFee"] // 10_000


@pytest.mark.stretch
def test_l1_fee_formula_by_hand():
    from compare import l1_fee_from_receipt
    op = {"l1GasUsed": 1600, "l1GasPrice": 10**10, "l1BaseFeeScalar": 5227, "l1BlobBaseFee": 10**10, "l1BlobBaseFeeScalar": 1014213}
    assert l1_fee_from_receipt(op) == 1600 * (16 * 5227 * 10**10 + 1014213 * 10**10) // 16 // 10**6
