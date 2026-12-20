# Normalization

EtherLyzer provides configurable normalization of Ethernet identifiers, accommodating everything from conventional MAC
address representations to irregular formatting, presentation artifacts and typographical errors.

Rather than applying a single universal normalization policy, EtherLyzer separates tolerance into three independently
configurable dimensions. This allows different consuming operations to establish appropriate input requirements without
maintaining separate normalization implementations.

## Tolerance Model

| Dimension     | Configuration        | Responsibility                                              |
|:--------------|:---------------------|:------------------------------------------------------------|
| Typographical | `TypoTolerance`      | Substitution of commonly mistyped characters.               |
| Separator     | `SeparatorTolerance` | Removal of supported separator characters.                  |
| Affix         | `AffixTolerance`     | Removal of surrounding characters and enclosing delimiters. |

Each dimension supports progressively more permissive tolerance levels.

| Dimension     | `STRICT`                | `SEMI_STRICT`     | `RELAXED`             | `LENIENT`                                     |
|:--------------|:------------------------|:------------------|:----------------------|:----------------------------------------------|
| Typographical | No substitutions        | —                 | Limited substitutions | Extended substitutions                        |
| Separator     | Conventional separators | —                 | Extended separators   | Multiline separators                          |
| Affix         | Spaces                  | Balanced wrappers | ASCII punctuation     | Non-hexadecimal ASCII letters and punctuation |

All dimensions default to `STRICT`.

## Separator Tolerance

Separator tolerance determines which characters may be removed from an identifier. Separators may be repeated, mixed or
irregularly distributed without requiring the input to conform to a recognized MAC address format.

| Character | Description     | `STRICT` | `RELAXED` | `LENIENT` |
|:----------|:----------------|:--------:|:---------:|:---------:|
| `:`       | Colon           |   Yes    |    Yes    |    Yes    |
| `.`       | Period          |   Yes    |    Yes    |    Yes    |
| `-`       | Hyphen-minus    |   Yes    |    Yes    |    Yes    |
| ` `       | ASCII space     |   Yes    |    Yes    |    Yes    |
| `_`       | Underscore      |    No    |    Yes    |    Yes    |
| `;`       | Semicolon       |    No    |    Yes    |    Yes    |
| `\t`      | Horizontal tab  |    No    |    Yes    |    Yes    |
| `\r`      | Carriage return |    No    |    No     |    Yes    |
| `\n`      | Line feed       |    No    |    No     |    Yes    |

Characters not listed above are unsupported as separators, including Unicode equivalents of otherwise supported
characters.

### Examples

| Input                  | Required separator tolerance | Normalized value |
|:-----------------------|:-----------------------------|:-----------------|
| `00:1A:2B:3C:4D:5E`    | `STRICT`                     | `001a2b3c4d5e`   |
| `001a.2b3c.4d5e`       | `STRICT`                     | `001a2b3c4d5e`   |
| `00:1a-2b.3c 4d:5e`    | `STRICT`                     | `001a2b3c4d5e`   |
| `001a::::2b3c::::4d5e` | `STRICT`                     | `001a2b3c4d5e`   |
| `00_1a_2b_3c_4d_5e`    | `RELAXED`                    | `001a2b3c4d5e`   |
| `00;1a;2b;3c;4d;5e`    | `RELAXED`                    | `001a2b3c4d5e`   |
| `001a\t2b3c\t4d5e`     | `RELAXED`                    | `001a2b3c4d5e`   |
| `001a\r\n2b3c\r\n4d5e` | `LENIENT`                    | `001a2b3c4d5e`   |
| `00/1a/2b/3c/4d/5e`    | Unsupported                  | —                |

Each allowed separator may appear more than once and be mingled with other allowed separators.

## Affix Tolerance

Affix tolerance determines which extraneous characters may be removed from the beginning and end of an identifier.

Unlike separators, affixes are position-dependent. Permitting a character as an affix does not permit its removal from
within an identifier.

