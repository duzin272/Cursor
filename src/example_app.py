"""Example entry point for calling an external API.

Environment variables:
    API_BASE_URL: Required. Example: https://api.example.com
    API_KEY: Optional Bearer token.
    API_RESOURCE_PATH: Optional resource path. Defaults to /status.
"""

from __future__ import annotations

import json
import os
import sys

from api_client import ApiClient, ApiError


def main() -> int:
    base_url = os.getenv("API_BASE_URL")
    if not base_url:
        print("API_BASE_URL environment variable is required.", file=sys.stderr)
        return 2

    resource_path = os.getenv("API_RESOURCE_PATH", "/status")
    client = ApiClient(base_url=base_url, api_key=os.getenv("API_KEY"))

    try:
        response = client.get(resource_path)
    except ApiError as exc:
        print(f"API call failed: {exc}", file=sys.stderr)
        if exc.body:
            print(exc.body, file=sys.stderr)
        return 1

    print(json.dumps(response.data, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
