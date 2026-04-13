"""HTTP API for the risk management platform."""

from __future__ import annotations

import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from .repository import RiskRepository
from .service import NotFoundError, RiskService, ValidationError


class RiskRequestHandler(BaseHTTPRequestHandler):
    """Request handler exposing risk platform endpoints."""

    service: RiskService

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path
        if path == "/health":
            self._send_json(HTTPStatus.OK, {"status": "ok"})
            return

        if path == "/risks":
            query = parse_qs(parsed.query)
            filters = {
                "status": query.get("status", [None])[0],
                "category": query.get("category", [None])[0],
                "owner": query.get("owner", [None])[0],
                "search": query.get("search", [None])[0],
            }
            records = self.service.list_risks(filters)
            self._send_json(HTTPStatus.OK, {"items": records, "count": len(records)})
            return

        if path.startswith("/risks/"):
            risk_id = path.split("/", maxsplit=2)[2]
            try:
                record = self.service.get_risk(risk_id)
            except NotFoundError as error:
                self._send_json(HTTPStatus.NOT_FOUND, {"error": str(error)})
                return
            self._send_json(HTTPStatus.OK, record)
            return

        if path == "/dashboard":
            self._send_json(HTTPStatus.OK, self.service.dashboard())
            return

        self._send_json(HTTPStatus.NOT_FOUND, {"error": "route not found"})

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/risks":
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "route not found"})
            return
        try:
            payload = self._read_json()
            created = self.service.create_risk(payload)
        except ValidationError as error:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
            return
        except json.JSONDecodeError:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "invalid JSON body"})
            return
        self._send_json(HTTPStatus.CREATED, created)

    def do_PUT(self) -> None:  # noqa: N802
        if not self.path.startswith("/risks/"):
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "route not found"})
            return
        risk_id = self.path.split("/", maxsplit=2)[2]
        try:
            payload = self._read_json()
            updated = self.service.update_risk(risk_id, payload)
        except ValidationError as error:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
            return
        except NotFoundError as error:
            self._send_json(HTTPStatus.NOT_FOUND, {"error": str(error)})
            return
        except json.JSONDecodeError:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "invalid JSON body"})
            return
        self._send_json(HTTPStatus.OK, updated)

    def do_DELETE(self) -> None:  # noqa: N802
        if not self.path.startswith("/risks/"):
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "route not found"})
            return
        risk_id = self.path.split("/", maxsplit=2)[2]
        try:
            self.service.delete_risk(risk_id)
        except NotFoundError as error:
            self._send_json(HTTPStatus.NOT_FOUND, {"error": str(error)})
            return
        self._send_json(HTTPStatus.NO_CONTENT, {})

    def log_message(self, format: str, *args) -> None:  # noqa: A003
        """Mute default request logging for cleaner CLI output."""
        return

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length else b"{}"
        return json.loads(raw.decode("utf-8"))

    def _send_json(self, status: HTTPStatus, payload: dict) -> None:
        encoded = json.dumps(payload).encode("utf-8")
        self.send_response(status.value)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(encoded)


def create_server(host: str, port: int, database_path: str) -> ThreadingHTTPServer:
    """Configure and return the platform HTTP server."""
    repository = RiskRepository(database_path)
    RiskRequestHandler.service = RiskService(repository)
    return ThreadingHTTPServer((host, port), RiskRequestHandler)
