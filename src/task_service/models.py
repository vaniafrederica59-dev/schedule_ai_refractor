"""Core domain models for users and scheduled tasks."""

from dataclasses import dataclass, field
from datetime import time
from enum import Enum
from typing import Any, Dict, Optional
from uuid import uuid4


class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED_QUOTA = "skipped_quota"


@dataclass
class User:
    user_id: str
    username: str
    max_daily_quota: int
    used_quota_today: int = 0

    def has_quota(self, cost: int = 1) -> bool:
        return cost >= 0 and self.used_quota_today + cost <= self.max_daily_quota

    def consume_quota(self, cost: int = 1) -> bool:
        if cost < 0:
            raise ValueError("Quota cost cannot be negative")
        if not self.has_quota(cost):
            return False
        self.used_quota_today += cost
        return True

    def refund_quota(self, cost: int = 1) -> None:
        if cost < 0:
            raise ValueError("Quota cost cannot be negative")
        self.used_quota_today = max(0, self.used_quota_today - cost)

    def reset_quota(self) -> None:
        self.used_quota_today = 0


@dataclass
class Task:
    user_id: str
    name: str
    action_type: str
    schedule_time: time
    params: Dict[str, Any]
    quota_cost: int = 1
    task_id: str = field(default_factory=lambda: uuid4().hex[:8])
    status: TaskStatus = TaskStatus.PENDING
    last_run_date: Optional[str] = None
