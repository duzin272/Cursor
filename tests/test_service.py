from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from risk_platform.repository import RiskRepository
from risk_platform.service import NotFoundError, RiskService, ValidationError


class RiskServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        db_path = Path(self.tempdir.name) / "test.db"
        self.service = RiskService(RiskRepository(str(db_path)))

    def tearDown(self) -> None:
        self.tempdir.cleanup()

    def test_create_and_get_risk(self) -> None:
        created = self.service.create_risk(
            {
                "title": "Cloud region outage",
                "description": "Single-region dependency for core API",
                "category": "infrastructure",
                "owner": "platform-team",
                "probability": 3,
                "impact": 5,
                "tags": ["cloud", "availability"],
            }
        )

        fetched = self.service.get_risk(created["id"])
        self.assertEqual(fetched["title"], "Cloud region outage")
        self.assertEqual(fetched["score"], 15)
        self.assertEqual(fetched["level"], "high")

    def test_create_risk_validation_error(self) -> None:
        with self.assertRaises(ValidationError):
            self.service.create_risk(
                {
                    "title": "Invalid probability",
                    "description": "Probability is out of valid range",
                    "category": "operations",
                    "owner": "ops",
                    "probability": 10,
                    "impact": 4,
                }
            )

    def test_update_risk_status(self) -> None:
        created = self.service.create_risk(
            {
                "title": "Vendor lock-in",
                "description": "Dependence on one provider",
                "category": "strategic",
                "owner": "cto",
                "probability": 2,
                "impact": 4,
            }
        )
        updated = self.service.update_risk(
            created["id"],
            {
                "status": "monitoring",
                "mitigation_plan": "Adopt multi-cloud abstraction for critical services.",
            },
        )
        self.assertEqual(updated["status"], "monitoring")
        self.assertIn("multi-cloud", updated["mitigation_plan"])

    def test_dashboard_summary(self) -> None:
        self.service.create_risk(
            {
                "title": "Data breach",
                "description": "Sensitive data exposure",
                "category": "security",
                "owner": "security-team",
                "probability": 4,
                "impact": 5,
            }
        )
        self.service.create_risk(
            {
                "title": "Budget overrun",
                "description": "Program spend likely to exceed target",
                "category": "financial",
                "owner": "finance",
                "probability": 2,
                "impact": 3,
                "status": "monitoring",
            }
        )
        dashboard = self.service.dashboard()
        self.assertEqual(dashboard["total_risks"], 2)
        self.assertEqual(dashboard["by_level"]["critical"], 1)
        self.assertEqual(dashboard["by_status"]["monitoring"], 1)
        self.assertGreaterEqual(len(dashboard["highest_priority"]), 1)

    def test_delete_missing_risk(self) -> None:
        with self.assertRaises(NotFoundError):
            self.service.delete_risk("missing")


if __name__ == "__main__":
    unittest.main()
