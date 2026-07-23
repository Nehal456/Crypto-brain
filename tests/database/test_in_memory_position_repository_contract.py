from database.repositories.in_memory_position_repository import (
    InMemoryPositionRepository,
)

from tests.database.contracts.position_repository_contract import (
    PositionRepositoryContract,
)


class TestInMemoryPositionRepository(
    PositionRepositoryContract
):
    def create_repository(self):
        return InMemoryPositionRepository()
