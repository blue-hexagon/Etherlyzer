import pytest

from etherlyzer.presentation import get_renderer
from etherlyzer.presentation.reporting.renderers.csv import CSVRenderer
from etherlyzer.presentation.reporting.renderers.json import JSONRenderer
from etherlyzer.presentation.reporting.renderers.text import TextRenderer


@pytest.mark.parametrize(
    ("renderer", "expected"),
    [
        ("text", TextRenderer),
        ("json", JSONRenderer),
        ("csv", CSVRenderer),
        ("", TextRenderer),
    ],
)
def test_get_renderer(renderer: str, expected: str):
    assert isinstance(get_renderer(renderer), expected)
