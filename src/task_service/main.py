"""Application entry point and default service wiring."""

import argparse
import asyncio
from datetime import datetime, time
from typing import List, Tuple

from .actions import ActionRegistry, BackupAction, DeleteAction, SyncAction
from .config import (
    CHECK_INTERVAL_SECONDS,
    LOCAL_TZ,
    TASK_TIMEOUT_SECONDS,
    setup_logging,
)
from .executor import TaskExecutor
from .models import Task, User
from .quota import UserQuotaManager
from .scheduler import DailyTaskScheduler


def build_default_service() -> Tuple[DailyTaskScheduler, UserQuotaManager, List[Task]]:
    quota_manager = UserQuotaManager()
    quota_manager.register_user(User(user_id="aaa", username="aaa", max_daily_quota=3))
    quota_manager.register_user(User(user_id="bbb", username="bbb", max_daily_quota=5))

    action_registry = ActionRegistry()
    action_registry.register("sync", SyncAction())
    action_registry.register("backup", BackupAction())
    action_registry.register("delete", DeleteAction())

    tasks = [
        Task("aaa", "sync", "sync", time(12, 0), {"target": "/data/x"}),
        Task("bbb", "backup", "backup", time(12, 0), {"target": "/srv/y"}),
        Task("aaa", "delete", "delete", time(12, 0), {"target": "/tmp/z"}),
    ]
    executor = TaskExecutor(quota_manager, action_registry, TASK_TIMEOUT_SECONDS)
    scheduler = DailyTaskScheduler(tasks, executor, quota_manager, LOCAL_TZ)
    return scheduler, quota_manager, tasks


async def _run_simulation() -> None:
    scheduler, quota_manager, tasks = build_default_service()
    simulated_time = datetime.now(LOCAL_TZ).replace(
        hour=12, minute=0, second=0, microsecond=0
    )
    await scheduler.run_due_tasks(simulated_time)

    print("Simulation summary ({})".format(simulated_time.isoformat()))
    for task in tasks:
        print("{}: {}".format(task.name, task.status.value))
    for user_id in ("aaa", "bbb"):
        user = quota_manager.get_user(user_id)
        if user is not None:
            print(
                "User {} quota: {}/{}".format(
                    user.username, user.used_quota_today, user.max_daily_quota
                )
            )


async def _run_scheduler() -> None:
    scheduler, _, _ = build_default_service()
    await scheduler.start(CHECK_INTERVAL_SECONDS)


def main() -> None:
    parser = argparse.ArgumentParser(description="Daily task execution service")
    parser.add_argument(
        "--simulate",
        action="store_true",
        help="execute tasks once at 12:00 in the configured timezone",
    )
    args = parser.parse_args()
    setup_logging()
    asyncio.run(_run_simulation() if args.simulate else _run_scheduler())


if __name__ == "__main__":
    main()
