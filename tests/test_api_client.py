from __future__ import annotations

import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

from src.api_client import ApiClient, ApiError


class TestApiHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    requests: list[dict[str, Any]] = []

    def do_GET(self) -> None:
        self._record_request()

        if self.path.startswith("/error"):
            self._send_json({"message": "not found"}, status=404)
            return

        self._send_json(
            {
                "method": "GET",
                "path": self.path,
                "authorization": self.headers.get("Authorization"),
            }
        )

    def do_POST(self) -> None:
        recorded_request = self._record_request()
        self._send_json(
            {
                "method": "POST",
                "path": self.path,
                "body": json.loads(recorded_request["body"]),
                "content_type": self.headers.get("Content-Type"),
            },
            status=201,
        )

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _record_request(self) -> dict[str, Any]:
        content_length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(content_length).decode("utf-8") if content_length else ""
        recorded_request = {
            "method": self.command,
            "path": self.path,
            "headers": dict(self.headers.items()),
            "body": body,
        }
        self.requests.append(recorded_request)
        return recorded_request

    def _send_json(self, payload: dict[str, Any], *, status: int = 200) -> None:
        encoded_payload = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(encoded_payload)))
        self.end_headers()
        self.wfile.write(encoded_payload)


class ApiClientTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        TestApiHandler.requests = []
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), TestApiHandler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def setUp(self) -> None:
        TestApiHandler.requests = []

    def test_get_sends_query_params_and_bearer_token(self) -> None:
        client = ApiClient(self.base_url, api_key="test-token")

        response = client.get("/items", params={"page": 1, "tag": ["api", "python"]})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["method"], "GET")
        self.assertEqual(response.data["authorization"], "Bearer test-token")
        self.assertIn("/items?", response.data["path"])
        self.assertIn("page=1", response.data["path"])
        self.assertIn("tag=api", response.data["path"])
        self.assertIn("tag=python", response.data["path"])

    def test_post_sends_json_body(self) -> None:
        client = ApiClient(self.base_url)

        response = client.post("/items", json_body={"name": "sample"})

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["body"], {"name": "sample"})
        self.assertEqual(response.data["content_type"], "application/json")

    def test_http_error_raises_api_error_with_status_and_body(self) -> None:
        client = ApiClient(self.base_url)

        with self.assertRaises(ApiError) as raised:
            client.get("/error")

        self.assertEqual(raised.exception.status_code, 404)
        self.assertEqual(raised.exception.body, '{"message": "not found"}')


if __name__ == "__main__":
    unittest.main()
