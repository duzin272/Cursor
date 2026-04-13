from __future__ import annotations

import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib import request

from risk_platform.api import create_server


class RiskApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        db_path = str(Path(self.tempdir.name) / "api.db")
        self.server = create_server("127.0.0.1", 0, db_path)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.tempdir.cleanup()

    def test_health_endpoint(self) -> None:
        with request.urlopen(f"http://127.0.0.1:{self.port}/health", timeout=2) as response:
            payload = json.loads(response.read())
        self.assertEqual(payload["status"], "ok")

    def test_create_and_list_risk(self) -> None:
        body = json.dumps(
            {
                "title": "Regulatory change",
                "description": "Policy changes can affect operations",
                "category": "compliance",
                "owner": "legal",
                "probability": 3,
                "impact": 4,
            }
        ).encode("utf-8")
        req = request.Request(
            f"http://127.0.0.1:{self.port}/risks",
            data=body,
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        with request.urlopen(req, timeout=2) as response:
            created = json.loads(response.read())

        with request.urlopen(f"http://127.0.0.1:{self.port}/risks", timeout=2) as response:
            listing = json.loads(response.read())

        self.assertEqual(listing["count"], 1)
        self.assertEqual(listing["items"][0]["id"], created["id"])


if __name__ == "__main__":
    unittest.main()
