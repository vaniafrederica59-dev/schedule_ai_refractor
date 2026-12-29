"""Action strategies and their registry."""

import asyncio
import logging
from abc import ABC, abstractmethod
from typing import Any, Dict

logger = logging.getLogger(__name__)


class BaseAction(ABC):
    @abstractmethod
    async def execute(self, params: Dict[str, Any]) -> None:
        """Execute an action using its parameters."""

    @staticmethod
    def _target(params: Dict[str, Any]) -> str:
        target = params.get("target")
        if not target:
            raise ValueError("Action parameter 'target' is required")
        return str(target)


class SyncAction(BaseAction):
    async def execute(self, params: Dict[str, Any]) -> None:
        target = self._target(params)
        await asyncio.sleep(0.01)
        logger.info("Sync action completed for %s", target)


class BackupAction(BaseAction):
    async def execute(self, params: Dict[str, Any]) -> None:
        target = self._target(params)
        await asyncio.sleep(0.01)
        logger.info("Backup action completed for %s", target)


class DeleteAction(BaseAction):
    async def execute(self, params: Dict[str, Any]) -> None:
        target = self._target(params)
        await asyncio.sleep(0.01)
        logger.info("Delete action completed for %s", target)


class ActionRegistry:
    def __init__(self) -> None:
        self._actions: Dict[str, BaseAction] = {}

    def register(self, action_type: str, strategy: BaseAction) -> None:
        self._actions[action_type] = strategy

    def get(self, action_type: str) -> BaseAction:
        try:
            return self._actions[action_type]
        except KeyError:
            raise KeyError("Unknown action type: {}".format(action_type))
