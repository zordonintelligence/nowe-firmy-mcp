# nowe-firmy-mcp

**MCP server for the Polish business registry (CEIDG).** Query **5.81 million** sole
proprietorships — including companies registered today and businesses that have **not started
operating yet** — from Claude, Cursor, or any MCP client.

- Refreshed daily at **07:00 Europe/Warsaw**
- Search by name, NIP, city, **PKD** code, industry, voivodeship and CEIDG status
- Filter by contact availability (phone / e-mail / website)
- Company dossier by NIP or REGON, with full PKD description
- Mini-CRM: save leads to lists, set pipeline stage and notes (paid plans)

```
Endpoint   https://nowe-firmy.pl/api/mcp
Transport  stateless Streamable HTTP, JSON-RPC 2.0
Auth       Authorization: Bearer <key>   or   x-api-key: <key>
```

---

## 60-second smoke test

Get a key in the panel (**API & MCP**) and call the server with `curl`:

```bash
export NF_KEY="nf_live_your_key"

curl -sS https://nowe-firmy.pl/api/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H "Authorization: Bearer $NF_KEY" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

A free key returns five tools (`firms:read`). A paid key returns ten, including Mini-CRM.

Search for companies registered in the last 7 days, in IT, with a phone number:

```bash
curl -sS https://nowe-firmy.pl/api/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H "Authorization: Bearer $NF_KEY" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{
        "name":"search_new_companies",
        "arguments":{"pkdSections":["62"],"datePreset":"last7","hasPhone":true,"limit":5}}}'
```

The result is in `result.structuredContent.companies[]`, with `count` and `hasMore`
(plus `nextCursor` for the next page).

---

## Connect a client

### Claude Desktop

`~/Library/Application Support/Claude/claude_desktop_config.json` (macOS):

```json
{
  "mcpServers": {
    "nowe-firmy": {
      "type": "http",
      "url": "https://nowe-firmy.pl/api/mcp",
      "headers": { "Authorization": "Bearer nf_live_your_key" }
    }
  }
}
```

Restart Claude Desktop. The tool menu should list the company tools
(`search_new_companies`, `get_company_dossier`, `resolve_industry_pkd`, `get_market_facets`).

### Cursor

`.cursor/mcp.json` in your project:

```json
{
  "mcpServers": {
    "nowe-firmy": {
      "url": "https://nowe-firmy.pl/api/mcp",
      "headers": { "Authorization": "Bearer nf_live_your_key" }
    }
  }
}
```

### n8n (no MCP client needed)

Use an **HTTP Request** node — the server is plain JSON-RPC:

```
POST https://nowe-firmy.pl/api/mcp
Content-Type: application/json
Authorization: Bearer <key>

{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{
  "name":"search_new_companies",
  "arguments":{"pkdSections":["62"],"hasEmail":true,"limit":5}}}
```

Importable example: [`examples/n8n/workflow.json`](examples/n8n/workflow.json).

More clients (Python, TypeScript) live in [`examples/`](examples/).

---

## Tools

| Tool | Scope | What it does |
|---|---|---|
| `search_new_companies` | `firms:read` | Search visible companies: phrase, PKD, industry, voivodeship, status, date preset, contact availability, cursor pagination |
| `get_company_dossier` | `firms:read` | Full dossier by `companyId`, NIP or REGON, with PKD details and CRM state |
| `resolve_industry_pkd` | `firms:read` | Turn "accounting office" or "programista" into PKD codes and industry slugs |
| `get_market_facets` | `firms:read` | Database statistics: total count, 16 voivodeships, CEIDG statuses, PKD sections |
| `get_account_quota` | `firms:read` | Your plan, daily quota, remaining calls and key scopes |
| `list_crm_lists` | `crm:read` | Mini-CRM lists, plan limits and saved views |
| `get_crm_list_companies` | `crm:read` | Companies on a list with their CRM stage, row colour and note |
| `save_companies_to_crm_list` | `crm:write` | Add up to 50 companies (by IDs or NIPs) to a list, or create a list |
| `update_company_crm_lead` | `crm:write` | Set pipeline stage, row colour and a note (max 500 chars) |
| `remove_companies_from_crm_list` | `crm:write` | Remove up to 50 companies from a list |

Full argument reference: [`docs/tools.md`](docs/tools.md).

**MCP resources:** `nowefirmy://taxonomy/filters` (voivodeships, PKD, industries, statuses),
`nowefirmy://account/quota` (plan and limits).
**Prompts:** `daily_b2b_prospecting`, `prepare_cold_outreach`, `regional_market_snapshot`.

