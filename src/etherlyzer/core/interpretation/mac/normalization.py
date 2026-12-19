from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType

from etherlyzer.core.interpretation.mac.constants import (
    BALANCED_WRAPPER_AFFIXES,
    HEX_DIGITS,
    STRICT_AFFIX,
    AffixTolerance,
    ToleranceMatrix,
)
from etherlyzer.exceptions import (
    InvalidCharacterError,
    NormalizedResultIsEmpty,
    NormalizedTooLongError,
    NormalizedTooShortError,
    UnbalancedWrapperError,
)


def filter_hex(mac: str, _except: str | None = None) -> str:
    if _except is not None and len(_except) != 1:
        raise ValueError("Except char must be exactly 1 character!")

    mac = mac.strip()
    allowed = set(HEX_DIGITS)
    if _except is not None:
        allowed.add(_except)
    mac = "".join(c for c in mac if c in allowed)
    return mac.lower()


def _validate_length(
    mac: str,
    normalized: str,
    *,
    require_full_address: bool,
) -> str:
    minimum = 12 if require_full_address else 6
    length = len(normalized)

    if length > 12:
        raise NormalizedTooLongError(f"Too many characters: {mac!r} -> {normalized!r}")

    if length == 0:
        raise NormalizedResultIsEmpty(
            f"Normalized result is empty! Did you pass anything valid?: {mac!r}"
        )
    if length < minimum:
        raise NormalizedTooShortError(f"Too few characters: {mac!r} -> {normalized!r}")

    return normalized


@dataclass(frozen=True, slots=True)
class MACFilterNormalizer:
    """Simple hex-filtering and length validation"""

    require_full_address: bool

    def __call__(self, mac: str, /) -> str:
        return _validate_length(
            mac,
            filter_hex(
                mac,
            ),
            require_full_address=self.require_full_address,
        )


@dataclass(frozen=True, slots=True)
class MACNormalizer:
    tolerance: ToleranceMatrix = field(default_factory=ToleranceMatrix)

    _separators: frozenset[str] = field(init=False, repr=False, compare=False)
    _affix_chars: str = field(init=False, repr=False, compare=False)
    _substitutions: Mapping[str, str] = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        if not isinstance(self.tolerance, ToleranceMatrix):
            raise TypeError("Expected a ToleranceMatrix instance.")

        substitutions = self.tolerance.typo_tolerance.value
        separators = self.tolerance.separator_tolerance.value
        affixes = self.tolerance.affix_tolerance.value

        # Preserve characters eligible for typo correction.
        affixes = affixes.difference(substitutions)

        object.__setattr__(self, "_separators", separators)
        object.__setattr__(self, "_affix_chars", "".join(affixes))
        object.__setattr__(
            self,
            "_substitutions",
            MappingProxyType(dict(substitutions)),
        )

    def normalize(self, mac: str, /, *, require_full_address: bool = False) -> str:
        """Normalize an identifier containing 6-12 hexadecimal digits."""

        content = self._remove_affixes(mac)
        normalized = self._normalize_content(content)

        return _validate_length(
            mac,
            normalized,
            require_full_address=require_full_address,
        )

    def _remove_affixes(self, mac: str) -> str:
        if self.tolerance.affix_tolerance is AffixTolerance.SEMI_STRICT:
            return self._unwrap_balanced(mac)

        return mac.strip(self._affix_chars)

    @staticmethod
    def _unwrap_balanced(mac: str) -> str:
        start = 0
        end = len(mac)

        while start < end:
            # Remove spaces surrounding each wrapper layer.
            while start < end and mac[start] in STRICT_AFFIX:
                start += 1

            while start < end and mac[end - 1] in STRICT_AFFIX:
                end -= 1

            if start == end:
                break

            closing = BALANCED_WRAPPER_AFFIXES.get(mac[start])

            if closing is None:
                break

            if end - start < 2 or mac[end - 1] != closing:
                raise UnbalancedWrapperError(f"Unbalanced affixes: {mac!r}")

            start += 1
            end -= 1

        return mac[start:end]

    def _normalize_content(self, mac: str) -> str:
        normalized = []

        for char in mac:
            if char in HEX_DIGITS:
                normalized.append(char.lower())

            elif char in self._separators:
                continue

            elif char in self._substitutions:
                normalized.append(self._substitutions[char])

            else:
                raise InvalidCharacterError(char=char, prenormalized=mac)

        return "".join(normalized)

    def __call__(self, mac: str, /, *, require_full_address: bool = False) -> str:
        return self.normalize(mac, require_full_address=require_full_address)
