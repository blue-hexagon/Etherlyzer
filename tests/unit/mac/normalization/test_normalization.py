import string

import pytest

from etherlyzer import ToleranceMatrix
from etherlyzer.core.interpretation.mac.normalization import MACNormalizer
from etherlyzer.exceptions import (
    InvalidCharacterError,
    NormalizedResultIsEmpty,
    NormalizedTooLongError,
    NormalizedTooShortError,
)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        # Irregular spacing
        ("00 1a 2b 3c 4d 5e", "001a2b3c4d5e"),
        ("001a 2b3c 4d5e", "001a2b3c4d5e"),
        ("001a2b 3c4d5e", "001a2b3c4d5e"),
        ("001a2b3c 4d5e", "001a2b3c4d5e"),
        ("0 0 1 a 2 b 3 c 4 d 5 e", "001a2b3c4d5e"),
        # Whitespace affixes
        (" 001a2b3c4d5e", "001a2b3c4d5e"),
        ("  001a2b3c4d5e", "001a2b3c4d5e"),
        ("001a2b3c4d5e ", "001a2b3c4d5e"),
        ("001a2b3c4d5e  ", "001a2b3c4d5e"),
        ("  001a2b3c4d5e  ", "001a2b3c4d5e"),
        # Mixed separators
        ("00 : 1a : 2b : 3c : 4d : 5e", "001a2b3c4d5e"),
        ("00 - 1a - 2b - 3c - 4d - 5e", "001a2b3c4d5e"),
        ("001a . 2b3c . 4d5e", "001a2b3c4d5e"),
        # Irregular grouping
        ("0:01:a2:b3:c4:d5:e", "001a2b3c4d5e"),
        ("00:1:a2:b3:c4:d5:e", "001a2b3c4d5e"),
        ("00:1a:2:b3:c4:d5:e", "001a2b3c4d5e"),
        ("00:1a:2b:3:c4:d5:e", "001a2b3c4d5e"),
        ("0-01a-2b3c-4d5e", "001a2b3c4d5e"),
        ("001.a2b3.c4d5.e", "001a2b3c4d5e"),
        ("001a2.b3c4.d5e", "001a2b3c4d5e"),
        ("001.a2b.3c4.d5e", "001a2b3c4d5e"),
        ("001a2b3.c4d5e", "001a2b3c4d5e"),
        # Canonical representation
        ("001a2b3c4d5e", "001a2b3c4d5e"),
    ],
)
def test_strict_valid_inputs_normalize_under_all_matrices(
    matrix: ToleranceMatrix,
    value: str,
    expected: str,
) -> None:
    # Purpose: Test against regression.
    # Contract: should all suceed when ToleranceMatrix is S-S-S and hence succeed under any circumstances.
    assert MACNormalizer(tolerance=matrix).normalize(value) == expected


@pytest.mark.parametrize(
    "value",
    [
        " - : . -",
        ":.:.-.-:",
        ".....",
        "-----",
        ":::::",
        "...",
        "--",
        "::",
        ".",
        "-",
        "",
        ":",
        " - : . -",
        ":.:.-.-:",
        ".....",
        "-----",
        ":::::",
        "...",
        "--",
        "::",
        ".",
        "-",
        ":",
        "::::::",
        "------",
        "......",
        "::--..",
        ":.-:.-:.-:",
        "------------",
    ],
)
def test_normalizer_raises_on_empty_result(value: str, mac_normalizer: MACNormalizer) -> None:
    with pytest.raises(NormalizedResultIsEmpty):
        mac_normalizer(value)