---

## Limits

| Plan | Tool calls / day | Rows per response | Field access | Mini-CRM | Key scopes |
|---|---|---|---|---|---|
| Free | 50 | 5 | reduced | — | `firms:read` |
| Monthly | 500 | 50 | full | yes | `firms:read`, `crm:read`, `crm:write` |
| Yearly / Lifetime | 1 500 | 50 | full | yes | `firms:read`, `crm:read`, `crm:write` |

- Burst limit: **60 tool calls per minute**.
- Headers on every call: `X-RateLimit-Limit`, `X-RateLimit-Remaining`,
  `X-Quota-Daily-Limit`, `X-Quota-Daily-Remaining`.
- Exceeding the daily quota returns JSON-RPC error `-32029`.
- A tool error (`isError: true`) **refunds** the daily unit — you do not pay for validation errors.
- API keys: 1 on Free, 5 on paid plans.

Details: [`docs/limits-and-plans.md`](docs/limits-and-plans.md).

---

## Data: what it is and what it is not

- **5 811 942** visible CEIDG entries (measured 2026-12-03), refreshed daily at 07:00.
- **200–500** new registrations on a typical business day (weekends are lower).
- The server returns only entries marked as visible under our RODO procedure.
- **Contact details are declared by the entrepreneur in CEIDG. We do not verify them.**
  Roughly **21%** of entries declare a phone or e-mail — filters let you ask only for those.
- The Free plan is for **evaluation**: 5 records per call, and these fields are masked
  server-side — NIP, REGON, owner name, street, e-mail, phone, website and the CEIDG link.
  Company name, city, voivodeship, PKD, status and start date stay visible.
- Paid plans return complete records, 50 rows per call, and the Mini-CRM tools.
- **`datePreset: "upcoming"`** returns businesses with a future start date — registered, not yet
  operating. This is the field most lead databases do not expose.

Data model, statuses and RODO notes: [`docs/data-model.md`](docs/data-model.md).

---

## Errors

| Symptom | Cause | Fix |
|---|---|---|
| `401` / `403` | Missing or invalid key | Create a key in **Panel → API & MCP** |
| Empty `tools/list` | Key has no valid scopes (old keys) | Create a new key — new keys get `firms:read` by default |
| `-32029` | Daily quota exhausted | Wait until the next day (Europe/Warsaw) or upgrade |
| `429` / `-32000` | More than 60 calls in a minute | Back off and retry |
| `-32602` | Invalid arguments | Check `docs/tools.md` — validation errors are refunded |

Full list: [`docs/errors.md`](docs/errors.md).

---

## Documentation

- [Quick start](docs/quickstart.md) — from zero to the first result
- [Tools reference](docs/tools.md) — every argument and output shape
- [Data model](docs/data-model.md) — CEIDG fields, statuses, masking, RODO
- [Limits and plans](docs/limits-and-plans.md) — quotas, headers, keys
- [Errors](docs/errors.md) — JSON-RPC codes and retry rules

## Support

Open an [issue](https://github.com/zordonintelligence/nowe-firmy-mcp/issues) for bugs and
integration questions. Security reports: see [SECURITY.md](SECURITY.md) — please do not open a
public issue for vulnerabilities.

## License

Code and examples: **MIT**. Documentation: **CC BY 4.0**.
Publisher: Zordon Intelligence sp. z o.o. (KRS 0001190915, NIP 7252358503).

---

## Polski — skrót

Serwer MCP do bazy **CEIDG**: 5,81 mln firm, aktualizacja codziennie o 7:00, filtr firm
z przyszłą datą startu (`datePreset: "upcoming"`), kody PKD, województwa, statusy i dostępność
kontaktu. Działa z Claude Desktop, Cursorem i n8n; klucz tworzysz w panelu (**API i MCP**).

- Plan darmowy: 50 wywołań dziennie, 5 rekordów w odpowiedzi, kontakt zamaskowany.
- Plany płatne: 500–1 500 wywołań dziennie, 50 rekordów, pełne dane kontaktowe, Mini-CRM.
- Dane kontaktowe pochodzą z deklaracji przedsiębiorcy w CEIDG — **nie weryfikujemy ich**.

Pełna dokumentacja: [`docs/`](docs/). Cennik: <https://nowe-firmy.pl/cennik>.
