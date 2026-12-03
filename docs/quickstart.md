# Quick start

From zero to your first company record in about three minutes.

## 1. Get a key

1. Create an account at <https://nowe-firmy.pl/app>.
2. Open **API & MCP** in the panel and create a key.
3. New keys get `firms:read` by default. Paid plans also get `crm:read` and `crm:write`.

The key looks like `nf_live_...` and is shown once — store it in your secret manager.

## 2. Confirm the server is reachable

```bash
curl -sS https://nowe-firmy.pl/api/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{
        "protocolVersion":"2025-06-18","capabilities":{},
        "clientInfo":{"name":"curl","version":"0"}}}'
```

`initialize` does not consume your daily quota. Then list tools:

```bash
curl -sS https://nowe-firmy.pl/api/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H "Authorization: Bearer $NF_KEY" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
```

A free key returns **five** tools. An empty list almost always means the key has no valid
scopes (old keys created before the scope migration) — create a new key.

## 3. First search

```bash
curl -sS https://nowe-firmy.pl/api/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H "Authorization: Bearer $NF_KEY" \
  -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{
        "name":"search_new_companies",
        "arguments":{"wojewodztwa":["MAZOWIECKIE"],"datePreset":"last7","hasEmail":true,"limit":5}}}'
```

Read the payload from `result.structuredContent`:

| Key | Meaning |
|---|---|
| `count` | number of records in this page |
| `companies` | array of company records |
| `hasMore` | whether another page exists |
| `nextCursor` | pass as `cursor` for the next page |
| `boundedTotalCount` | capped result count (not a full `COUNT(*)`) |
| `planNotice` | present on the Free plan |

## 4. Connect your client

- [Claude Desktop and Cursor](../README.md#connect-a-client)
- [n8n](../README.md#n8n-no-mcp-client-needed)
- [Python](../examples/python/client.py) · [TypeScript](../examples/typescript/client.ts)

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `401 Unauthorized` | key missing or wrong header | send `Authorization: Bearer <key>` or `x-api-key: <key>` |
| `tools/list` is `[]` | key has no valid scopes | create a new key |
| `-32029` | daily quota exhausted | wait for the next Europe/Warsaw day, or upgrade |
| `429` | tool burst (25/min), request burst (60/min) or daily quota | back off; check `X-Quota-Daily-Remaining` |
| Empty `companies` | filters too narrow | start with `get_market_facets`, then widen |

Every `tools/call` response carries `X-Quota-Daily-Remaining` — read it instead of guessing.
