"""Task execution with quota enforcement and failure refunds."""

import asyncio
import logging
from datetime import datetime

from .actions import ActionRegistry
from .models import Task, TaskStatus
from .quota import UserQuotaManager

logger = logging.getLogger(__name__)


class TaskExecutor:
    def __init__(
        self,
        quota_manager: UserQuotaManager,
        action_registry: ActionRegistry,
        timeout_seconds: float,
    ) -> None:
        self.quota_manager = quota_manager
        self.action_registry = action_registry
        self.timeout_seconds = timeout_seconds

    async def execute_task(self, task: Task, execution_time: datetime) -> None:
        try:
            action = self.action_registry.get(task.action_type)
        except KeyError:
            logger.error("Task %s has invalid action type %s", task.task_id, task.action_type)
            task.status = TaskStatus.FAILED
            return

        if not self.quota_manager.try_consume_quota(task.user_id, task.quota_cost):
            task.status = TaskStatus.SKIPPED_QUOTA
            return

        task.status = TaskStatus.RUNNING
        try:
            await asyncio.wait_for(
                action.execute(task.params),
                timeout=self.timeout_seconds,
            )
        except Exception:
            task.status = TaskStatus.FAILED
            self.quota_manager.refund_quota(task.user_id, task.quota_cost)
            logger.exception("Task %s failed; quota refunded", task.task_id)
            return

        task.status = TaskStatus.COMPLETED
        task.last_run_date = execution_time.date().isoformat()
        logger.info("Task %s completed", task.task_id)
