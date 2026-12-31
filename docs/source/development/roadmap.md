# Milestones

This document outlines the development objectives and release criteria
for EtherLyzer. Future objectives are subject to refinement as the
project evolves.

## Version 1.0.0

{bdg-warning}`In development` {bdg-light}`First stable release`

Version 1.0.0 represents the first stable release of EtherLyzer,
establishing a reliable foundation for network identifier analysis,
well-defined public interfaces, and documented behavioral guarantees.

### Core functionality

- [x] Finalize MAC address normalization and validation.
- [x] Complete standards-aware address classification.
- [x] Finalize registry resolution and allocation matching.
- [x] Establish consistent handling of ambiguous and incomplete identifiers.
- [x] Finalize registry synchronization and offline operation.
- [ ] Establish consistent error handling across core functionality.

### Interface stability

- [ ] Define and stabilize the public Python API.
- [ ] Stabilize CLI commands, arguments, and options.
- [x] Establish consistent output schemas and rendering behavior.
- [x] Define public and internal interface boundaries.
- [ ] Establish compatibility and deprecation policies.

### Quality assurance

- [ ] Establish comprehensive regression tests for core functionality.
- [ ] Verify registry resolution and classification edge cases.
- [x] Verify normalization and validation boundary conditions.
- [x] Verify cross-platform compatibility.
- [ ] Validate registry synchronization and failure recovery.
- [x] Verify successful installation and operation in clean environments.

### Documentation

- [ ] Complete the Python API reference.
- [x] Complete the CLI reference.
- [ ] Finalize behavioral specifications.
- [x] Provide practical usage guides and examples.
- [x] Document internal architecture and design decisions.

### Release readiness

- [x] Verify package metadata and distribution artifacts.
- [x] Establish automated release and documentation workflows.
- [ ] Review runtime dependencies.
- [ ] Resolve outstanding release-blocking issues.

## Future development

The following capabilities are under consideration for future releases.
Their scope, implementation, and release targets have not yet been
established.

### IP address intelligence

{bdg-info}`Under consideration`

Extend EtherLyzer's analytical capabilities beyond Ethernet identifiers,
with particular emphasis on the relationship between Layer 2 and
Layer 3 addressing.

- IPv4 and IPv6 address classification and inspection.
- Network prefix and address range analysis.
- IANA special-purpose address registry integration.
- IP multicast and Ethernet multicast address mapping.
- Cross-layer address correlation and representation analysis.
