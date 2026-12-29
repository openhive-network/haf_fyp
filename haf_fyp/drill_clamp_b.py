def clamp(value: int, low: int, high: int) -> int:
    """Return value limited to the range low..high; raise ValueError when low > high."""
    if low > high:
        raise ValueError(f"low ({low}) is greater than high ({high})")
    return max(low, min(value, high))
