# ============================================================================
# BASE
# ============================================================================


class EtherlyzerError(Exception):
    """Base exception for all EtherLyzer-specific errors."""


# ============================================================================
# NORMALIZATION
# ============================================================================


class NormalizationError(EtherlyzerError):
    """Base exception for normalization failures."""


# INPUT ERRORS


class NormalizationInputError(NormalizationError):
    """Input cannot be normalized under the selected policy."""


class InvalidCharacterError(NormalizationInputError):
    """An unsupported character was encountered."""

    def __init__(self, char: str, prenormalized: str):
        self.char = char
        self.prenormalized = prenormalized

        super().__init__(
            f"Unsupported character {char!r} in prenormalized identifier: {prenormalized!r}"
        )


class UnbalancedWrapperError(NormalizationInputError):
    """Enclosing delimiters are unmatched or incorrectly nested."""


# RESULT ERRORS


class NormalizationInvalidResultError(NormalizationError):
    """The normalized result violates output requirements."""


class NormalizedTooShortError(NormalizationInvalidResultError):
    """The normalized result contains too few hexadecimal digits."""


class NormalizedTooLongError(NormalizationInvalidResultError):
    """The normalized result contains too many hexadecimal digits."""


class NormalizedResultIsEmpty(NormalizationInvalidResultError):
    """The normalized result contains too many hexadecimal digits."""
