import pytest

from model_openai import OpenAI_Model, _estimate_cost


@pytest.mark.parametrize(
    "model, expected",
    [
        ("gpt-4.1", 0.010),
        ("gpt-4.1-2025-04-14", 0.010),
        ("gpt-4.1-mini", 0.002),
        ("gpt-4.1-mini-2025-04-14", 0.002),
        ("gpt-4.1-nano", 0.0005),
        ("gpt-4.1-nano-2025-04-14", 0.0005),
        ("o3", 0.050),
        ("o3-mini", 0.0055),
        ("o3-mini-2025-01-31", 0.0055),
        ("o1", 0.075),
        ("o1-mini", 0.015),
        ("gpt-4o", 0.0125),
        ("gpt-4o-mini", 0.00075),
        ("unknown-model", 0.0),
    ],
)
def test_cost_uses_most_specific_model_price(model, expected):
    usage = {"prompt_tokens": 1000, "completion_tokens": 1000}
    assert _estimate_cost(model, usage) == pytest.approx(expected)


def test_cost_calculator_resolves_model_alias():
    model = object.__new__(OpenAI_Model)
    usage = {
        "prompt_tokens": 1000,
        "completion_tokens": 1000,
        "prompt_tokens_details": {"cached_tokens": 1000},
    }
    assert model.cost_calculator("t-gpt-4.1-mini", usage) == pytest.approx(0.0018)