| Tolerance     | Supported affixes                                                    | Structural requirements                         |
|:--------------|:---------------------------------------------------------------------|:------------------------------------------------|
| `STRICT`      | ASCII spaces                                                         | None                                            |
| `SEMI_STRICT` | ASCII spaces and supported wrappers                                  | Wrappers must be balanced and correctly nested. |
| `RELAXED`     | ASCII spaces and all ASCII punctuation (`string.punctuation`)        | None                                            |
| `LENIENT`     | All relaxed affixes and non-hexadecimal ASCII letters (`g–z`, `G–Z`) | None                                            |

Hexadecimal characters are never eligible for affix removal.

### Balanced Wrappers

Under `SEMI_STRICT`, enclosing delimiters must form matching pairs. Multiple layers of enclosing delimiters may be used,
provided they are correctly nested.

| Opening | Closing | Description            |
|:-------:|:-------:|:-----------------------|
|   `(`   |   `)`   | Parentheses            |
|   `[`   |   `]`   | Square brackets        |
|   `{`   |   `}`   | Curly brackets         |
|   `<`   |   `>`   | Angle brackets         |
|   `"`   |   `"`   | Double quotation marks |
|   `'`   |   `'`   | Single quotation marks |

### Examples

The following examples assume strict separator and typographical tolerance.

| Input                | `STRICT` | `SEMI_STRICT` | `RELAXED` | `LENIENT` |
|:---------------------|:--------:|:-------------:|:---------:|:---------:|
| `001a2b3c4d5e`       |   Yes    |      Yes      |    Yes    |    Yes    |
| `"001a2b3c4d5e"`     |    No    |      Yes      |    Yes    |    Yes    |
| `[001a2b3c4d5e]`     |    No    |      Yes      |    Yes    |    Yes    |
| `({001a2b3c4d5e})`   |    No    |      Yes      |    Yes    |    Yes    |
| `'''001a2b3c4d5e'''` |    No    |      Yes      |    Yes    |    Yes    |
| `(001a2b3c4d5e]`     |    No    |      No       |    Yes    |    Yes    |
| `001a2b3c4d5e]`      |    No    |      No       |    Yes    |    Yes    |
| `!001a2b3c4d5e!`     |    No    |      No       |    Yes    |    Yes    |
| `001a2b3c4d5e,`      |    No    |      No       |    Yes    |    Yes    |
| `x001a2b3c4d5e`      |    No    |      No       |    No     |    Yes    |
| `xyz001a2b3c4d5exyz` |    No    |      No       |    No     |    Yes    |
| `001a[2b3c]4d5e`     |    No    |      No       |    No     |    No     |
| `001a"2b3c4d5e`      |    No    |      No       |    No     |    No     |

## Typographical Tolerance

Typographical tolerance controls the substitution of visually similar characters commonly introduced through manual
transcription, keyboard input or optical character recognition (OCR).

Unlike separator and affix removal, typographical correction introduces inferred hexadecimal content and may therefore
affect the interpreted identity of an identifier.

| Characters | Replacement | `STRICT` | `RELAXED` | `LENIENT` |
|:-----------|:-----------:|:--------:|:---------:|:---------:|
| `o`, `O`   |     `0`     |    No    |    Yes    |    Yes    |
| `i`, `I`   |     `1`     |    No    |    No     |    Yes    |
| `l`, `L`   |     `1`     |    No    |    No     |    Yes    |
| `s`, `S`   |     `5`     |    No    |    No     |    Yes    |
| `ø`, `Ø`   |     `0`     |    No    |    No     |    Yes    |

No substitutions are performed under `STRICT`. Characters outside the supported substitution mappings cannot be
corrected through typographical tolerance.

### Examples