@pytest.mark.parametrize(
    "value",
    [
        '001a"2b3c4d5e',
        '00"1a"2b"3c"4d"5e',
        "001a[2b3c4d5e",
        "001a2b3c]4d5e",
        "001a@2b3c4d5e",
        "001a#2b3c4d5e",
        "001a/2b3c4d5e",
        "00:1a:2b:@3c:4d:5e",
        "001a.2b#c.4d5e",
        "00/1a/2b/3c/4d/5e",
        r"00\1a\2b\3c\4d\5e",
        "00+1a+2b+3c+4d+5e",
        "00=1a=2b=3c=4d=5e",
        "00!1a2b3c4d5e",
        "001a@2b3c4d5e",
        "001a2b#3c4d5e",
        "001a2b3c$4d5e",
        "001a2b3c4d%5e",
        "001a2b3c4d5^e",
        "00:1a:2b:@3c:4d:5e",
        "0@-1a-2b-3c-4d-5e",
        "001a.2b#c.4d5e",
        "00/1a/2b/3c/4d/5e",
        r"00\1a\2b\3c\4d\5e",
        "00+1a+2b+3c+4d+5e",
        "00=1a=2b=3c=4d=5e",
    ],
)
def test_rejects_invalid_internal_characters_under_all_matrices(
    matrix,
    value: str,
) -> None:
    normalizer = MACNormalizer(tolerance=matrix)

    with pytest.raises(InvalidCharacterError):
        normalizer.normalize(value)


@pytest.mark.parametrize(
    "char",
    sorted(set(string.punctuation) - {":", ".", "-"}),
)
@pytest.mark.parametrize("position", range(13))
def test_strict_rejects_disallowed_punctuation(
    char: str,
    position: int,
    mac_normalizer: MACNormalizer,
) -> None:
    canonical = "001a2b3c4d5e"
    value = canonical[:position] + char + canonical[position:]

    with pytest.raises(InvalidCharacterError):
        mac_normalizer.normalize(value)


