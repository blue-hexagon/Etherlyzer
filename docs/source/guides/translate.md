# Translation

The `translate` command interprets MAC addresses as numerical,
binary, and byte-oriented representations.

Unlike [`format`](format.md), which changes the textual
notation of an address, translation exposes different
interpretations of its underlying 48-bit value.

## Basic Usage

Translate a MAC address into all available representations:

```shell
etherlyzer translate 40:06:AF:F1:08:08
```

Use `-t` or `--to` to select a specific representation:

```shell
etherlyzer translate 40:06:AF:F1:08:08 -t decimal_octets
```

Output:

```text
64 6 175 241 8 8
```

By default, all supported representations are displayed.

## Available Representations

Given `40:06:AF:F1:08:08`:

| Representation | Output |
|---|---|
| `canonical` | `40-06-AF-F1-08-08` |
| `bit_reversed` | `02:60:F5:8F:10:10` |
| `hex` | `0x4006AFF10808` |
| `decimal` | `70,397,465,790,472` |
| `decimal_octets` | `64 6 175 241 8 8` |
| `binary` | `01000000.00000110.10101111.11110001.00001000.00001000` |
| `binary_raw` | `010000000000011010101111111100010000100000001000` |
| `hex_bytes` | `0x40 0x06 0xAF 0xF1 0x08 0x08` |
| `bytes` | `40 06 AF F1 08 08` |

### Numerical Values and Octets

A MAC address consists of six octets, totaling 48 bits.
It can be interpreted as a single unsigned integer in
network byte order or as six individual octet values.

```text
Complete integer : 70,397,465,790,472
Decimal octets   : 64 6 175 241 8 8
Hexadecimal      : 0x4006AFF10808
Hexadecimal bytes: 0x40 0x06 0xAF 0xF1 0x08 0x08
```

Individual octet representations are particularly useful
when comparing address values with protocol fields and
examining recurring byte patterns.

### Binary Representation

The `binary` representation preserves octet boundaries,
whereas `binary_raw` produces a continuous 48-bit sequence.

```text
Binary     : 01000000.00000110.10101111.11110001.00001000.00001000
Binary raw : 010000000000011010101111111100010000100000001000
```

Binary representations are useful for examining individual
address bits and comparing structural properties.

### Bit Reversal

The `bit_reversed` representation reverses the order
of the eight bits within each octet.

```text
Original : 0x40 = 01000000
Reversed : 0x02 = 00000010
```

Applied to the complete address:

```text
Original     : 40:06:AF:F1:08:08
Bit-reversed : 02:60:F5:8F:10:10
```

This transformation is relevant to historical interoperability
between Ethernet and technologies such as Token Ring.

See [RFC 2469](https://www.rfc-editor.org/rfc/rfc2469)
for additional background.

:::{important}
Bit reversal is not byte reversal or an endianness conversion.

The bits within each octet are reversed independently,
while the order of the six octets remains unchanged.
:::

## Bulk Translation

Translate multiple addresses interactively:

```shell
etherlyzer translate -b -t decimal_octets
```

Enter one address per line and terminate input with `;;;`
on a separate line.

Selecting a specific representation is useful when comparing
large collections of addresses, particularly when examining
recurring numerical or binary patterns.

## Case Study: Investigating Malformed Ethernet Frames

During a network investigation, I encountered more than
**20,000 unique MAC addresses** learned on a single switch
interface over the course of several hours.

The initial suspicion was possible MAC Authentication
Bypass (MAB) abuse or device impersonation.

However, only approximately 10% of the observed addresses
resolved to registered IEEE allocations. Many of the
remaining addresses exhibited recurring byte patterns.

This raised a question: were these actually independently
assigned MAC addresses, or were we observing something else?

### Examining the Address Bytes

One representative address was:

```text
40:06:AF:F1:08:08
```

Translated into decimal octets:

```shell
etherlyzer translate 40:06:AF:F1:08:08 -t decimal_octets
```

```text
64 6 175 241 8 8
```

The corresponding hexadecimal bytes were:

```text
40 06 AF F1 08 08
```

These values resembled fields from an IPv4 header.

| Bytes | Decimal | Possible interpretation |
|---|---|---|
| `40` | 64 | IPv4 Time to Live (TTL) |
| `06` | 6 | IP protocol number for TCP |
| `AF F1` | 45041 | IPv4 header checksum |
| `08 08` | 8, 8 | First two octets of an IPv4 source address |

More importantly, these fields occur consecutively
within the IPv4 header.

```text
Observed MAC address
┌────┬────┬─────────┬─────────┐
│ 40 │ 06 │  AF F1  │  08 08  │
└────┴────┴─────────┴─────────┘
  │    │       │         │
 TTL  TCP   Checksum   Source IP
                       (partial)
```

The combination of a plausible TTL, a recognized protocol
number, a possible checksum, and recurring address bytes
suggested that portions of an IPv4 header might have been
interpreted as an Ethernet source address.

### Investigative Findings

The recurring byte patterns suggested a packet-assembly,
header-alignment, or parsing problem rather than a conventional
collection of independently assigned MAC addresses.

The investigation pointed toward an inexpensive unmanaged
switch connected to the affected interface as a possible
source of the malformed frames.

However, the observed patterns alone did not establish
the precise failure mechanism or conclusively identify
the responsible device.

The important finding was that structural analysis revealed
relationships between the observed addresses that conventional
IEEE registration lookups could not explain.

### Investigative Applications

MAC translation can be particularly useful when investigating:

- Unexpectedly large numbers of learned MAC addresses.
- Recurring byte sequences across unrelated addresses.
- Possible packet-header misalignment or corruption.
- Unregistered addresses containing recognizable protocol fields.
- Unusual address distributions on individual switch interfaces.

:::{note}
A byte pattern resembling protocol-header fields is an
investigative clue, not proof of header corruption.

Confirming the underlying cause requires supporting packet
captures, device diagnostics, or other network evidence.
:::

## Reference

See the [Translate command reference](../reference/cli/translate.md)
for the complete argument specification.
