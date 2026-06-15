"""Small REST API client built on the Python standard library."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Mapping
from urllib import error, parse, request


JsonObject = dict[str, Any] | list[Any]


class ApiError(RuntimeError):
    """Raised when the remote API returns an error or invalid JSON."""

    def __init__(self, message: str, *, status_code: int | None = None, body: str | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.body = body


@dataclass(frozen=True)
class ApiResponse:
    """Normalized API response."""

    status_code: int
    headers: Mapping[str, str]
    data: JsonObject | str | None


class ApiClient:
    """Reusable JSON REST API client.

    The client keeps auth/header behavior in one place so application code can
    focus on the resource path and payload for each call.
    """

    def __init__(
        self,
        base_url: str,
        *,
        api_key: str | None = None,
        timeout: float = 10.0,
        default_headers: Mapping[str, str] | None = None,
    ) -> None:
        normalized_base_url = base_url.rstrip("/")
        if not normalized_base_url:
            raise ValueError("base_url must not be empty")

        self.base_url = normalized_base_url
        self.api_key = api_key
        self.timeout = timeout
        self.default_headers = dict(default_headers or {})

    def get(
        self,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> ApiResponse:
        return self.request("GET", path, params=params, headers=headers)

    def post(
        self,
        path: str,
        *,
        json_body: Any | None = None,
        params: Mapping[str, Any] | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> ApiResponse:
        return self.request("POST", path, json_body=json_body, params=params, headers=headers)

    def put(
        self,
        path: str,
        *,
        json_body: Any | None = None,
        params: Mapping[str, Any] | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> ApiResponse:
        return self.request("PUT", path, json_body=json_body, params=params, headers=headers)

    def patch(
        self,
        path: str,
        *,
        json_body: Any | None = None,
        params: Mapping[str, Any] | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> ApiResponse:
        return self.request("PATCH", path, json_body=json_body, params=params, headers=headers)

    def delete(
        self,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> ApiResponse:
        return self.request("DELETE", path, params=params, headers=headers)

    def request(
        self,
        method: str,
        path: str,
        *,
        json_body: Any | None = None,
        params: Mapping[str, Any] | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> ApiResponse:
        url = self._build_url(path, params=params)
        request_headers = self._build_headers(headers)
        body = None

        if json_body is not None:
            body = json.dumps(json_body).encode("utf-8")
            request_headers["Content-Type"] = "application/json"

        api_request = request.Request(url, data=body, headers=request_headers, method=method.upper())

        try:
            with request.urlopen(api_request, timeout=self.timeout) as response:
                response_body = response.read().decode("utf-8")
                return ApiResponse(
                    status_code=response.status,
                    headers=dict(response.headers.items()),
                    data=self._parse_response(response_body, response.headers.get("Content-Type")),
                )
        except error.HTTPError as exc:
            response_body = exc.read().decode("utf-8")
            raise ApiError(
                f"API request failed with status {exc.code}",
                status_code=exc.code,
                body=response_body,
            ) from exc
        except error.URLError as exc:
            raise ApiError(f"API request failed: {exc.reason}") from exc

    def _build_url(self, path: str, *, params: Mapping[str, Any] | None = None) -> str:
        cleaned_path = path.lstrip("/")
        url = f"{self.base_url}/{cleaned_path}" if cleaned_path else self.base_url

        if params:
            query_string = parse.urlencode(params, doseq=True)
            separator = "&" if parse.urlparse(url).query else "?"
            url = f"{url}{separator}{query_string}"

        return url

    def _build_headers(self, headers: Mapping[str, str] | None = None) -> dict[str, str]:
        request_headers = {
            "Accept": "application/json",
            **self.default_headers,
        }

        if self.api_key:
            request_headers["Authorization"] = f"Bearer {self.api_key}"

        if headers:
            request_headers.update(headers)

        return request_headers

    @staticmethod
    def _parse_response(response_body: str, content_type: str | None) -> JsonObject | str | None:
        if not response_body:
            return None

        if content_type and "application/json" not in content_type.lower():
            return response_body

        try:
            return json.loads(response_body)
        except json.JSONDecodeError as exc:
            raise ApiError("API returned invalid JSON", body=response_body) from exc
