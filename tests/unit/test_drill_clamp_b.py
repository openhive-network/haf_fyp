import pytest

from haf_fyp.drill_clamp_b import clamp


@pytest.mark.parametrize("value, want", [(-5, 1), (4, 4), (99, 10)])
def test_clamp_limits_value_to_range(value: int, want: int) -> None:
    assert clamp(value, 1, 10) == want


def test_clamp_rejects_inverted_range() -> None:
    with pytest.raises(ValueError, match="greater than"):
        clamp(5, 10, 1)
