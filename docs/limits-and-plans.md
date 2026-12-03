# Limits and plans

## Quotas

| Plan | Tool calls per day | Rows per response | Keys | Mini-CRM |
|---|---|---|---|---|
| Free | 50 | 5 | 1 | — |
| Monthly | 500 | 50 | 5 | yes |
| Yearly / Lifetime | 1 500 | 50 | 5 | yes |

The daily counter resets at midnight **Europe/Warsaw**, not UTC.

## Burst limit

**60 tool calls per minute**, counted across all keys of an organization. Exceeding it returns
HTTP `429` and JSON-RPC `-32000`. The limit protects the database from agent loops; a normal
prospecting session stays far below it.

## Headers

| Header | Present on | Meaning |
|---|---|---|
| `X-RateLimit-Limit` | every request | per-minute limit (60) |
| `X-RateLimit-Remaining` | every request | calls left in the current minute |
| `X-Quota-Daily-Limit` | tool calls | daily limit for the plan |
| `X-Quota-Daily-Remaining` | tool calls | calls left today |

## What consumes quota

- `tools/call` — one unit per call.
- `initialize`, `tools/list`, `resources/*`, `prompts/*` — free.
- A tool result with `isError: true` — **refunded**; validation errors cost nothing.

## Field visibility

Free-plan responses are redacted **on the server**, before serialization (ADR-004). Redaction is
not a client-side trick: the HTTP payload never contains the fields below.

| Field | Free | Paid |
|---|---|---|
| Company name, city, voivodeship, PKD, status, start date | visible | visible |
| `nip` | `123 ••• •• ••` | full |
| `regon` | `123 ••••••` | full |
| `imie` / `nazwisko` | first letter + dots | full |
| `ulica` | `ul. ••••••••` | full |
| `email` | `j••••••••@p•••••••.pl` | full |
| `telefon` | `601 ••• •••` | full |
| `stronaWww` | `https://p••••••.pl` | full |
| `linkCeidg` | `#locked` | full |

If a field you need is masked, that is the plan boundary — not a bug. Paid plans return complete
records, 50 rows per call, and the Mini-CRM tools.

## Keys

- Keys are **organization-scoped**, not user-scoped: a key sees the organization's Mini-CRM
  lists and shared saved views.
- 1 key on Free, 5 on paid plans. Deleting a key revokes it immediately.
- New keys get `firms:read`; paid organizations also get `crm:read` and `crm:write`.

## Recommendations

- Read `X-Quota-Daily-Remaining` and stop at 10% to leave headroom for retries.
- Cache `get_market_facets` and `resolve_industry_pkd` — they change slowly.
- Never put a key in a browser bundle. If you need a public demo, proxy it server-side.
