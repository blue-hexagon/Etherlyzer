from itertools import product

import pytest

from etherlyzer.core.interpretation.mac.constants import (
    AffixTolerance,
    SeparatorTolerance,
    ToleranceMatrix,
    ToleranceMatrixFactory,
    TypoTolerance,
)
from etherlyzer.core.interpretation.mac.normalization import MACFilterNormalizer, MACNormalizer


@pytest.fixture
def tolerance_template() -> str:
    return "S-S-S"


@pytest.fixture
def mac_normalizer(
    tolerance_template: str,
) -> MACNormalizer:
    return MACNormalizer(tolerance=ToleranceMatrixFactory.build(tolerance_template))


@pytest.fixture
def mac_filter_normalizer() -> MACFilterNormalizer:
    return MACFilterNormalizer(require_full_address=True)


MATRICES = [
    pytest.param(
        ToleranceMatrix(typo, separator, affix),
        id=f"T({typo.name})-S({separator.name})-AX({affix.name})",
    )
    for typo, separator, affix in product(
        TypoTolerance,
        SeparatorTolerance,
        AffixTolerance,
    )
]


@pytest.fixture(params=MATRICES)
def matrix(request) -> ToleranceMatrix:
    return request.param
