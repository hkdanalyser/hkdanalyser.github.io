#!/usr/bin/env python3
"""Print balance, non-flat market positions, and resting orders for one Kalshi account."""

from __future__ import annotations

import sys
from pathlib import Path

# Allow running as `python scripts/status.py` from repo root
_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from kalshi_python_sync.exceptions import ApiException

from kalshi_bot.client import make_client


def cents_to_usd(cents: int) -> str:
    return f"${cents / 100:.2f}"


def main() -> None:
    try:
        client = make_client()
    except (RuntimeError, FileNotFoundError) as e:
        print(e, file=sys.stderr)
        print(
            "Copy env.example to .env, set KALSHI_API_KEY_ID and "
            "KALSHI_PRIVATE_KEY_PATH (and KALSHI_API_HOST for demo).",
            file=sys.stderr,
        )
        sys.exit(1)

    try:
        bal = client.get_balance()
    except ApiException as e:
        print(f"API error: {e}", file=sys.stderr)
        sys.exit(1)

    print("Balance")
    print(f"  available:    {cents_to_usd(bal.balance)}")
    print(f"  portfolio:    {cents_to_usd(bal.portfolio_value)}")

    pos = client.get_positions(count_filter="position")
    nonzero = [p for p in pos.market_positions if p.position != 0]
    print("\nMarket positions (non-zero contract count)")
    if not nonzero:
        print("  (none)")
    else:
        for p in nonzero:
            print(
                f"  {p.ticker}: position={p.position} "
                f"exposure={cents_to_usd(p.market_exposure)} "
                f"realized_pnl={cents_to_usd(p.realized_pnl)}"
            )

    orders = client.get_orders(status="resting", limit=50)
    print("\nResting orders (up to 50)")
    if not orders.orders:
        print("  (none)")
    else:
        for o in orders.orders:
            st = o.status.value if hasattr(o.status, "value") else o.status
            print(
                f"  {o.order_id[:8]}… {o.ticker} {o.side} {o.action} "
                f"{st} yes@{o.yes_price}c rem={o.remaining_count}/{o.initial_count}"
            )


if __name__ == "__main__":
    main()
