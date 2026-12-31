# Inspection

The `inspect` command examines Ethernet identifiers,
addressing properties, IEEE registry assignments, and
associated organizational allocations.

Unlike [`identify`](identify.md), which focuses on
registration lookups, inspection provides structural
classification, numerical representations, and detailed
allocation analysis.

## Supported Identifiers

| Identifier | Example |
|---|---|
| MAC address | `etherlyzer inspect mac 00:00:0c:12:34:56` |
| MAC assignment prefix | `etherlyzer inspect mac 00000c` |
| EtherType | `etherlyzer inspect ethertype 0800` |
| IEEE organizational identifier | `etherlyzer inspect identifier 00000c` |

The available inspection properties depend on the identifier
type and applicable registry assignment.

## MAC Address Inspection

Inspect a complete MAC address:

```shell
etherlyzer inspect mac 00:00:00:01:01:01
```

MAC inspection provides several categories of information.

| Section | Contents |
|---|---|
| Input | Address value, length, and recognized representation |
| IEEE Identity | Address form, identity, registration, and applicable SLAP quadrant |
| Assessment | Structural conformance and registration assessment |
| Representations | Canonical, bit-reversed, numerical, and binary representations |
| Address Properties | Special-purpose addresses and addressing bits |
| IEEE Registry | Organization information and allocation metadata |

The available sections depend on the structural properties
of the supplied address and whether an applicable registry
assignment can be resolved.

## Address Classification

MAC addresses are classified using the Universal/Local
(U/L) and Individual/Group (I/G) bits.

```{mermaid}
flowchart TD
    A[MAC Address] --> B[Address Classification]

    B --> C[Universal]
    B --> D[Local]

    C --> E[Individual]
    C --> F[Group]

    D --> G[Individual]
    D --> H[Group]

    E --> I[EUI-48 Allocation Analysis]
    F --> J[Group Address Analysis]

    G --> K[SLAP Analysis]
    H --> L[Local Group Analysis]

    K --> M[ELI / CID]
    K --> N[AAI / SAI / Reserved]
```

| Address form | U/L | I/G | Inspection focus |
|---|---|---|---|
| Universal Individual | 0 | 0 | EUI-48-compatible identifiers and registered allocations |
| Universal Group | 0 | 1 | Group addressing and recognized protocol mappings |
| Local Individual | 1 | 0 | SLAP classification and applicable CID assignments |
| Local Group | 1 | 1 | Locally administered group addressing and special-purpose addresses |

These classifications describe addressing properties,
not separate IEEE registries.

Special-purpose addresses, including the all-zero address
and Ethernet broadcast address, require additional
interpretation beyond their addressing bits.

:::{important}
SLAP classification is structural. Matching a quadrant's
bit pattern does not establish that the address was assigned
according to the corresponding addressing scheme.
:::

For additional background, see {doc}`../concepts/mac-addresses`
and {doc}`../concepts/ieee-registries`.

## Address Assessment

EtherLyzer distinguishes structural conformance from
registration and individual address assignment.

| Assessment | Interpretation |
|---|---|
| Structurally Conformant | The identifier conforms to the applicable structural addressing rules. |
| Registered Candidate | The complete identifier falls within an eligible registered allocation. |

These assessments describe different properties of an
identifier and may apply simultaneously.

:::{note}
Structural conformance does not establish IEEE registration.
Likewise, membership in a registered allocation does not
establish that the individual address has been assigned
to a device.
:::

## Allocation Information

When an applicable IEEE assignment is resolved, inspection
provides registration metadata, including:

- Registered organization name and address.
- Registry and assignment prefix.
- Allocation range.
- Prefix length and remaining address bits.
- Address capacity.
- Legacy allocation status.

For example, the MA-L assignment `00:00:0C` describes
the following address range:

| Property | Value |
|---|---|
| Registry | MA-L |
| Assignment | `00:00:0C` |
| Range start | `00:00:0C:00:00:00` |
| Range end | `00:00:0C:FF:FF:FF` |
| Prefix length | 24 bits |
| Address bits | 24 bits |
| Address capacity | 16,777,216 |

Address capacity describes the number of possible identifiers
within an allocation, not the number of assigned or active
devices.

## Organizational Allocation Analysis

Organizations may hold multiple IEEE-registered allocations
across different registry types.

EtherLyzer can correlate an inspected assignment with other
registered blocks associated with the same organization.

### Allocation Statistics

Use `-s` or `--show-vendor-stats` to examine associated
allocation counts and address capacities:

```shell
etherlyzer inspect mac 10:7B:EF:AF:AF:FF -s
```

Illustrative output:

```text
Associated Allocations
  Total
    Blocks     : 72
    Capacity   : 1,207,959,552
  MA-L
    Blocks     : 72
    Capacity   : 1,207,959,552
```

Statistics provide an overview of the organization's
registered allocation footprint across supported registries.

### Associated Allocations

Use `-b` or `--show-vendor-blocks` to list related
registered assignments:

```shell
etherlyzer inspect mac 10:7B:EF:0F:0D:1C -b
```

Example excerpt:

```text
Registered Blocks
  [L] 00:13:49    [L] 00:19:CB    [L] 00:23:F8
  [L] 00:A0:C5    [L] 04:23:36    [L] 04:BF:6D
  ...
```

Registry markers distinguish allocations of different sizes.

| Marker | Registry | Prefix length | Address capacity |
|---|---|---:|---:|
| `L` | MA-L | 24 bits | 16,777,216 |
| `M` | MA-M | 28 bits | 1,048,576 |
| `S` | MA-S | 36 bits | 4,096 |
| `B` | IAB | 36 bits | 4,096 |

Use `-a` or `--all` to include both allocation statistics
and associated registered blocks:

```shell
etherlyzer inspect mac 10:7B:EF:0F:0D:1C -a
```

:::{note}
Organizational correlation is based on available IEEE
registration information and recorded organizational identities.

It does not establish current legal ownership, the number
of manufactured devices, or actual address utilization.
:::

## EtherType Inspection

Inspect an Ethernet protocol identifier:

```shell
etherlyzer inspect ethertype 0800
```

EtherType inspection examines the supplied identifier
and its applicable IEEE registry information.

## Organizational Identifier Inspection

Inspect an IEEE organizational identifier:

```shell
etherlyzer inspect identifier 00000c
```

This allows registered identifiers to be examined
independently of a complete MAC address.

## Reference

See the [Inspect command reference](../reference/cli/inspect.md)
for the complete argument specification.
