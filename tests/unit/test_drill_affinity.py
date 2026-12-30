"""affinity.squash away from the default half_at."""

import pytest

from haf_fyp import affinity


@pytest.mark.parametrize("half_at", [0.5, 1.0, 8.0])
def test_squash_is_one_half_at_the_versions_half_at(half_at: float) -> None:
    assert affinity.squash(half_at, half_at) == pytest.approx(0.5)


def test_squash_scales_raw_affinity_by_half_at() -> None:
    squashed = [affinity.squash(raw, 8.0) for raw in (0.0, 2.0, 8.0, 24.0)]
    assert squashed == pytest.approx([0.0, 0.2, 0.5, 0.75])
