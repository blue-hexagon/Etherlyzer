from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass
from heapq import merge
from itertools import repeat
from pathlib import Path

from etherlyzer.core.interpretation.mac.formatting import (
    MAC_RE_PATTERNS,
)
from etherlyzer.core.interpretation.mac.normalization import MACFilterNormalizer

mac_filter_normalizer = MACFilterNormalizer(require_full_address=True)


@dataclass(slots=True, frozen=True)
class ExtractedMacPair:
    packet_number: int
    src: str
    dst: str | None = None

    def __iter__(self) -> Iterator[int | str | None]:
        return iter((self.packet_number, self.src, self.dst))


@dataclass(slots=True, frozen=True)
class ExtractedMacAddress:
    # Byte offset in the original input, despite the existing field name.
    charstream_index: int
    addr: str
    format: str  # MacFormatRule


def extract_unique_pcap_macs(pcap_fp: Path) -> set[str]:
    return {
        address
        for packet in _extract_pcap_macs(pcap_fp)
        for address in (packet.src, packet.dst)
        if address is not None
    }


def _extract_pcap_macs(path: Path) -> Iterator[ExtractedMacPair]:
    from scapy.layers.l2 import Ether
    from scapy.utils import PcapReader

    with PcapReader(str(path)) as capture:
        for packet_number, packet in enumerate(capture, start=1):
            if Ether not in packet:
                continue

            ethernet = packet[Ether]

            yield ExtractedMacPair(
                packet_number=packet_number,
                src=mac_filter_normalizer(ethernet.src),
                dst=mac_filter_normalizer(ethernet.dst),
            )


def extract_file(
    path: Path,
) -> Iterator[ExtractedMacPair | ExtractedMacAddress]:
    if path.suffix.lower() in {".pcap", ".pcapng"}:
        yield from _extract_pcap_macs(path)
    else:
        yield from extract_from_bytestream(path.read_bytes())


def extract_from_bytestream(
    data: bytes,
) -> Iterator[ExtractedMacAddress]:
    seen: set[tuple[int, str]] = set()

    # Each regex yields matches in offset order. Merge those streams
    # so mixed address formats also appear in source order.
    matches = merge(
        *(zip(repeat(fmt), pattern.finditer(data)) for fmt, pattern in MAC_RE_PATTERNS.items()),
        key=lambda entry: entry[1].start(),
    )

    for fmt, match in matches:
        raw = re.sub(rb"[^0-9A-Fa-f]", b"", match.group())
        address = mac_filter_normalizer(raw.decode("ascii"))
        offset = match.start()

        # Suppress the same occurrence matched by multiple patterns.
        key = (offset, address)
        if key in seen:
            continue
        seen.add(key)

        yield ExtractedMacAddress(
            charstream_index=offset,
            addr=address,
            format=fmt,
        )
