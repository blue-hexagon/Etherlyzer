# Configuration

EtherLyzer supports configuration through environment
variables, configuration files, and programmatic initialization.

Configuration is initialized lazily on first access and retained
for subsequent operations.

## Configuration Precedence

Unless explicitly configured through the Python API, settings
are resolved in the following order:

1. Process environment variables.
2. Values from the selected `../../../etherlyzer.env` file.
3. Built-in `EtherlyzerKnobs` defaults.

Higher-priority values take precedence over lower-priority values.

Programmatic configuration takes precedence over all environment-based
configuration by replacing the active configuration instance.

```{mermaid}
flowchart TD
    A{Programmatic configuration?}
    A -->|No| B["Automatic configuration"]
    A -->|Yes| C["User-supplied configuration"]

    B --> D["Configuration precedence
    1. Environment variables
    2. etherlyzer.env
    3. Built-in defaults"]

    D --> E[Active configuration]
    C --> E
```

## Programmatic Configuration

When using EtherLyzer as a Python library, supply an explicit
configuration instance using `configure()`:

```python
from etherlyzer.config import (
    EtherlyzerKnobs,
    MACCasing,
    configure,
)

configure(
    EtherlyzerKnobs(
        mac_separator=".",
        mac_block_size=4,
        mac_case=MACCasing.UPPER,
        show_sync_messages=False,
    )
)
```

Subsequent configuration-dependent operations use the supplied
settings without requiring modules to be reloaded.

If configuration is supplied before the first configuration
access, environment-based configuration loading is bypassed.

:::{note}
Programmatic configuration replaces the entire active configuration.
Unspecified fields receive their built-in dataclass defaults rather
than inheriting values from the previous configuration.
:::

### Partial Configuration Overrides

Use `dataclasses.replace()` to modify selected settings while
preserving the remaining active configuration:

```python
from dataclasses import replace

from etherlyzer.config import (
    etherlyzer_knobs,
    configure,
)

configure(
    replace(
        etherlyzer_knobs.current,
        mac_separator=":",
        mac_block_size=2,
    )
)
```

### Inspect the Active Configuration

The current configuration instance is accessible through
`etherlyzer_knobs.current`:

```python
from etherlyzer.config import etherlyzer_knobs

print(etherlyzer_knobs.current)
print(etherlyzer_knobs.mac_separator)
```

Configuration instances are immutable. Use `configure()` to
replace the active instance.

## Configuration File Discovery

EtherLyzer searches for `../../../etherlyzer.env` starting from the
current working directory and continuing upward through its
parent directories.

The first matching file is selected.

If no file is found, EtherLyzer uses:

```python
DEFAULT_CACHE_DIR / "etherlyzer.env"
```

The cache directory is resolved using `platformdirs`:

```python
user_cache_dir(
    appname="etherlyzer",
    appauthor="Manjana",
    version="1.0",
    ensure_exists=True,
)
```

If the fallback configuration file does not exist, it is
created from the packaged configuration template.

:::{important}
Only one configuration file is selected.
Project-specific and platform-specific configuration files
are not merged.
:::

## Environment Variables

Process environment variables take precedence over values
defined in the selected configuration file.

Given the following `../../../etherlyzer.env`:

```text
MAC_SEPARATOR=:
MAC_BLOCK_SIZE=2
MAC_CASE=lower
```

If the process environment also defines `MAC_SEPARATOR=-`,
the effective configuration becomes:

| Setting | Effective value | Source |
|---|---|---|
| `MAC_SEPARATOR` | `-` | Process environment |
| `MAC_BLOCK_SIZE` | `2` | Configuration file |
| `MAC_CASE` | `lower` | Configuration file |
| `FIELD_SEPARATOR` | `;` | Built-in default |

### Value Interpretation

- Variable names correspond to uppercase dataclass field names.
- Empty strings are explicitly configured values, not missing values.
- Boolean values accept `true`, `false`, `yes`, `no`, `on`,
  `off`, `1`, and `0`, case-insensitively.
- Enum values are resolved using case-insensitive member names.
- Invalid configuration values raise an exception during loading.

Editing a configuration file does not automatically update
an already initialized configuration instance.

Restart the application to reliably reload environment-based
configuration.

## Configuration Options

| Variable | Built-in default | Description |
|---|---|---|
| `DB_UPDATE_INTERVAL_HOURS` | `168` | Maximum age of local IEEE registry data before synchronization |
| `FIELD_SEPARATOR` | `;` | Field delimiter; exactly one character |
| `MAC_SEPARATOR` | `.` | MAC separator: `:`, `-`, `.`, or an empty string |
| `MAC_BLOCK_SIZE` | `4` | Hexadecimal digits per block: `2`, `4`, or `12` |
| `MAC_CASE` | `upper` | Hexadecimal casing: `upper` or `lower` |
| `TYPO_TOLERANCE` | `strict` | Normalization tolerance: `strict`, `relaxed`, or `lenient` |
| `EXPAND_CSV_OUTPUT` | `false` | Enable expanded CSV output |
| `SHOW_SYNC_MESSAGES` | `false` | Display registry synchronization messages |
| `DEBUG_ETHERLYZER` | `false` | Enable EtherLyzer debugging |

These defaults represent the values defined by
`EtherlyzerKnobs`. Values supplied by the packaged
configuration template may differ.

### Synchronization Intervals

`DB_UPDATE_INTERVAL_HOURS` accepts a positive integer or
one of the following symbolic interval aliases:

| Alias | Hours |
|---|---:|
| `hourly` | 1 |
| `daily` | 24 |
| `twice-weekly` | 84 |
| `weekly` | 168 |
| `fortnightly` | 336 |
| `twice-monthly` | 360 |
| `monthly` | 720 |
| `quarterly` | 2160 |
| `yearly` | 8760 |

Intervals represent fixed durations rather than
calendar-aware calculations.

## Example Configuration

```text
# Registry synchronization
DB_UPDATE_INTERVAL_HOURS=fortnightly
SHOW_SYNC_MESSAGES=true

# Output formatting
FIELD_SEPARATOR=";"
EXPAND_CSV_OUTPUT=false

# MAC address formatting
MAC_SEPARATOR=:
MAC_BLOCK_SIZE=2
MAC_CASE=lower

# Input normalization
TYPO_TOLERANCE=lenient

# Diagnostics
DEBUG_ETHERLYZER=false
```