@pytest.mark.parametrize(
    ("value", "tolerance_template", "expected"),
    [
        ("!00-1a-2b-3c-4d-5e", "S-S-S", InvalidCharacterError),
        ("00-1a-2b_3c-4d-5e", "S-S-S", InvalidCharacterError),
        ("OO::::::::::", "L-L-L", NormalizedTooShortError),
        ("*-----------", "L-L-L", NormalizedResultIsEmpty),
        ("**----------", "L-L-L", NormalizedResultIsEmpty),
        (r"\\\\----------", "L-L-L", NormalizedResultIsEmpty),
        ("00-1a-2b_3c-4d-5e", "S-R-S", "001a2b3c4d5e"),
        ("!00-1a-2b-3c-4d-5e", "S-S-R", "001a2b3c4d5e"),
        ("X00-1a-2b-3c-4d-5e", "S-S-L", "001a2b3c4d5e"),
        ("XXX!00:1a:2b:3c:4d:5e", "S-S-L", "001a2b3c4d5e"),
        ("III00:1a:2b:3c:4d:5eiii", "S-S-L", "001a2b3c4d5e"),
        ("00-1a-2b-3c-4d-5e", "S-S-L", "001a2b3c4d5e"),
        ("001a2b3c4d5e,", "S-S-L", "001a2b3c4d5e"),
        ("001a2b3c4d5e;", "S-S-L", "001a2b3c4d5e"),
        ("001a2b3c4d5exyky", "S-S-L", "001a2b3c4d5e"),
        ("O001a2b3c4d5eXX", "S-S-L", "001a2b3c4d5e"),
        ("001a2b3c4d5ex", "S-S-L", "001a2b3c4d5e"),
        ("xx001a2b3c4d5e", "S-S-L", "001a2b3c4d5e"),
        ("x001a2b3c4d5e", "S-S-L", "001a2b3c4d5e"),
        ("[001a2b3c4d5e", "S-S-R", "001a2b3c4d5e"),
        ("001a2b3c4d5e]", "S-S-R", "001a2b3c4d5e"),
        ("(001a2b3c4d5e]", "S-S-R", "001a2b3c4d5e"),
        ("!!001a2b3c4d5e???", "S-S-R", "001a2b3c4d5e"),
        ("!001a2b3c4d5e,", "S-S-R", "001a2b3c4d5e"),
        ("('{001a.2b3c.4d5e}'),", "S-S-R", "001a2b3c4d5e"),
        ("001a2b3c4d5e,", "S-S-R", "001a2b3c4d5e"),
        ("001a2b3c4d5e;;;;;;!", "S-S-R", "001a2b3c4d5e"),
        ("00   1a -2b .3c.4d5e;;;;;;!", "S-S-R", "001a2b3c4d5e"),
        ('"001a2b3c4d5e"', "S-S-SS", "001a2b3c4d5e"),
        ("'001a2b3c4d5e'", "S-S-SS", "001a2b3c4d5e"),
        ("[001a2b3c4d5e]", "S-S-SS", "001a2b3c4d5e"),
        ("{001a2b3c4d5e}", "S-S-SS", "001a2b3c4d5e"),
        ("(001a2b3c4d5e)", "S-S-SS", "001a2b3c4d5e"),
        ("<001a2b3c4d5e>", "S-S-SS", "001a2b3c4d5e"),
        ('"001a2b3c4d5e"', "S-S-SS", "001a2b3c4d5e"),
        ('"00:1a:2b:3c:4d:5e"', "S-S-SS", "001a2b3c4d5e"),
        ('"00-1a-2b-3c-4d-5e"', "S-S-SS", "001a2b3c4d5e"),
        ("'00:1a:2b:3c:4d:5e'", "S-S-SS", "001a2b3c4d5e"),
        ('"001a.2b3c.4d5e"', "S-S-SS", "001a2b3c4d5e"),
        ('""""001a2b3c4d5e""""', "S-S-SS", "001a2b3c4d5e"),
        ("'001a2b3c4d5e'", "S-S-SS", "001a2b3c4d5e"),
        ('["001a2b3c4d5e"]', "S-S-SS", "001a2b3c4d5e"),
        ("{[001a2b3c4d5e]}", "S-S-SS", "001a2b3c4d5e"),
        ("({[001a2b3c4d5e]})", "S-S-SS", "001a2b3c4d5e"),
        # Typo tolerance
        ("O0-1a-2b-3c-4d-5e", "S-S-S", InvalidCharacterError),
        ("O0-1a-2b-3c-4d-5e", "R-S-S", "001a2b3c4d5e"),
        ("o0-1a-2b-3c-4d-5e", "R-S-S", "001a2b3c4d5e"),
        ("I0-1a-2b-3c-4d-5e", "R-S-S", InvalidCharacterError),
        ("I0-1a-2b-3c-4d-5e", "L-S-S", "101a2b3c4d5e"),
        ("l0-1a-2b-3c-4d-5e", "L-S-S", "101a2b3c4d5e"),
        ("S0-1a-2b-3c-4d-5e", "L-S-S", "501a2b3c4d5e"),
        ("Ø0-1a-2b-3c-4d-5e", "L-S-S", "001a2b3c4d5e"),
        # Internal typos
        ("0O1a2b3c4d5e", "R-S-S", "001a2b3c4d5e"),
        ("001a2b3c4dSe", "L-S-S", "001a2b3c4d5e"),
        # Multiple typos
        ("OO1a2b3c4dSe", "L-S-S", "001a2b3c4d5e"),
        # Relaxed separators
        ("00_1a_2b_3c_4d_5e", "S-R-S", "001a2b3c4d5e"),
        ("00;1a;2b;3c;4d;5e", "S-R-S", "001a2b3c4d5e"),
        ("00\t1a\t2b\t3c\t4d\t5e", "S-R-S", "001a2b3c4d5e"),
        # Lenient separators
        ("00\n1a\n2b\n3c\n4d\n5e", "S-L-S", "001a2b3c4d5e"),
        ("00\r1a\r2b\r3c\r4d\r5e", "S-L-S", "001a2b3c4d5e"),
        ("00\r\n1a2b3c4d5e", "S-L-S", "001a2b3c4d5e"),
        # Tolerance boundaries
        ("00\t1a2b3c4d5e", "S-S-S", InvalidCharacterError),
        ("00\n1a2b3c4d5e", "S-R-S", InvalidCharacterError),
        ("00\r1a2b3c4d5e", "S-R-S", InvalidCharacterError),
        ("\t001a2b3c4d5e\t", "S-S-S", "001a2b3c4d5e"),
        ("\r\n001a2b3c4d5e\r\n", "S-S-S", "001a2b3c4d5e"),
        # Normalization precedence edge-cases:
        ("O001a2b3c4d5e", "L-S-L", NormalizedTooLongError),  # Edge case: precedence
        ("001a2b3c4d5eO", "L-S-L", NormalizedTooLongError),  # Edge case: precedence
        ("O01a2b3c4d5e", "L-S-L", "001a2b3c4d5e"),  # Edge case: precedence
        ("001a2b3c4d5O", "L-S-L", "001a2b3c4d50"),  # Edge case: precedence
        # ---
        # Lenient affixes must not permit relaxed internal separators
        ("00_1a_2b_3c_4d_5e", "S-S-L", InvalidCharacterError),
        # Lenient separators must not permit relaxed affixes
        ("!001a2b3c4d5e", "S-L-S", InvalidCharacterError),
        # Lenient affixes must not permit internal typo correction
        ("0O1a2b3c4d5e", "S-S-L", InvalidCharacterError),
        # Lenient typo correction must not permit punctuation affixes
        ("!001a2b3c4d5e", "L-S-S", InvalidCharacterError),
        ("001122AABBCC0", "L-L-L", NormalizedTooLongError),  # 13
        ("FF112", "L-L-L", NormalizedTooShortError),  # 5
        # Malformed groupings
        ("0:01:a2:b3:c4:d5:e", "S-S-S", "001a2b3c4d5e"),
        ("00:1a:2b:3c:4d:5e", "S-S-S", "001a2b3c4d5e"),
        ("00:1:a2:b3:c4:d5:e", "S-S-S", "001a2b3c4d5e"),
        ("00:1a:2:b3:c4:d5:e", "S-S-S", "001a2b3c4d5e"),
        ("00:1a:2b:3:c4:d5:e", "S-S-S", "001a2b3c4d5e"),
        ("00-1a-2b-3c-4d-5e", "S-S-S", "001a2b3c4d5e"),
        ("0-01a-2b3c-4d5e", "S-S-S", "001a2b3c4d5e"),
        ("001.a2b3.c4d5.e", "S-S-S", "001a2b3c4d5e"),
        ("001a2.b3c4.d5e", "S-S-S", "001a2b3c4d5e"),
        ("001.a2b.3c4.d5e", "S-S-S", "001a2b3c4d5e"),
        ("001a2b3.c4d5e", "S-S-S", "001a2b3c4d5e"),
        ("00	1a	2b	3c	4d	5e", "S-L-S", "001a2b3c4d5e"),
        ("001a	2b3c	4d5e", "S-L-S", "001a2b3c4d5e"),
        ("00\n1a\n2b\n3c\n4d\n5e", "S-L-S", "001a2b3c4d5e"),
        # Homoglyphs
        ("001а2b3c4d5e", "L-S-S", InvalidCharacterError),  # noqa: RUF001
        ("001a2b3с4d5e", "L-S-S", InvalidCharacterError),  # noqa: RUF001
        ("001a2b3c4ԁ5e", "L-S-S", InvalidCharacterError),  # noqa: RUF001
        ("001a2b3c4d5е", "L-S-S", InvalidCharacterError),  # noqa: RUF001
        ("001a2b3c4d٥e", "L-S-S", InvalidCharacterError),  # noqa: RUF001
        ("001a2b3c4d５e", "L-S-S", InvalidCharacterError),  # noqa: RUF001
        ("00：1a：2b：3c：4d：5e", "L-S-S", InvalidCharacterError),  # noqa: RUF001
        ("00﹕1a﹕2b﹕3c﹕4d﹕5e", "L-S-S", InvalidCharacterError),
        ("00–1a–2b–3c–4d–5e", "L-S-S", InvalidCharacterError),  # noqa: RUF001
        ("00—1a—2b—3c—4d—5e", "L-S-S", InvalidCharacterError),
        ("001a．2b3c．4d5e", "L-S-S", InvalidCharacterError),  # noqa: RUF001
        # Length boundaries
        ("", "S-S-S", NormalizedResultIsEmpty),
        ("00112", "S-S-S", NormalizedTooShortError),
        ("001122", "S-S-S", "001122"),
        ("001122aabbc", "S-S-S", "001122aabbc"),
        ("001122aabbcc", "S-S-S", "001122aabbcc"),
        ("001122aabbccd", "S-S-S", NormalizedTooLongError),
    ],
)
def test_normalization_templates(
    value: str,
    expected: str | type[Exception],
    mac_normalizer: MACNormalizer,
) -> None:
    if isinstance(expected, str):
        assert mac_normalizer.normalize(value) == expected
    else:
        with pytest.raises(expected):
            mac_normalizer.normalize(value)
