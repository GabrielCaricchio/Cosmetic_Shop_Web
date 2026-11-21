import pytest

from app.infra.database.unit_of_work import SqlAlchemyUnitOfWork


async def test_unit_of_work_commits_and_closes_after_success() -> None:
    session = FakeSession()
    unit_of_work = SqlAlchemyUnitOfWork(
        lambda: session,
        lambda current_session: FakeRepositories(current_session),
    )

    async with unit_of_work as transaction:
        assert transaction.repositories.session is session
        await transaction.commit()

    assert session.committed
    assert not session.rolled_back
    assert session.closed


async def test_unit_of_work_rolls_back_and_closes_after_failure() -> None:
    session = FakeSession()
    unit_of_work = SqlAlchemyUnitOfWork(
        lambda: session,
        lambda current_session: FakeRepositories(current_session),
    )

    with pytest.raises(RuntimeError, match="operation failed"):
        async with unit_of_work:
            raise RuntimeError("operation failed")

    assert session.rolled_back
    assert session.closed


class FakeSession:
    def __init__(self) -> None:
        self.committed = False
        self.rolled_back = False
        self.closed = False

    async def begin(self) -> None:
        return None

    async def commit(self) -> None:
        self.committed = True

    async def rollback(self) -> None:
        self.rolled_back = True

    async def close(self) -> None:
        self.closed = True


class FakeRepositories:
    def __init__(self, session: FakeSession) -> None:
        self.session = session
