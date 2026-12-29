"""Timezone-aware daily task scheduling."""

import asyncio
from datetime import datetime, tzinfo
from typing import List

from .executor import TaskExecutor
from .models import Task
from .quota import UserQuotaManager


class DailyTaskScheduler:
    def __init__(
        self,
        tasks: List[Task],
        executor: TaskExecutor,
        quota_manager: UserQuotaManager,
        timezone: tzinfo,
    ) -> None:
        self.tasks = tasks
        self.executor = executor
        self.quota_manager = quota_manager
        self.timezone = timezone
        self._quota_reset_date = None

    async def run_due_tasks(self, now: datetime) -> None:
        if now.tzinfo is None or now.utcoffset() is None:
            raise ValueError("Scheduler time must be timezone-aware")
        local_now = now.astimezone(self.timezone)
        today = local_now.date()
        if self._quota_reset_date != today:
            self.quota_manager.reset_daily_quotas()
            self._quota_reset_date = today

        today_string = today.isoformat()
        due_tasks = [
            task
            for task in self.tasks
            if task.schedule_time <= local_now.timetz().replace(tzinfo=None)
            and task.last_run_date != today_string
        ]
        await asyncio.gather(
            *(self.executor.execute_task(task, local_now) for task in due_tasks)
        )

    async def start(self, check_interval_seconds: int) -> None:
        if check_interval_seconds <= 0:
            raise ValueError("Check interval must be positive")
        while True:
            await self.run_due_tasks(datetime.now(self.timezone))
            await asyncio.sleep(check_interval_seconds)
