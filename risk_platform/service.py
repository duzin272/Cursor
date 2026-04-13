"""Business logic for the risk management platform."""

from __future__ import annotations

from dataclasses import replace
from uuid import uuid4

from .models import Risk, VALID_STATUSES, calculate_risk_level, utc_now_iso
from .repository import RiskRepository


class ValidationError(Exception):
    """Raised when payload validation fails."""


class NotFoundError(Exception):
    """Raised when a requested risk cannot be found."""


class RiskService:
    """Coordinates risk CRUD and analytics operations."""

    def __init__(self, repository: RiskRepository) -> None:
        self.repository = repository

    def create_risk(self, payload: dict) -> dict:
        risk = Risk(
            id=str(uuid4()),
            title=str(payload.get("title", "")).strip(),
            description=str(payload.get("description", "")).strip(),
            category=str(payload.get("category", "")).strip(),
            owner=str(payload.get("owner", "")).strip(),
            probability=self._coerce_int(payload.get("probability"), "probability"),
            impact=self._coerce_int(payload.get("impact"), "impact"),
            status=str(payload.get("status", "open")).strip() or "open",
            tags=self._coerce_tags(payload.get("tags", [])),
            mitigation_plan=str(payload.get("mitigation_plan", "")).strip(),
            due_date=payload.get("due_date"),
        )
        self._validate_risk(risk)
        return self.repository.add(risk).to_dict()

    def list_risks(self, filters: dict) -> list[dict]:
        records = self.repository.list(
            status=filters.get("status"),
            category=filters.get("category"),
            owner=filters.get("owner"),
            search=filters.get("search"),
        )
        return [item.to_dict() for item in records]

    def get_risk(self, risk_id: str) -> dict:
        risk = self.repository.get(risk_id)
        if risk is None:
            raise NotFoundError(f"risk '{risk_id}' not found")
        return risk.to_dict()

    def update_risk(self, risk_id: str, payload: dict) -> dict:
        risk = self.repository.get(risk_id)
        if risk is None:
            raise NotFoundError(f"risk '{risk_id}' not found")

        updates: dict = {}
        updatable_fields = {
            "title",
            "description",
            "category",
            "owner",
            "probability",
            "impact",
            "status",
            "tags",
            "mitigation_plan",
            "due_date",
        }
        for field in updatable_fields:
            if field not in payload:
                continue
            value = payload[field]
            if field in {"title", "description", "category", "owner", "mitigation_plan"}:
                updates[field] = str(value).strip()
            elif field in {"probability", "impact"}:
                updates[field] = self._coerce_int(value, field)
            elif field == "status":
                updates[field] = str(value).strip()
            elif field == "tags":
                updates[field] = self._coerce_tags(value)
            elif field == "due_date":
                updates[field] = value

        updated = replace(risk, **updates, updated_at=utc_now_iso())
        self._validate_risk(updated)
        self.repository.update(updated)
        return updated.to_dict()

    def delete_risk(self, risk_id: str) -> None:
        if not self.repository.delete(risk_id):
            raise NotFoundError(f"risk '{risk_id}' not found")

    def dashboard(self) -> dict:
        risks = self.repository.list()
        by_status = {status: 0 for status in sorted(VALID_STATUSES)}
        by_level = {"low": 0, "medium": 0, "high": 0, "critical": 0}
        highest_risks: list[dict] = []
        total_score = 0

        for risk in risks:
            by_status[risk.status] += 1
            level = calculate_risk_level(risk.score)
            by_level[level] += 1
            total_score += risk.score

        highest_risks = sorted(
            (risk.to_dict() for risk in risks if risk.level in {"high", "critical"}),
            key=lambda item: item["score"],
            reverse=True,
        )[:5]

        average_score = round(total_score / len(risks), 2) if risks else 0
        return {
            "total_risks": len(risks),
            "average_score": average_score,
            "by_status": by_status,
            "by_level": by_level,
            "highest_priority": highest_risks,
        }

    @staticmethod
    def _coerce_int(value: object, field: str) -> int:
        try:
            return int(value)
        except (TypeError, ValueError) as error:
            raise ValidationError(f"{field} must be an integer") from error

    @staticmethod
    def _coerce_tags(value: object) -> list[str]:
        if value is None:
            return []
        if not isinstance(value, list):
            raise ValidationError("tags must be a list")
        return [str(tag) for tag in value]

    @staticmethod
    def _validate_risk(risk: Risk) -> None:
        try:
            risk.validate()
        except ValueError as error:
            raise ValidationError(str(error)) from error
