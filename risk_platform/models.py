"""Domain models for the risk management platform."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone


VALID_STATUSES = {"open", "monitoring", "mitigated", "closed"}


def utc_now_iso() -> str:
    """Return an ISO-8601 UTC timestamp."""
    return datetime.now(timezone.utc).isoformat()


def calculate_risk_level(score: int) -> str:
    """Map a risk score to a level."""
    if score <= 5:
        return "low"
    if score <= 10:
        return "medium"
    if score <= 15:
        return "high"
    return "critical"


@dataclass
class Risk:
    """Represents a risk in the platform."""

    id: str
    title: str
    description: str
    category: str
    owner: str
    probability: int
    impact: int
    status: str = "open"
    tags: list[str] = field(default_factory=list)
    mitigation_plan: str = ""
    due_date: str | None = None
    created_at: str = field(default_factory=utc_now_iso)
    updated_at: str = field(default_factory=utc_now_iso)

    @property
    def score(self) -> int:
        return self.probability * self.impact

    @property
    def level(self) -> str:
        return calculate_risk_level(self.score)

    def validate(self) -> None:
        if not self.title.strip():
            raise ValueError("title is required")
        if not self.description.strip():
            raise ValueError("description is required")
        if not self.category.strip():
            raise ValueError("category is required")
        if not self.owner.strip():
            raise ValueError("owner is required")
        if self.status not in VALID_STATUSES:
            raise ValueError(f"status must be one of {sorted(VALID_STATUSES)}")
        if not isinstance(self.probability, int) or not 1 <= self.probability <= 5:
            raise ValueError("probability must be an integer between 1 and 5")
        if not isinstance(self.impact, int) or not 1 <= self.impact <= 5:
            raise ValueError("impact must be an integer between 1 and 5")
        if not isinstance(self.tags, list):
            raise ValueError("tags must be a list of strings")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "category": self.category,
            "owner": self.owner,
            "probability": self.probability,
            "impact": self.impact,
            "score": self.score,
            "level": self.level,
            "status": self.status,
            "tags": self.tags,
            "mitigation_plan": self.mitigation_plan,
            "due_date": self.due_date,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
