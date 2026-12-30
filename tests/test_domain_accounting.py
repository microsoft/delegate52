import importlib
import sys
import types
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def accounting():
    # Load only the accounting domain, without importing every other domain.
    sys.path.insert(0, str(ROOT))
    name = "_accounting_test_domains"
    package = types.ModuleType(name)
    package.__path__ = [str(ROOT / "domains")]
    sys.modules[name] = package
    try:
        yield importlib.import_module(name + ".domain_accounting")
    finally:
        for key in list(sys.modules):
            if key == name or key.startswith(name + "."):
                del sys.modules[key]
        sys.path.remove(str(ROOT))


def ledger(accounting, amount):
    return accounting.parse_ledger(
        f"2026/04/01 Office Depot\n    Expenses:Supplies    {amount}\n    Assets:Bank\n"
    )


@pytest.mark.parametrize(
    "reference,generated,expected",
    [
        ("¥1,200", "¥1,200", 1.0),
        ("¥1,200", "¥12,000", 0.1),
        ("1,200 JPY", "12,000 JPY", 0.1),
        ("CAD 1,200", "CAD 1,200", 1.0),
        ("1,200 CAD", "12,000 CAD", 0.1),
        ("₹1,200", "₹1,200.00", 1.0),
        ("¥1,200", "", 0.0),
        ("1,200 CAD", "1,200 AUD", 0.0),
        ("$1,200", "$12,000", 0.1),
        ("$1,200", "1,200 USD", 1.0),
        ("$1,200", "1,200 CAD", 0.0),
        ("1,200 CAD", "$1,200", 0.0),
        ("€8.36", "€8.36", 1.0),
        ("", "", 1.0),
    ],
)
def test_amount_scores(accounting, reference, generated, expected):
    scores = accounting.compute_scores(ledger(accounting, reference), ledger(accounting, generated))
    assert scores[2] == pytest.approx(expected)


def test_matching_uses_other_currencies(accounting):
    ref = ledger(accounting, "¥100")[0]
    same = ledger(accounting, "¥100")[0]
    different = ledger(accounting, "¥1,000")[0]
    assert accounting.compute_txn_similarity(ref, same) > accounting.compute_txn_similarity(ref, different)
