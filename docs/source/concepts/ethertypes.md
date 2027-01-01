# EtherTypes

An **EtherType** is a 16-bit protocol identifier used in Ethernet frames to indicate how the subsequent frame contents
should be interpreted.

Where MAC addresses provide information about the source and destination of a frame, EtherTypes identify the
encapsulated protocol or an intermediate encapsulation structure.

EtherTypes are assigned and maintained by the IEEE Registration Authority.

## Ethernet Frame Structure

In a conventional untagged Ethernet II frame, the EtherType field immediately follows the source and destination MAC
addresses.

```text
 Destination   Source        EtherType    Payload       FCS
 MAC address   MAC address
┌─────────────┬─────────────┬────────────┬─────────────┬─────────┐
│ 6 octets    │ 6 octets    │ 2 octets   │ Variable    │ 4 octets│
└─────────────┴─────────────┴────────────┴─────────────┴─────────┘
```

For example, an EtherType of `0x0800` indicates that the encapsulated protocol is IPv4.

## Length/Type Field

IEEE 802.3 defines the 16-bit field following the MAC addresses as the **Length/Type field**.

Its interpretation depends on its numerical value:

| Decimal range | Hexadecimal range | Interpretation |
|--------------:|------------------:|----------------|
|        0–1500 | `0x0000`–`0x05DC` | Payload length |
|     1501–1535 | `0x05DD`–`0x05FF` | Undefined      |
|    1536–65535 | `0x0600`–`0xFFFF` | EtherType      |

When interpreted as a length, protocol identification is generally performed through additional Logical Link Control
(LLC) information.

Not every value within the EtherType range corresponds to a registered protocol.

## Common EtherTypes

| EtherType | Decimal | Protocol or purpose                    |
|----------:|--------:|----------------------------------------|
|  `0x0800` |    2048 | Internet Protocol version 4 (IPv4)     |
|  `0x0806` |    2054 | Address Resolution Protocol (ARP)      |
|  `0x8100` |   33024 | IEEE 802.1Q Customer VLAN Tag          |
|  `0x86DD` |   34525 | Internet Protocol version 6 (IPv6)     |
|  `0x8809` |   34825 | Slow Protocols (including LACP)        |
|  `0x8847` |   34887 | Multiprotocol Label Switching (MPLS)   |
|  `0x888E` |   34958 | EAP over LAN (EAPOL)                   |
|  `0x88A8` |   34984 | IEEE 802.1Q Service VLAN Tag           |
|  `0x88CC` |   35020 | Link Layer Discovery Protocol (LLDP)   |
|  `0x88E5` |   35045 | Media Access Control Security (MACsec) |

## VLAN Encapsulation

An EtherType does not necessarily identify the final payload protocol.

IEEE 802.1Q VLAN tagging introduces a four-octet tag between the source MAC address and the original Length/Type field.

The tag consists of:

- **TPID** — Tag Protocol Identifier (16 bits).
- **TCI** — Tag Control Information (16 bits).

For example, a VLAN-tagged IPv4 frame contains the following structure:

```text
Destination   Source       TPID     TCI      EtherType   Payload
MAC address   MAC address
┌────────────┬────────────┬────────┬────────┬───────────┬─────────┐
│ 6 octets   │ 6 octets   │ 0x8100 │ VLAN   │ 0x0800    │ IPv4    │
└────────────┴────────────┴────────┴────────┴───────────┴─────────┘
                          └───────────────┘
                            802.1Q Tag
```

Additional tags may be present in stacked VLAN encapsulations.

```{note}
EtherTypes, IP protocol numbers, and transport-layer port numbers are
distinct identifier namespaces.
```

## References

- [IEEE Registration Authority — EtherType](https://standards.ieee.org/products-programs/regauth/ethertype/)
- [RFC 9542 — Ethernet Protocol Parameters](https://www.rfc-editor.org/rfc/rfc9542.html#section-3)
- [IANA — IEEE 802 Numbers](https://www.iana.org/assignments/ieee-802-numbers/)
