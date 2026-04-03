"""Build one authenticated KalshiClient for your account (demo or production)."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from kalshi_python_sync import Configuration, KalshiClient

load_dotenv()


def _require_env(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"Missing environment variable: {name}")
    return value


def make_client() -> KalshiClient:
    """Create a KalshiClient from environment variables.

    Required:
      KALSHI_API_KEY_ID
      KALSHI_PRIVATE_KEY_PATH — path to PEM or .key file from Kalshi

    Optional:
      KALSHI_API_HOST — defaults to production Trade API v2 base URL
    """
    host = os.environ.get(
        "KALSHI_API_HOST",
        "https://api.elections.kalshi.com/trade-api/v2",
    ).strip()
    key_id = _require_env("KALSHI_API_KEY_ID")
    key_path = Path(_require_env("KALSHI_PRIVATE_KEY_PATH")).expanduser()
    if not key_path.is_file():
        raise FileNotFoundError(f"KALSHI_PRIVATE_KEY_PATH not found: {key_path}")

    private_key_pem = key_path.read_text(encoding="utf-8")

    config = Configuration(host=host)
    config.api_key_id = key_id
    config.private_key_pem = private_key_pem

    return KalshiClient(config)
