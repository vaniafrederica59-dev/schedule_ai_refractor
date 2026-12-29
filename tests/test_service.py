import asyncio
from datetime import datetime, time
from zoneinfo import ZoneInfo

from src.task_service.actions import ActionRegistry, BaseAction
from src.task_service.executor import TaskExecutor
from src.task_service.models import Task, TaskStatus, User
from src.task_service.quota import UserQuotaManager
from src.task_service.scheduler import DailyTaskScheduler


class FailingAction(BaseAction):
    async def execute(self, params):
        raise RuntimeError("action failed")


class NoopAction(BaseAction):
    async def execute(self, params):
        return None


def test_failed_task_refunds_quota():
    quota_manager = UserQuotaManager()
    quota_manager.register_user(User("user", "user", max_daily_quota=2))
    action_registry = ActionRegistry()
    action_registry.register("fail", FailingAction())
    task = Task("user", "failure", "fail", time(12), {}, quota_cost=2)
    executor = TaskExecutor(quota_manager, action_registry, timeout_seconds=1)

    asyncio.run(executor.execute_task(task, datetime(2026, 1, 1, 12)))

    assert task.status is TaskStatus.FAILED
    assert quota_manager.get_user("user").used_quota_today == 0


def test_scheduler_runs_due_task_once_per_local_day():
    quota_manager = UserQuotaManager()
    quota_manager.register_user(User("user", "user", max_daily_quota=2))
    action_registry = ActionRegistry()
    action_registry.register("ok", NoopAction())
    task = Task("user", "scheduled", "ok", time(12), {})
    executor = TaskExecutor(quota_manager, action_registry, timeout_seconds=1)
    scheduler = DailyTaskScheduler(
        [task], executor, quota_manager, ZoneInfo("Asia/Jakarta")
    )

    async def run():
        await scheduler.run_due_tasks(datetime(2026, 1, 1, 12, tzinfo=ZoneInfo("Asia/Jakarta")))
        first_run_date = task.last_run_date
        await scheduler.run_due_tasks(datetime(2026, 1, 1, 13, tzinfo=ZoneInfo("Asia/Jakarta")))
        return first_run_date, quota_manager.get_user("user").used_quota_today

    first_run_date, used_quota = asyncio.run(run())

    assert first_run_date == "2026-01-01"
    assert task.status is TaskStatus.COMPLETED
    assert used_quota == 1
