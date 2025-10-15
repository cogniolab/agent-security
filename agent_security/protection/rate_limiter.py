"""
Cost-Aware Rate Limiter

Tracks and limits spending across multiple time windows
"""

from datetime import datetime, timedelta
from typing import Optional, Dict
from collections import deque


class CostAwareRateLimiter:
    """
    Rate limiter based on cost (USD) rather than request count

    Tracks spending across multiple time windows:
    - Per minute
    - Per hour
    - Per day
    """

    def __init__(
        self,
        per_minute: Optional[float] = None,
        per_hour: Optional[float] = None,
        per_day: Optional[float] = None
    ):
        """
        Initialize rate limiter

        Args:
            per_minute: Max cost per minute (USD)
            per_hour: Max cost per hour (USD)
            per_day: Max cost per day (USD)
        """
        self.limits = {
            "per_minute": per_minute,
            "per_hour": per_hour,
            "per_day": per_day
        }

        # Track requests with timestamps
        self.requests: deque = deque()

    def allow_request(self, cost: float) -> bool:
        """
        Check if request is allowed under rate limits

        Args:
            cost: Estimated cost of request (USD)

        Returns:
            True if allowed, False if rate limit exceeded
        """
        now = datetime.utcnow()

        # Clean old requests
        self._clean_old_requests(now)

        # Check limits
        if self.limits["per_minute"]:
            recent_cost = self._get_cost_since(now - timedelta(minutes=1))
            if recent_cost + cost > self.limits["per_minute"]:
                return False

        if self.limits["per_hour"]:
            recent_cost = self._get_cost_since(now - timedelta(hours=1))
            if recent_cost + cost > self.limits["per_hour"]:
                return False

        if self.limits["per_day"]:
            recent_cost = self._get_cost_since(now - timedelta(days=1))
            if recent_cost + cost > self.limits["per_day"]:
                return False

        # Record request
        self.requests.append({
            "timestamp": now,
            "cost": cost
        })

        return True

    def get_current_spend(self) -> float:
        """Get current spending in the hour"""
        now = datetime.utcnow()
        return self._get_cost_since(now - timedelta(hours=1))

    def _get_cost_since(self, since: datetime) -> float:
        """Calculate total cost since given time"""
        return sum(
            req["cost"]
            for req in self.requests
            if req["timestamp"] >= since
        )

    def _clean_old_requests(self, now: datetime):
        """Remove requests older than 1 day"""
        cutoff = now - timedelta(days=1)
        while self.requests and self.requests[0]["timestamp"] < cutoff:
            self.requests.popleft()
