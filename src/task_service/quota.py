"""Per-user daily quota management."""

from typing import Dict, Optional

from .models import User


class UserQuotaManager:
    def __init__(self) -> None:
        self._users: Dict[str, User] = {}

    def register_user(self, user: User) -> None:
        if user.user_id in self._users:
            raise ValueError("User already registered: {}".format(user.user_id))
        self._users[user.user_id] = user

    def get_user(self, user_id: str) -> Optional[User]:
        return self._users.get(user_id)

    def try_consume_quota(self, user_id: str, cost: int = 1) -> bool:
        if cost < 0:
            raise ValueError("Quota cost cannot be negative")
        user = self.get_user(user_id)
        return user.consume_quota(cost) if user is not None else False

    def refund_quota(self, user_id: str, cost: int = 1) -> None:
        if cost < 0:
            raise ValueError("Quota cost cannot be negative")
        user = self.get_user(user_id)
        if user is not None:
            user.refund_quota(cost)

    def reset_daily_quotas(self) -> None:
        for user in self._users.values():
            user.reset_quota()
