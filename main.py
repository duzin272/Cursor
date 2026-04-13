"""Entrypoint for the risk management platform API server."""

from __future__ import annotations

import argparse

from risk_platform import create_server


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run risk management platform API")
    parser.add_argument("--host", default="0.0.0.0", help="Bind host")
    parser.add_argument("--port", type=int, default=8080, help="Bind port")
    parser.add_argument(
        "--db-path",
        default="risk_platform.db",
        help="Path to sqlite database file",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    server = create_server(args.host, args.port, args.db_path)
    print(f"Risk management platform API listening on http://{args.host}:{args.port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
