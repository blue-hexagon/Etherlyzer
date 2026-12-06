# Validate MAC Addresses (WIP)

The `validate` command checks and normalizes MAC address input without attempting typo correction.

Valid input is normalized, while malformed input is identified and reported with a validation mask describing the
detected problems.

Unlike [`format`](format.md), which supports corrective formatting, `validate` preserves the distinction between
accepted and malformed input.

For details about validation masks and their interpretation, see {doc}`../concepts/validation`.

## Basic usage

Validate a single MAC address:

```text
etherlyzer validate 00:11:22:33:44:55
```

For multiple addresses, use `-b` or `--bulk` to enter input interactively:

```text
etherlyzer validate -b
```

Terminate bulk input by entering `;;;` on a separate line.

## Input validation

EtherLyzer accepts different textual representations of MAC addresses and normalizes successfully validated input.

| Input                  | Classification | Reason                          |
|------------------------|----------------|---------------------------------|
| `00:11:22:33:44:55`    | Valid          | Colon-separated hexadecimal     |
| `00-11-22-33-44-55`    | Valid          | Hyphen-separated hexadecimal    |
| `0011.2233.4455`       | Valid          | Cisco-style hexadecimal         |
| `001122334455`         | Valid          | Twelve hexadecimal digits       |
| `00:11:22:33:44`       | Invalid        | Insufficient hexadecimal digits |
| `00:11:22:33:44:55:66` | Invalid        | Excess hexadecimal digits       |
| `00:11:22:33:44:ZZ`    | Invalid        | Non-hexadecimal characters      |

Validation is not limited to conventional separator placement. Some unconventional arrangements may still be normalized
successfully.

### Validation masks

Malformed input is reported using validation masks that describe the problems detected during processing.

These can help distinguish between incorrect address lengths, unexpected characters, and other input irregularities.

:::{note} Validation checks whether input can be accepted and normalized as a MAC address representation.

For the meaning of individual validation masks, see {doc}`../concepts/validation`.
:::

## Output controls

The command provides three toggles for controlling validation output.

| Option                   | Purpose                                |
|--------------------------|----------------------------------------|
| `-l, --skip-empty-lines` | Skips reporting of invalid empty lines |
| `-i, --only-invalid`     | Only report invalid MAC addresses      |
| `-v, --only-valid`       | Only report valid MAC addresses        |

These options can be combined.

## Complete validation example

The following example combines bulk input and only returning invalid entries:

```text
etherlyzer validate -b -li
```

Input:

```text
Paste MAC addresses. Type ;;; and press <Enter> when done:

001a2b3c4d5e
001a2b3c4d5
001a2b3c4d5e6
001a2b3c4d5?
001a2b3c4d5O


001a2b3c4d5I
001a2b3c4d5L
001a2b3c4d5S
;;;
```

Output:

```text
╭──────┬───────────────┬──────────┬───────────────┬───────────────╮
│ Line │ Input         │ Validity │ Mask          │ Normalized    │
├──────┼───────────────┼──────────┼───────────────┼───────────────┤
│    3 │ 001a2b3c4d5   │ Invalid  │ vvvvvvvvvvvM  │ 001a2b3c4d5   │
│    4 │ 001a2b3c4d5e6 │ Invalid  │ vvvvvvvvvvvvV │ 001a2b3c4d5e6 │
│    5 │ 001a2b3c4d5?  │ Invalid  │ vvvvvvvvvvvM  │ 001a2b3c4d5   │
│    6 │ 001a2b3c4d5O  │ Invalid  │ vvvvvvvvvvvr  │ 001a2b3c4d5O  │
│    9 │ 001a2b3c4d5I  │ Invalid  │ vvvvvvvvvvvl  │ 001a2b3c4d5I  │
│   10 │ 001a2b3c4d5L  │ Invalid  │ vvvvvvvvvvvl  │ 001a2b3c4d5L  │
│   11 │ 001a2b3c4d5S  │ Invalid  │ vvvvvvvvvvvl  │ 001a2b3c4d5S  │
╰──────┴───────────────┴──────────┴───────────────┴───────────────╯
```

## Practical workflows

### Identify malformed entries in an inventory

### Prepare normalized input

### Review unconventional address notation

## Command reference

Exactly one input source, `mac` or `-b`, must be provided.
