# Example Reference

This page provides reference examples for the MAC analysis submodule within Etherlyzer.

## Analyze a MAC Address Inventory

Normalize mixed-format input, classify address forms, select registered unicast allocations, and count inventory entries
by allocation holder.

This example requires the relevant IEEE registry datasets to be available.

```python
from collections import Counter

from etherlyzer import (
    MacForm,
    MacIdentityResult,
    MacResolution,
    inspect_mac,
    lookup_mac,
    normalize_strict,
)


def main() -> None:
    inventory = [
        "00000c000001",
        "ab:cd:ef:01:01:01",
        "0000.abcd.ef00",
        "AB 01 CF 03 00 AF",
        "33:33:00:00:00:01",
        "FF:FF:FF:FF:FF:FF",
        "not-a-mac",
        # Add more inventory entries here.
    ]

    # Normalize complete MAC addresses and retain rejected input.
    normalized: list[str] = []
    discarded: list[str] = []

    for address in inventory:
        try:
            normalized.append(normalize_strict(address))
        except ValueError:
            discarded.append(address)

    # Inspect each accepted address once.
    inspected = [inspect_mac(address) for address in normalized]

    # Separate ordinary address forms from special classifications.
    unicast: list[MacIdentityResult] = []
    multicast: list[MacIdentityResult] = []
    special: list[MacIdentityResult] = []

    for result in inspected:
        match result.form:
            case MacForm.LAA_UNICAST_ADDRESS | MacForm.UAA_UNICAST_ADDRESS:
                unicast.append(result)

            case MacForm.LAA_MULTICAST_ADDRESS | MacForm.UAA_MULTICAST_ADDRESS:
                multicast.append(result)

            case _:
                special.append(result)

    # Select ordinary unicast addresses with a matching MAC allocation.
    registered_resolutions = {
        MacResolution.REGISTERED_MAL,
        MacResolution.REGISTERED_MAM,
        MacResolution.REGISTERED_MAS,
        MacResolution.REGISTERED_IAB,
    }

    registered_unicast = [
        result for result in unicast if result.resolution in registered_resolutions
    ]

    # Count inventory entries by their registered allocation holder.
    organization_counts: Counter[str] = Counter()

    for result in registered_unicast:
        allocation = lookup_mac(result.structure.normalized)

        if allocation is not None:
            organization_counts[allocation.organization_name] += 1

    for key, value in {
        "accepted": len(normalized),
        "discarded": discarded,
        "ordinary_unicast": len(unicast),
        "ordinary_multicast": len(multicast),
        "special": len(special),
        "registered_unicast": len(registered_unicast),
    }.items():
        print(f"{key}: {value}")

    print("\nRegistered allocation holders:")
    for organization, count in organization_counts.most_common():
        print(f"{organization}: {count}")


if __name__ == "__main__":
    main()
```

## Inspect an Address and Read the Result

`inspect_mac()` returns a `MacIdentityResult`. The result separates the address's structure, classification, resolution
basis, and assessments.

```python
from etherlyzer import inspect_mac

result = inspect_mac("00:00:0C:12:34:56")

# Normalized address and structural properties.
print("Normalized:", result.structure.normalized)
print("Complete:", result.structure.is_complete)
print("Administration:", result.structure.administration.value)
print("Delivery:", result.structure.delivery.value)
print("Broadcast:", result.structure.is_broadcast)

# Classification and its resolution basis.
print("Form:", result.form.value)
print("Identity:", result.identity.value)
print("Resolution:", result.resolution.value)

# Assessments are a collection, not a single classification.
print("Assessments:")
for assessment in sorted(result.assessment, key=lambda item: item.label):
    print(f"- {assessment.label}: {assessment.description}")
```

The identity describes the identified address category. The resolution describes the basis for that interpretation. An
identity classification alone does not establish a registry match.
