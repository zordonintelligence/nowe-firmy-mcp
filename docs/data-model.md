# Data model

## Where the data comes from

Entries come from **CEIDG** (Central Register and Information on Economic Activity) via the official
data warehouse [API, v3](https://akademia.biznes.gov.pl/portal/004856) and are refreshed **daily at 07:00 Europe/Warsaw**. The database holds **5 811 942** visible
entries (measured 2026-12-03). On a typical business day **200–500** new businesses are registered
(weekends are lower).

Only entries marked as visible under our RODO procedure are returned.

## A company record

| Field | Meaning |
|---|---|
| `id` | internal identifier, stable — use it for dossiers and CRM calls |
| `nazwaFirmy` | business name as declared |
| `nip`, `regon` | tax and statistical identifiers |
| `status` | `aktywny`, `oczekuje`, `zawieszony`, `wykreslony` |
| `dataRozpoczecia` | start of business activity (may be in the future) |
| `pkdGlowne` | main PKD code with title |
| `pkdPozostale` | additional PKD codes |
| `miasto`, `wojewodztwo`, `powiat`, `gmina`, `ulica`, `kodPocztowy` | registered address |
| `imie`, `nazwisko` | owner's name for sole proprietorships |
| `email`, `telefon`, `stronaWww` | contact channels **where the entrepreneur declared them** |
| `linkCeidg` | link to the official CEIDG entry |

Search results (`search_new_companies`) return a compact subset; `get_company_dossier` returns
the full record plus `pkdDetails` and `crmState`.

## Statuses — read this before filtering

- **`aktywny`** — operating. This is the default filter.
- **`oczekuje`** — registered with a **future start date**. The business exists in the registry,
  but has not opened yet. Reachable with `datePreset: "upcoming"`, which includes `aktywny` too.
- **`zawieszony`** — suspended activity.
- **`wykreslony`** — removed from the registry.

`datePreset` filters on the **business start date** (`dataRozpoczęcia`, stored as `dataPowstania`):

- `upcoming` — start date between today and today + 30 days (window capped to skip corrupt CEIDG dates),
- `last7` / `last30` — start date within the last 7 or 30 days,
- `all` — no date filter.

Registration date and start date are different fields in CEIDG; a business can be registered today
and start in three weeks.

## PKD codes

PKD codes are used without dots: division `62`, class `6201`, subclass `6201Z`.
`resolve_industry_pkd` maps plain language to codes and to industry slugs (`zawody`) that can be
passed straight into `search_new_companies`.

## Contact data — the honest version

- Contact details are **declared by the entrepreneur in CEIDG**. Neither CEIDG nor we verify them.
- Roughly **21%** of entries declare a phone or e-mail; use `hasPhone` / `hasEmail` / `hasWebsite`
  to search only those.
- A declared address is the **registered** address, not necessarily where the business operates.
- Field-level visibility and the number of records per call depend on the plan and are enforced
  server-side — see [limits and plans](limits-and-plans.md).

## RODO / GDPR

Many CEIDG entries concern **natural persons** (sole proprietorships), so the data is personal data.

- Use it only with a lawful basis (legitimate interest for B2B outreach is common in the EU, but
  document your assessment).
- Do not build a bulk copy of the registry, do not resell the data, and honour opt-out requests.
- The Mini-CRM is for your own working lists, not for redistribution.
- We expose only entries marked as visible under our procedure; that does not transfer the
  compliance obligation to us — it stays with you as the data user.

## Pagination

MCP pagination is **cursor-based**. Send `page: 1` (higher pages are rejected) and pass the
returned `nextCursor` as `cursor`. Stop when `hasMore` is `false`. Cursors are opaque — do not
parse or construct them.
