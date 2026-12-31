# Extraction

## Basic Usage

Extract MAC addresses from a text file:

```shell
etherlyzer extract -f network-log.txt
```

Given the following input:

```text
Interface: GigabitEthernet1/0/15
MAC: 00:20:AF:1B:07:FA

Interface: GigabitEthernet1/0/16
MAC: 00-E0-29-68-8B-FB
```

Output:

```text
00:20:af:1b:07:fa
00:e0:29:68:8b:fb
```

Addresses are returned in discovery order, using lowercase
hexadecimal notation with colon separators by default.

## Supported Input Sources

EtherLyzer selects its extraction method based on the input source.

| Source | Extraction method | Location |
|---|---|---|
| Text files | ASCII hexadecimal candidate scanning | Byte offset |
| Binary files | ASCII hexadecimal candidate scanning | Byte offset |
| Interactive text | ASCII hexadecimal candidate scanning | Byte offset |
| PCAP / PCAPNG | Decoded Ethernet source and destination addresses | Packet number |

Interactive extraction is available through `-b` and supports
the same filtering, location tracking, and formatting options
as file-based text scanning.

### Text and Binary Scanning

The scanner searches for sequences of 12 ASCII hexadecimal
digits (`0-9`, `A-F`, `a-f`), allowing limited separation
between digits.

Candidates may appear in different address representations.
Each extracted address is converted to the selected output
format independently of its original representation.

:::{important}
Binary-file scanning detects **ASCII-encoded hexadecimal
representations**, not arbitrary six-byte binary sequences.

Scanning is heuristic: a matching sequence may represent
unrelated hexadecimal data rather than an actual MAC address.
:::

### Packet Captures

PCAP and PCAPNG files are decoded using Scapy to extract
Ethernet source and destination addresses.

Unlike textual scanning, capture extraction retrieves
addresses directly from decoded protocol fields.

:::{note}
Capture extraction requires decoded Ethernet layers.
Other link-layer formats may not expose Ethernet addresses.
:::

## Location Tracking

Use `-l` or `--offsets` to retain the location of each
extracted address.

```shell
etherlyzer extract -f network-log.txt -l
```

Illustrative output:

```text
Offset 0x00000020  00:20:af:1b:07:fa
Offset 0x00000056  00:e0:29:68:8b:fb
```

The location representation depends on the extraction method:

- **Byte offset:** Position within the scanned input stream,
  expressed in hexadecimal.
- **Packet number:** Position within a packet capture,
  starting at 1.

Packet numbers can be used to locate corresponding frames
in Wireshark.

## Duplicate Filtering

Use `-u` or `--unique` to retain only the first occurrence
of each normalized address.

```shell
etherlyzer extract -f capture.pcap -u
```

Duplicate comparison uses normalized hexadecimal values.
Consequently, differently formatted representations of the
same address are treated as identical.

Combine duplicate filtering and location tracking to retain
the first observed location of each unique address:

```shell
etherlyzer extract -f capture.pcap -ul
```

## Output Formatting

Use `-p`, `-s`, and `-c` to control the separator, hexadecimal
digits per block, and casing of extracted addresses.

Given `00:20:AF:1B:07:FA`:

| Options | Output |
|---|---|
| Default | `00:20:af:1b:07:fa` |
| `-p -` | `00-20-af-1b-07-fa` |
| `-p . -s 4` | `0020.af1b.07fa` |
| `-c upper` | `00:20:AF:1B:07:FA` |
| `-p . -s 4 -c upper` | `0020.AF1B.07FA` |
| `-p=""` | `0020af1b07fa` |

## Reference

See the [Extract command reference](../reference/cli/extract.md)
for the complete argument specification.
