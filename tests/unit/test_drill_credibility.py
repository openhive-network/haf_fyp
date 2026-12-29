from haf_fyp.credibility import is_insufficient_privilege


class _PgError(Exception):
    def __init__(self, pgcode: str) -> None:
        super().__init__(pgcode)
        self.pgcode = pgcode


def test_permission_denied_sqlstate_is_insufficient_privilege() -> None:
    assert is_insufficient_privilege(_PgError("42501")) is True


def test_other_errors_are_not_insufficient_privilege() -> None:
    assert is_insufficient_privilege(_PgError("42P01")) is False
    assert is_insufficient_privilege(ValueError("no pgcode")) is False
