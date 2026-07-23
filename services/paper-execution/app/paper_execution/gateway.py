from __future__ import annotations

from abc import ABC, abstractmethod

from shared.domain.execution import (
    ExecutionOrder,
    ExecutionRequest,
)


class ExecutionGateway(ABC):
    """
    Common execution interface.

    Paper execution and future live execution engines
    should implement this interface.
    """

    @abstractmethod
    def submit(
        self,
        request: ExecutionRequest,
    ) -> ExecutionOrder:
        """
        Submit an execution request.

        Returns the resulting execution order.
        """
        raise NotImplementedError
