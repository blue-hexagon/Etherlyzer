from pathlib import Path

from etherlyzer.core.interpretation.mac.extraction import ExtractedMacAddress, extract_file
from etherlyzer.core.interpretation.mac.formatting import RecognizedMacFormat

_ = RecognizedMacFormat.NORMALIZED_LOWER.value
expected_res = [
    ExtractedMacAddress(charstream_index=1174, addr="084612192168", format=_),
    ExtractedMacAddress(charstream_index=1177, addr="461219216811", format=_),
    ExtractedMacAddress(charstream_index=1193, addr="111386337584", format=_),
    ExtractedMacAddress(charstream_index=1296, addr="084524192168", format=_),
    ExtractedMacAddress(charstream_index=1299, addr="452419216811", format=_),
]


def test_extract_mac_address() -> None:
    for res, expected in zip(
        extract_file(Path("../../fixtures/meraki_docs_page.html")), expected_res, strict=False
    ):
        assert res is expected