| Input          | Required typo tolerance | Normalized value |
|:---------------|:------------------------|:-----------------|
| `001a2b3c4d5e` | `STRICT`                | `001a2b3c4d5e`   |
| `OO1a2b3c4d5e` | `RELAXED`               | `001a2b3c4d5e`   |
| `00Ia2b3c4d5e` | `LENIENT`               | `001a2b3c4d5e`   |
| `00la2b3c4d5e` | `LENIENT`               | `001a2b3c4d5e`   |
| `001a2b3c4dSe` | `LENIENT`               | `001a2b3c4d5e`   |
| `øØ1a2b3c4d5e` | `LENIENT`               | `001a2b3c4d5e`   |
| `OOIa2b3c4dSe` | `LENIENT`               | `001a2b3c4d5e`   |

## Tolerance Matrix

The `ToleranceMatrix` combines the three independent tolerance dimensions into an immutable configuration object,
providing a total of 36 possible normalization policies.

| Configuration field   | Type                 | Default  |
|:----------------------|:---------------------|:---------|
| `typo_tolerance`      | `TypoTolerance`      | `STRICT` |
| `separator_tolerance` | `SeparatorTolerance` | `STRICT` |
| `affix_tolerance`     | `AffixTolerance`     | `STRICT` |

This allows permissive handling of presentation artifacts without necessarily enabling typographical correction, or vice
versa.

### Combined Examples

| Input                      | Typo    | Separator | Affix       |
|:---------------------------|:--------|:----------|:------------|
| `00:1A:2B:3C:4D:5E`        | Strict  | Strict    | Strict      |
| `00_1a_2b_3c_4d_5e`        | Strict  | Relaxed   | Strict      |
| `[00_1a_2b_3c_4d_5e]`      | Strict  | Relaxed   | Semi-strict |
| `!00_1a_2b_3c_4d_5e!`      | Strict  | Relaxed   | Relaxed     |
| `[OO:1a:2b:3c:4d:5e]`      | Relaxed | Strict    | Semi-strict |
| `((OO_Ia_2b_3c_4d_Se))`    | Lenient | Relaxed   | Semi-strict |
| `!øØ\nIa\n2b\n3c\n4d\nSe!` | Lenient | Lenient   | Relaxed     |

All examples above represent the normalized identifier `001a2b3c4d5e` under their respective configurations.

### Recommended Policies

Different input sources and operational boundaries may benefit from different tolerance configurations.

| Use case                       | Typo    | Separator | Affix       |
|:-------------------------------|:--------|:----------|:------------|
| Automated identity correlation | Strict  | Strict    | Strict      |
| Programmatic analysis          | Strict  | Relaxed   | Strict      |
| Network inventory ingestion    | Strict  | Relaxed   | Semi-strict |
| Interactive formatting         | Strict  | Lenient   | Relaxed     |
| Spreadsheet data cleaning      | Strict  | Lenient   | Relaxed     |
| OCR processing                 | Lenient | Lenient   | Semi-strict |
| Manual identifier recovery     | Lenient | Lenient   | Lenient     |

---

## Normalization and Validation

Normalization transforms an input into a standardized hexadecimal representation according to the selected tolerance
configuration. It does not, by itself, establish identifier completeness, authenticity or IEEE conformance.

| Property                         | Responsibility              |
|:---------------------------------|:----------------------------|
| Hexadecimal representation       | Normalization               |
| Consistent lowercase casing      | Normalization               |
| Supported character removal      | Normalization               |
| Supported character substitution | Normalization               |
| Identifier completeness          | Length validation           |
| Recognized input notation        | Format recognition          |
| IEEE allocation ownership        | Registry resolution         |
| Address structure and properties | Classification              |
| Operational suitability          | Context-specific validation |

Normalization is potentially lossy. Although the original hexadecimal content is preserved, removed characters and
inferred substitutions may not accurately reflect the user's intended identifier.

In particular, lenient affix removal is not equivalent to identifier extraction, and typographical correction cannot
guarantee that an inferred character is correct.

The consuming operation should select the least permissive tolerance configuration sufficient for its input
requirements.
