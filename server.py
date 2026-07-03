"""
Minimal read-only MCP server for Polymarket market data.

Wraps Polymarket's *public* Gamma API (market/event metadata) and CLOB API
(price history) — both are unauthenticated for reads, so this server needs
no API key, wallet, or private key of any kind. It only exposes read tools;
there is no order-placement capability here.
"""
from datetime import datetime, timezone

import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("polymarket-data")

GAMMA = "https://gamma-api.polymarket.com"
CLOB = "https://clob.polymarket.com"


@mcp.tool()
def list_markets(
    limit: int = 10,
    offset: int = 0,
    order: str = "volume",
    ascending: bool = False,
    active: bool = True,
    closed: bool = False,
) -> str:
    """List Polymarket prediction markets, sorted by volume by default.

    order: field to sort by, e.g. "volume", "liquidity", "startDate".
    """
    params = {
        "limit": limit,
        "offset": offset,
        "order": order,
        "ascending": str(ascending).lower(),
        "active": str(active).lower(),
        "closed": str(closed).lower(),
    }
    r = httpx.get(f"{GAMMA}/markets", params=params, timeout=30)
    r.raise_for_status()
    markets = r.json()
    if not markets:
        return "No markets found."
    lines = []
    for m in markets:
        lines.append(
            f"{m.get('slug')} | {m.get('question')} | "
            f"outcomes={m.get('outcomes')} prices={m.get('outcomePrices')} | "
            f"volume=${m.get('volumeNum', 0):,.0f} | liquidity=${m.get('liquidityNum', 0):,.0f} | "
            f"ends={m.get('endDateIso')}"
        )
    return "\n".join(lines)


@mcp.tool()
def get_market(slug_or_id: str) -> str:
    """Get full details for one Polymarket market by its slug or numeric id."""
    r = httpx.get(f"{GAMMA}/markets", params={"slug": slug_or_id}, timeout=30)
    r.raise_for_status()
    data = r.json()
    if not data:
        r2 = httpx.get(f"{GAMMA}/markets/{slug_or_id}", timeout=30)
        if r2.status_code == 200:
            data = [r2.json()]
    if not data:
        return f"No market found for '{slug_or_id}'"
    m = data[0]
    return (
        f"Question: {m.get('question')}\n"
        f"Slug: {m.get('slug')}\n"
        f"Status: {'closed' if m.get('closed') else 'open'}\n"
        f"Outcomes: {m.get('outcomes')}\n"
        f"Outcome prices: {m.get('outcomePrices')}\n"
        f"Volume: ${m.get('volumeNum', 0):,.2f}\n"
        f"24h volume: ${m.get('volume24hr', 0):,.2f}\n"
        f"Liquidity: ${m.get('liquidityNum', 0):,.2f}\n"
        f"End date: {m.get('endDateIso')}\n"
        f"Description: {(m.get('description') or '')[:600]}\n"
        f"CLOB token IDs (use with get_price_history): {m.get('clobTokenIds')}"
    )


@mcp.tool()
def get_price_history(clob_token_id: str, interval: str = "1d", fidelity: int = 60) -> str:
    """Get historical price series for one outcome token.

    Get clob_token_id from get_market's "CLOB token IDs" field (one id per outcome).
    interval: one of 1m, 1w, 1d, 6h, 1h, max. fidelity: resolution in minutes.
    """
    r = httpx.get(
        f"{CLOB}/prices-history",
        params={"market": clob_token_id, "interval": interval, "fidelity": fidelity},
        timeout=30,
    )
    r.raise_for_status()
    hist = r.json().get("history", [])
    if not hist:
        return "No price history found."
    lines = [f"{len(hist)} price points over interval={interval}:"]
    step = max(1, len(hist) // 40)
    for pt in hist[::step]:
        ts = datetime.fromtimestamp(pt["t"], tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        lines.append(f"{ts}: ${pt['p']:.4f}")
    return "\n".join(lines)


@mcp.tool()
def list_events(limit: int = 10, offset: int = 0, order: str = "volume", ascending: bool = False) -> str:
    """List Polymarket events (a themed group of related markets), sorted by volume by default."""
    params = {"limit": limit, "offset": offset, "order": order, "ascending": str(ascending).lower()}
    r = httpx.get(f"{GAMMA}/events", params=params, timeout=30)
    r.raise_for_status()
    events = r.json()
    if not events:
        return "No events found."
    lines = []
    for e in events:
        lines.append(
            f"{e.get('slug')} | {e.get('title')} | "
            f"markets={len(e.get('markets', []))} | volume=${e.get('volume', 0):,.0f}"
        )
    return "\n".join(lines)


if __name__ == "__main__":
    mcp.run(transport="stdio")
