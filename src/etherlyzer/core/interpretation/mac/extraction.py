from __future__ import annotations

import re
from collections.abc import Generator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from scapy.layers.l2 import Ether
from scapy.utils import PcapReader

from etherlyzer.core.interpretation.mac.formatting import MAC_RE_PATTERNS, MacFormatRule
from etherlyzer.core.interpretation.mac.normalization import normalize_strict


@dataclass(slots=True, frozen=True)
class ExtractedMacPair:
    packet_number: int
    src: str
    dst: str | None = None


@dataclass(slots=True, frozen=True)
class ExtractedMacAddress:
    charstream_index: int
    addr: str
    format: MacFormatRule


def extract_unique_pcap_macs(pcap_fp: Path) -> set[str]:
    return {
        address
        for packet in _extract_pcap_macs(pcap_fp)
        for address in (packet.src, packet.dst)
        if address is not None
    }


def _extract_pcap_macs(path: Path) -> Generator[ExtractedMacPair, Any]:
    with PcapReader(str(path)) as capture:
        for packet_number, packet in enumerate(capture, start=1):
            if Ether not in packet:
                continue

            ethernet = packet[Ether]
            yield ExtractedMacPair(
                packet_number, normalize_strict(ethernet.src), normalize_strict(ethernet.dst)
            )


def extract_file(path: Path) -> Generator[ExtractedMacPair | ExtractedMacAddress, Any]:
    if path.suffix.lower() in {".pcap", ".pcapng"}:
        yield from _extract_pcap_macs(path)
    else:
        yield from extract_from_bytestream(path.read_bytes())


def extract_from_bytestream(data: bytes):
    seen = set()

    for fmt, pattern in MAC_RE_PATTERNS.items():
        for match in pattern.finditer(data):
            raw = match.group()
            try:
                mac = re.sub(
                    rb"[^0-9A-Fa-f]",
                    b"",
                    raw,
                ).decode("utf8")
            except UnicodeDecodeError:
                print("UnicodeDecodeError encountered.")
                raise

            key = (match.start(), mac.upper())

            if key in seen:
                continue

            seen.add(key)

            yield ExtractedMacAddress(match.start(), normalize_strict(mac), format=fmt)


if __name__ == "__main__":
    for idx, match in enumerate(extract_file(Path("../../../../../BAD_MACS.txt")), start=1):
        print(f"{idx}. {match.addr} {match.format}")
