# Identification

The `identify` command resolves MAC addresses against
EtherLyzer's local IEEE registry database to identify registered
assignments and their associated organizations.

## Basic Usage

Identify the organization associated with a MAC address:

```shell
etherlyzer identify 00:20:AF:1B:07:FA
```

The command returns the applicable IEEE registry, registered
assignment, associated organization, and address classification.

To retrieve only the registered organization name:

```shell
etherlyzer identify 00:20:AF:1B:07:FA -o raw
```

Output:

```text
3COM
```

:::{important}
An IEEE registry assignment identifies the organization associated
with an allocation, not necessarily the manufacturer or owner
of the device using the address.
:::

## Supported Input Sources

| Source | Example |
|---|---|
| Individual address | `etherlyzer identify 00:20:AF:1B:07:FA` |
| Text file | `etherlyzer identify -f macs.txt` |
| Interactive input | `etherlyzer identify -b` |
| Standard input | `Get-Content macs.txt \| etherlyzer identify` |

Interactive input accepts one address per line.
Terminate input with `;;;` on a separate line.

## Lookup Results

Identification results contain registration information alongside
address classification metadata.

| Field | Description |
|---|---|
| Line | Original input line number |
| Input | Address supplied for identification |
| Registry | IEEE registry containing the resolved assignment |
| Assignment | Registered hexadecimal prefix |
| Organization | Organization associated with the assignment |
| Form | Address administration and delivery classification |
| Identity | Structural interpretation of the address |
| Resolution | Classification of the address resolution |

Original line numbers are retained even when unsuccessful
lookups are omitted, allowing results to be correlated with
their original input.

## Unsuccessful Lookups

By default, addresses without a resolved registry assignment
are omitted from the results.

Use `-p` or `--preserve-bad-entries` to retain them:

```shell
etherlyzer identify -f inventory.txt -p
```

Unsuccessful lookups retain their original input, line number,
and address classification, while unavailable registration
fields are represented by `-`.

This is useful when correlating identification results with
device inventories or investigating unresolved addresses.

:::{note}
An unsuccessful lookup does not necessarily indicate a malformed
address. Locally administered, randomized, multicast, reserved,
and unregistered addresses may not resolve to conventional
IEEE assignments.
:::

## Output Formatting

Use `-o` to select the output representation.

| Format | Purpose |
|---|---|
| `text` | Human-readable tabular report |
| `json` | Structured programmatic consumption |
| `csv` | Spreadsheet and tabular data processing |
| `raw` | Organization names without report metadata |

Export identification results while retaining unsuccessful
lookups:

```shell
etherlyzer identify -f inventory.txt -p -o csv > results.csv
```

Retrieve organization names only:

```shell
etherlyzer identify -f inventory.txt -o raw
```

When standard output is redirected or connected to another
command, raw output is selected automatically unless an explicit
output format is specified.

## Command Pipelines

Identification can be combined with formatting to process
inconsistently represented MAC addresses.

```shell
etherlyzer format -f inventory.txt -S | etherlyzer identify
```

Supported typo correction can be applied before identification:

```shell
etherlyzer format -f inventory.txt --fix-typos -S | etherlyzer identify
```

### Organization Frequency Analysis

Using PowerShell, group resolved organization names and
sort them by occurrence count:

```powershell
etherlyzer identify -f inventory.txt |
    Group-Object |
    Sort-Object Count -Descending
```

The resulting counts describe the frequency of resolved
organization assignments within the supplied address collection.

They do not necessarily represent the number of unique devices.

## Understanding Lookup Results

IEEE registry assignments describe registered address allocations.
They do not authenticate the identity of an individual device.

Observed addresses may be randomized, spoofed, locally assigned,
or otherwise unrelated to the organization associated with
their registered prefix.

Registration information should therefore be treated as
allocation metadata rather than definitive device identification.

For detailed address classification, allocation ranges,
and associated organizational blocks, use
[`inspect`](inspect.md):

```shell
etherlyzer inspect mac 00:20:AF:1B:07:FA -a
```

## Reference

See the [Identify command reference](../reference/cli/identify.md)
for the complete argument specification.
