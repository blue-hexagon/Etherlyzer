# Extract

The `extract` command discovers MAC address candidates in text, binary files, and network packet captures.

It supports protocol-aware extraction from PCAP and PCAPNG files, hexadecimal text scanning, duplicate filtering,
location tracking, and customizable output formatting.

Unlike [`format`](format.md), which reformats known addresses, `extract` identifies addresses embedded in existing data.

Addresses are returned in discovery order, using lowercase hexadecimal notation with colon separators by default.


```{argparse}
:module: etherlyzer.application.cli.parser
:func: build_parser
:prog: etherlyzer
:path: extract
```
