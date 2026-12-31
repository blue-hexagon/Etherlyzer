# Introduction to EtherLyzer

Ethernet addressing is considerably more complex than the conventional
assumption that the first 24 bits of a MAC address identify its
manufacturer.

IEEE defines multiple allocation schemes with different prefix lengths,
overlapping identifier namespaces, legacy assignments, and distinct
rules governing individual, group, and locally administered addresses.

Correct interpretation requires an understanding of allocation
boundaries, identifier structures, address-bit semantics, and the
standards governing their use.

## The problem

The complexity of IEEE addressing introduces several edge cases that
conventional MAC address lookups can overlook or misinterpret.

- A 36-bit MA-S or legacy IAB allocation may exist within an enclosing
  24-bit prefix, potentially causing a conventional OUI lookup to
  identify the enclosing registrant rather than the actual allocation
  holder.

- Group addresses may be derived from registered allocations by
  manipulating the I/G bit, subject to allocation-specific rules.

- Locally administered addresses introduce further complexity through
  the Structured Local Address Plan (SLAP).

- Incomplete MAC address prefixes may introduce ambiguity when resolving
  assignments.

## EtherLyzer's approach

EtherLyzer addresses these complexities through:

- Longest-prefix matching
- Allocation-aware lookup rules
- Conditional exclusions
- Explicit identifier classifications
- Detailed structural analysis

Rather than simply returning a vendor name, EtherLyzer examines what
an identifier represents, how it is constructed, which allocations or
registrations it relates to, and what can reliably be established from
the available evidence.

It distinguishes registry-derived matches from structural
interpretations, respects the limitations of individual allocation
schemes, and avoids treating incomplete or ambiguous evidence as
definitive.
