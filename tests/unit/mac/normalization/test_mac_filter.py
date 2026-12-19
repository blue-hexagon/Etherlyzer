import pytest

from etherlyzer import MACFilterNormalizer


@pytest.mark.parametrize(
    "value",
    [
        '"001a2b3c4d5e"',
        '"00:1a:2b:3c:4d:5e"',
        '"00-1a-2b-3c-4d-5e"',
        '"001a.2b3c.4d5e"',
        '001a"2b3c4d5e',
        '00"1a"2b"3c"4d"5e',
        '""""001a2b3c4d5e""""',
        "'001a2b3c4d5e'",
        "'00:1a:2b:3c:4d:5e'",
        # Surrounding punctuation
        "<001a2b3c4d5e>",
        "[001a2b3c4d5e]",
        "{001a2b3c4d5e}",
        "(001a2b3c4d5e)",
        "!!001a2b3c4d5e!!",
        "('{001a.2b3c.4d5e}'",
        # Arbitrary internal separators
        "00/1a/2b/3c/4d/5e",
        r"00\1a\2b\3c\4d\5e",
        "00_1a_2b_3c_4d_5e",
        "00;1a;2b;3c;4d;5e",
        "00+1a=2b@3c#4d$5e",
        "00**1a##2b!!3c??4d%%5e",
        # Unbalanced wrappers
        "[001a2b3c4d5e",
        "001a2b3c4d5e]",
        "(001a2b3c4d5e]",
        "00[1a]2b{3c}4d(5e)",
        # Non-hexadecimal letters
        "xyz001a2b3c4d5exyz",
        "00x1ay2bz3cq4dw5e",
        "OO001a2b3c4d5eOO",
        "001a2b3c4d5eXYZ",
        # Whitespace and control characters
        "00\t1a\t2b\t3c\t4d\t5e",
        "00\n1a\n2b\n3c\n4d\n5e",
        "00\r\n1a\r\n2b\r\n3c\r\n4d\r\n5e",
        "00\x001a2b3c4d5e",
        "00\u200b1a2b3c4d5e",  # Zero-width space
        "00\u00a01a2b3c4d5e",  # Non-breaking space
        # Unicode punctuation
        "00：1a：2b：3c：4d：5e",  # noqa: RUF001
        "00—1a—2b—3c—4d—5e",
        "001a．2b3c．4d5e",  # noqa: RUF001
    ],
)
def test_macfilter_normalization(value: str, mac_filter_normalizer: MACFilterNormalizer) -> None:
    assert mac_filter_normalizer(value) == "001a2b3c4d5e"


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("!000000000000!", "000000000000"),
        ("!ffffffffffff!", "ffffffffffff"),
        ("!0123456789ab!", "0123456789ab"),
        ("!abcdef012345!", "abcdef012345"),
        ("00.00.00.00.00.00", "000000000000"),
        ("ff:ff:ff:ff:ff:ff", "ffffffffffff"),
    ],
)
def test_macfilter_preserves_hexadecimal_characters(
    value: str,
    expected: str,
    mac_filter_normalizer: MACFilterNormalizer,
) -> None:
    assert mac_filter_normalizer(value) == expected
