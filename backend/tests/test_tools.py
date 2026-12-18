import pytest

from mcp_server.calculator import calculate
from mcp_server.text_analyzer import analyze


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("2 + 3 * 4", "14"),
        ("(2 + 3) * 4", "20"),
        ("0.1 + 0.2", "0.3"),
        ("0.15 * 230", "34.5"),
        ("1 / 3 * 3", "1"),
        ("1 / 3", "0." + "3" * 28),
        ("-7 % 3", "2"),
        ("2 ** 100", "1267650600228229401496703205376"),
        ("2 ** -1", "0.5"),
        ("sqrt(16) + abs(-2) + max(1, 5)", "11"),
        ("12345678901234567890 * 10", "123456789012345678900"),
        ("10 * 100", "1000"),
        ("1e3", "1000"),
    ],
)
def test_calculator(expression, expected):
    assert calculate(expression) == expected


@pytest.mark.parametrize(
    "expression",
    [
        "",
        "2 +",
        "1 / 0",
        "0 / 0",
        "0 ** 0",
        "5 % 0",
        "sqrt(-1)",
        "9 ** 9 ** 9 ** 9",
        "__import__('os').system('dir')",
        "(1).__class__",
        "sqrt(1, 2)",
        "True + 1",
        "0x10",
        "2j",
        "'a' * 3",
        "1" * 301,
        "(" * 150 + "1" + ")" * 150,
    ],
)
def test_calculator_rejects(expression):
    with pytest.raises(ValueError):
        calculate(expression)


def test_text_analyzer():
    stats = analyze("The cat sat. The dog's toy ran!\n\nWhy?")
    assert stats["words"] == 8
    assert stats["unique_words"] == 7
    assert stats["sentences"] == 3
    assert stats["paragraphs"] == 2
    assert stats["most_common_words"][0] == {"word": "the", "count": 2}


def test_text_analyzer_handles_other_scripts_and_no_words():
    assert analyze("Привет мир")["words"] == 2
    assert analyze("?!")["words"] == 0
