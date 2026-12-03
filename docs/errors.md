# Errors and retries

## Transport errors

| HTTP | JSON-RPC | Meaning | Fix |
|---|---|---|---|
| 401 | — | missing or invalid key | send `Authorization: Bearer <key>` or `x-api-key: <key>` |
| 403 | — | key lacks the scope for this tool | create a key with `crm:read` / `crm:write` (paid plans) |
| 415 | — | wrong `Content-Type` | use `application/json` |
| 429 | `-32000` | more than 60 calls in a minute | exponential backoff, retry after the window |
| 503 | — | server unavailable | retry with backoff; check the status page |

## JSON-RPC errors

| Code | Meaning | Quota |
|---|---|---|
| `-32029` | daily quota exhausted | not consumed |
| `-32602` | invalid params / arguments | refunded |
| `-32601` | unknown method or tool name | not consumed |
| `-32700` | malformed JSON | not consumed |
| `-32000` | rate limited | not consumed |

Tool-level failures return a normal result with `isError: true` and a human-readable
`content[0].text`. The daily unit is **refunded** — you do not pay for validation errors.

## Reading limits from headers

```
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 41
X-Quota-Daily-Limit: 50
X-Quota-Daily-Remaining: 37
```

Stop a batch at ~10% remaining to leave room for retries.

## Retry policy that works

- `429` and `503`: retry with exponential backoff (1 s, 2 s, 4 s, 8 s), max 4 attempts.
- `-32029`: do not retry — wait for the next Europe/Warsaw day or upgrade.
- `-32602`: fix the arguments; retrying the same payload will fail again.
- Empty `tools/list`: create a new key (old keys may have no valid scopes).

## Reporting a bug

Open an issue with the request `id`, the tool name, the argument shape (without your key) and the
response headers. Never paste your key.
