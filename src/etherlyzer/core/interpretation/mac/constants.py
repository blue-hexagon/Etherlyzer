import string
from dataclasses import dataclass
from enum import Enum

### CONSTANTS
HEX_DIGITS = frozenset("0123456789ABCDEFabcdef")

### SEPRATORS
STRICT_SEPARATORS: frozenset[str] = frozenset({":", ".", "-", " "})
RELAXED_SEPARATORS: frozenset[str] = STRICT_SEPARATORS | {"_", ";", "\t"}
LENIENT_SEPARATORS: frozenset[str] = RELAXED_SEPARATORS | {"\r", "\n"}


### POSTFIX OR SUFFIX
# note: this structure is used for matching in normalization algorithm.
BALANCED_WRAPPER_AFFIXES: dict[str, str] = {
    "{": "}",
    "[": "]",
    "(": ")",
    "<": ">",
    '"': '"',
    "'": "'",
}
STRICT_AFFIX: frozenset[str] = frozenset(" \t\r\n")
SEMI_STRICT_AFFIX: frozenset[str] = STRICT_AFFIX | {*BALANCED_WRAPPER_AFFIXES.keys()}
# note: hence we only use keys here :)
RELAXED_AFFIX: frozenset[str] = STRICT_AFFIX | {*string.punctuation}
LENIENT_AFFIX: frozenset[str] = RELAXED_AFFIX | {
    *[c for c in string.ascii_letters if c not in string.hexdigits]
}

### TYPOS
STRICT_TYPOS: dict[str, str] = {}
RELAXED_TYPOS: dict[str, str] = {**STRICT_TYPOS, "o": "0", "O": "0"}
LENIENT_TYPOS: dict[str, str] = {
    **RELAXED_TYPOS,
    "i": "1",
    "I": "1",
    "l": "1",
    "L": "1",
    "s": "5",
    "S": "5",
    "ø": "0",
    "Ø": "0",
}


### MATRIX ELEMENTS
class TypoTolerance(Enum):
    STRICT = STRICT_TYPOS
    RELAXED = RELAXED_TYPOS
    LENIENT = LENIENT_TYPOS


class SeparatorTolerance(Enum):
    STRICT = STRICT_SEPARATORS
    RELAXED = RELAXED_SEPARATORS
    LENIENT = LENIENT_SEPARATORS


class AffixTolerance(Enum):
    STRICT = STRICT_AFFIX
    SEMI_STRICT = SEMI_STRICT_AFFIX
    RELAXED = RELAXED_AFFIX
    LENIENT = LENIENT_AFFIX


@dataclass(frozen=True, slots=True)
class ToleranceMatrix:
    typo_tolerance: TypoTolerance = TypoTolerance.STRICT
    separator_tolerance: SeparatorTolerance = SeparatorTolerance.STRICT
    affix_tolerance: AffixTolerance = AffixTolerance.STRICT


class ToleranceMatrixFactory:
    ALIASES = {  # noqa: RUF012
        "S": "STRICT",
        "SS": "SEMI_STRICT",
        "R": "RELAXED",
        "L": "LENIENT",
    }

    @classmethod
    def build(cls, build_str: str) -> ToleranceMatrix:
        typo, separator, affix = (cls.ALIASES[part] for part in build_str.upper().split("-"))

        return ToleranceMatrix(
            typo_tolerance=TypoTolerance[typo],
            separator_tolerance=SeparatorTolerance[separator],
            affix_tolerance=AffixTolerance[affix],
        )


class TolerancePreset(Enum):
    STRICT = ToleranceMatrix(  # Usecase: programmatic validation
        typo_tolerance=TypoTolerance.STRICT,
        separator_tolerance=SeparatorTolerance.STRICT,
        affix_tolerance=AffixTolerance.STRICT,
    )
    STANDARD = ToleranceMatrix(  # usecase: general-purpose (manual copy from logs)
        typo_tolerance=TypoTolerance.STRICT,
        separator_tolerance=SeparatorTolerance.STRICT,
        affix_tolerance=AffixTolerance.SEMI_STRICT,
    )
    IMPORT = ToleranceMatrix(  # usecase: importing messy datasets such as legacy inventories, manually compiled datasets and vendor-specific exports
        typo_tolerance=TypoTolerance.STRICT,
        separator_tolerance=SeparatorTolerance.RELAXED,
        affix_tolerance=AffixTolerance.SEMI_STRICT,
    )
    HUMAN_INPUT = ToleranceMatrix(  # usecase: recover human errors such as o/O = 0 or separators such as ; or _
        typo_tolerance=TypoTolerance.RELAXED,
        separator_tolerance=SeparatorTolerance.RELAXED,
        affix_tolerance=AffixTolerance.SEMI_STRICT,
    )
    OCR = ToleranceMatrix(  # usecase: recover errors more leniently (s S = 5, l i I = 1 etc) and allows NL/CR separators
        typo_tolerance=TypoTolerance.LENIENT,
        separator_tolerance=SeparatorTolerance.LENIENT,
        affix_tolerance=AffixTolerance.RELAXED,
    )
