# Self-hosted Polymarket data MCP server (remote, read-only)

Exposes Polymarket's *public* market data (Gamma API + CLOB price history)
as MCP tools. Unlike the Kalshi setup, this needs **no API key, wallet, or
private key** — Polymarket's read endpoints are unauthenticated. There is
no order-placement tool here; this is viewing/research only.

## Tools

- `list_markets` — top markets by volume/liquidity/etc, with current prices
- `get_market` — full detail for one market by slug or id
- `get_price_history` — historical price series for one outcome token
- `list_events` — themed groups of related markets

## Deploy (Railway)

1. Push this folder to a new GitHub repo (public or private, doesn't matter —
   no secrets live here).
2. In Railway: New Project > GitHub Repository > select the repo.
3. Under Settings > Networking, click "Generate Domain". Check the deploy
   logs for which port the server actually bound to (Railway may inject its
   own default) and make sure the domain's target port matches it.
4. No environment variables needed.
5. Your MCP endpoint is `https://<your-app>.up.railway.app/mcp`.

## Add it to Claude

Customize > Connectors > "+" > Add custom connector, paste the `/mcp` URL,
save. No OAuth Client ID/Secret needed.

## Note on exposure

Since this proxies only Polymarket's already-public data and offers no
write/trade capability, there's no meaningful risk even if the URL leaks —
worst case someone else reads the same public market data through your
server.
