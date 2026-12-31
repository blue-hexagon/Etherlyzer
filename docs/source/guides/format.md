# Formatting

## Basic Usage

Format a single MAC address:

```shell
etherlyzer format 001122334455
```

Output:

```text
00:11:22:33:44:55
```

By default, addresses are formatted using lowercase
hexadecimal notation, colon separators, and two-character
blocks.

Formatting accepts different address representations,
allowing inconsistent notation to be standardized.

| Input | Default output |
|---|---|
| `001122334455` | `00:11:22:33:44:55` |
| `0011.2233.4455` | `00:11:22:33:44:55` |
| `00-11-22-33-44-55` | `00:11:22:33:44:55` |
| `00 11 22 33 44 55` | `00:11:22:33:44:55` |

## Supported Input Sources

| Source | Example |
|---|---|
| Individual address | `etherlyzer format 001122334455` |
| Text file | `etherlyzer format -f macs.txt` |
| Interactive input | `etherlyzer format -b` |
| Standard input | `Get-Content macs.txt \| etherlyzer format` |

Interactive input accepts one address per line.
Terminate input with `;;;` on a separate line.

## Custom Formatting

Use `-p`, `-s`, and `-c` to control the separator,
hexadecimal digits per block, and casing.

Given `aabbccddeeff`:

| Options | Output |
|---|---|
| Default | `aa:bb:cc:dd:ee:ff` |
| `-p -` | `aa-bb-cc-dd-ee-ff` |
| `-p .` | `aa.bb.cc.dd.ee.ff` |
| `-p . -s 4` | `aabb.ccdd.eeff` |
| `-p - -s 6` | `aabbcc-ddeeff` |
| `-c upper` | `AA:BB:CC:DD:EE:FF` |
| `-p . -s 4 -c upper` | `AABB.CCDD.EEFF` |
| `-p=""` | `aabbccddeeff` |

These controls can be combined to produce the desired
address notation.

## Formatting Presets

Use `--fmt` to select a predefined combination of
separator, block size, and casing.

```shell
etherlyzer format aabb1dfc2fbb --fmt dotted-triplets-upper
```

Output:

```text
AABB.1DFC.2FBB
```

Given `aabb1dfc2fbb`:

| Preset | Output |
|---|---|
| `colon-separated-lower` | `aa:bb:1d:fc:2f:bb` |
| `dash-separated-upper` | `AA-BB-1D-FC-2F-BB` |
| `dotted-triplets-upper` | `AABB.1DFC.2FBB` |
| `hyphenated-halves-lower` | `aabb1d-fc2fbb` |
| `space-separated-triplets-lower` | `aabb 1dfc 2fbb` |
| `normalized-lower` | `aabb1dfc2fbb` |

Preset names describe the separator, block arrangement,
and hexadecimal casing.

- **Triplets:** Three blocks of four hexadecimal digits.
- **Halves:** Two blocks of six hexadecimal digits.
- **Normalized:** Contiguous hexadecimal digits without separators.

See the [Format command reference](../reference/cli/format.md)
for the complete list of available presets.

:::{note}
Formatting changes the textual representation of an
address without changing its underlying hexadecimal value.
Typo correction, when enabled, may alter that value.
:::

## Typo Correction

Use `--fix-typos` to correct supported character
substitutions before formatting.

```shell
etherlyzer format -f inventory.txt --fix-typos
```

This is useful when processing addresses copied from
documents, spreadsheets, or manually maintained inventories.

Correction is optional and must be explicitly enabled.

:::{important}
Typo correction is heuristic. A corrected address is
not necessarily the address originally intended.

Review corrected entries when input integrity is critical.
:::

## Incomplete Addresses

Formatting does not guarantee that the input represents
a complete 48-bit MAC address.

Use `-S` to exclude incomplete addresses from the output:

```shell
etherlyzer format -f inventory.txt -S
```

Combine filtering and typo correction to retain complete
addresses after attempting supported corrections:

```shell
etherlyzer format -f inventory.txt --fix-typos -S
```

A complete hexadecimal representation does not establish
IEEE registration, device identity, or legitimate use.

## Command Pipelines

When standard output is redirected or connected to another
command, EtherLyzer automatically selects raw output unless
an explicit output format is specified.

Format and normalize an address inventory before resolving
its IEEE registry assignments:

```shell
etherlyzer format -f inventory.txt --fix-typos -S | etherlyzer identify
```

Write standardized addresses to a new file:

```shell
etherlyzer format -f inventory.txt -S > normalized.txt
```

Raw output can also be explicitly requested using `-o raw`:

```shell
etherlyzer format -f inventory.txt -o raw
```

## Reference

See the [Format command reference](../reference/cli/format.md)
for the complete argument specification.
