import pytest


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("001122334455", "00:11:22:33:44:55"),
        ("00-11-22-33-44-FF", "00:11:22:33:44:ff"),
        ("0011.  2233.4455", "00:11:22:33:44:55"),
        ("00 11 ab 33 44 55", "00:11:ab:33:44:55"),
        (" 00.11.22.33.44.55", "00:11:22:33:44:55"),
        ("00.1122 33.44-FF   ", "00:11:22:33:44:ff"),
        (" --00.11__  22 33.44.-.--FF   ", "00:11:22:33:44:ff"),
    ],
)
def test_format_works(run_cli, assert_output, value: str, expected: str) -> None:
    result = run_cli("format", "-o", "raw", "--fmt", "colon-separated-lower", "--", value)
    assert_output(result, expected)


@pytest.mark.parametrize(
    ("value", "_format", "expected"),
    [
        ("00:11:22:33:44:ff", "hyphenated-triplets-lower", "0011-2233-44ff"),
        ("00:11:22:33:44:ff", "hyphenated-triplets-upper", "0011-2233-44FF"),
        ("00:11:22:33:44:ff", "dotted-triplets-lower", "0011.2233.44ff"),
        ("00:11:22:33:44:ff", "dotted-triplets-upper", "0011.2233.44FF"),
        ("00:11:22:33:44:ff", "hyphenated-halves-lower", "001122-3344ff"),
        ("00:11:22:33:44:ff", "hyphenated-halves-upper", "001122-3344FF"),
        ("00:11:22:33:44:ff", "colon-separated-lower", "00:11:22:33:44:ff"),
        ("00:11:22:33:44:ff", "colon-separated-upper", "00:11:22:33:44:FF"),
        ("00:11:22:33:44:ff", "dash-separated-lower", "00-11-22-33-44-ff"),
        ("00:11:22:33:44:ff", "dash-separated-upper", "00-11-22-33-44-FF"),
        ("00:11:22:33:44:ff", "normalized-lower", "0011223344ff"),
        ("00:11:22:33:44:ff", "normalized-upper", "0011223344FF"),
        ("00:11:22:33:44:ff", "space-separated-lower", "00 11 22 33 44 ff"),
        ("00:11:22:33:44:ff", "space-separated-upper", "00 11 22 33 44 FF"),
        ("00:11:22:33:44:ff", "space-separated-triplets-lower", "0011 2233 44ff"),
        ("00:11:22:33:44:ff", "space-separated-triplets-upper", "0011 2233 44FF"),
    ],
)
def test_format_definitions_work(
    run_cli,
    assert_output,
    value: str,
    _format: str,
    expected: str,
) -> None:
    result = run_cli("format", "-o", "raw", "--fmt", _format, value)
    assert_output(result, expected)
