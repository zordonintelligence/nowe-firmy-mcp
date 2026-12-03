# Tools reference

All tools are called through `tools/call` with `params.name` and `params.arguments`.
Arguments are validated against the schema; invalid input returns `isError: true` and costs no quota.

```
POST https://nowe-firmy.pl/api/mcp
Content-Type: application/json
Accept: application/json, text/event-stream
Authorization: Bearer <key>
```

---

## `search_new_companies` — `firms:read`

Search visible CEIDG companies. Default status is `aktywny`; `datePreset: "upcoming"` also
includes `oczekuje` (registered, not yet operating).

| Argument | Type | Notes |
|---|---|---|
| `search` / `q` | string | name, NIP, city or PKD code |
| `wojewodztwa` | string[] | e.g. `["MAZOWIECKIE","ŚLĄSKIE"]` |
| `voivodeship` | string | single voivodeship (alias) |
| `pkdSections` | string[] | PKD codes or divisions without dots, e.g. `["62","6201Z"]` |
| `pkdCodes` | string[] | alias for `pkdSections` |
| `zawody` | string[] | industry slugs from `resolve_industry_pkd` |
| `statuses` | enum[] | `aktywny`, `oczekuje`, `zawieszony`, `wykreslony` |
| `status` | string | single status or `all` |
| `datePreset` | enum | `all`, `upcoming` (start date today…+30 days), `last7`, `last30` — filters the **business start date** (`dataRozpoczęcia`) |
| `hasPhone` / `hasEmail` / `hasWebsite` | boolean | require a declared contact channel |
| `sortBy` | enum | `dataRozpoczecia` (default) or `nip` |
| `sortDir` | enum | `asc` / `desc` (default `desc`) |
| `page` | integer | must be `1`; use `cursor` for the rest |
| `cursor` | string | `nextCursor` from the previous response |
| `limit` | integer | 1–50; the plan caps it (Free: 5) |

Returns:

```json
{
  "count": 5,
  "boundedTotalCount": 241,
  "hasMore": true,
  "nextCursor": "eyJkIjoiMjAyNi0xMi0wMyIsImlkIjoxMjM0NX0",
  "companies": [ { "id": "12345", "nazwaFirmy": "…", "status": "aktywny", "pkdGlowne": "…" } ],
  "planNotice": "…"
}
```

`boundedTotalCount` is capped — do not present it as a precise total.

---

## `get_company_dossier` — `firms:read`

Full record for one company, plus PKD description and (with `crm:read`) its CRM state.

| Argument | Type | Notes |
|---|---|---|
| `companyId` | integer | record `id` from a search result |
| `nip` | string | 10 digits |
| `regon` | string | 9 or 14 digits |

Returns `found`, `company`, `pkdDetails`, `crmState`.

---

## `resolve_industry_pkd` — `firms:read`

Turns a plain-language industry into PKD codes and industry slugs.

| Argument | Type | Notes |
|---|---|---|
| `query` | string | e.g. `"programista"`, `"biuro rachunkowe"`, `"IT"` |
| `maxResults` | integer | 1–30, default 15 |

Returns `pkdMatches`, `matchingZawody`, `matchingDivisions`. Feed `zawody` and `pkdSections`
back into `search_new_companies`.

---

## `get_market_facets` — `firms:read`

Database statistics — no arguments.

Returns `totalDatabaseCount`, `voivodeships[]`, `statuses[]`, `pkdSections[]`, `strategy`.
Cache it; it changes slowly.

---

## `get_account_quota` — `firms:read`

Plan, daily limit, remaining calls and key scopes — no arguments.
Use it as a health check before a batch run.

---

## `list_crm_lists` — `crm:read`

Returns `lists[]`, `limits`, `savedViews[]`.

Keys are organization-scoped: `savedViews` are the organization owner's shared views.

---

## `get_crm_list_companies` — `crm:read`

| Argument | Type | Notes |
|---|---|---|
| `listId` | string | optional; defaults to the `Ulubione` list |
| `page` | integer | must be `1` |
| `cursor` | string | pagination |
| `limit` | integer | 1–50, default 25 |
| `rowColor` | enum | `amber`, `orange`, `emerald`, `sky`, `violet`, `rose`, `slate` |
| `stage` | enum | `NEW`, `TO_CONTACT`, `CONTACTED`, `OFFER_SENT`, `WON`, `REJECTED` |

Returns `list`, `totalCount`, `hasMore`, `nextCursor`, `companies[]`.

---

## `save_companies_to_crm_list` — `crm:write`

| Argument | Type | Notes |
|---|---|---|
| `companyIds` | integer[] | 1–50 identifiers |
| `nips` | string[] | 1–50 NIPs (alternative to IDs) |
| `listId` | string | existing list |
| `createListName` | string | create a list instead |

Returns `listId`, `addedCount`, `skippedInvalidIds[]`, `skippedInvalidNips[]`,
`skippedOverLimit`.

---

## `update_company_crm_lead` — `crm:write`

| Argument | Type | Notes |
|---|---|---|
| `companyId` / `nip` | integer / string | identify the company |
| `stage` | enum | pipeline stage (same values as above) |
| `rowColor` | enum \| null | row colour |
| `note` | string \| null | max 500 characters; control characters are stripped |

Returns `companyId`, `stage`, `rowColor`, `note`.

---

## `remove_companies_from_crm_list` — `crm:write`

| Argument | Type | Notes |
|---|---|---|
| `listId` | string | required |
| `companyIds` | integer[] | 1–50 |

Returns `listId`, `removedCount`.

---

## Resources and prompts

| Kind | Name | Use |
|---|---|---|
| resource | `nowefirmy://taxonomy/filters` | voivodeships, PKD codes, industries, statuses |
| resource | `nowefirmy://account/quota` | plan and remaining quota |
| prompt | `daily_b2b_prospecting` | parameters: `branza`, `wojewodztwo`, `tylkoZTelefonem` |
| prompt | `prepare_cold_outreach` | parameter: `nip` |
| prompt | `regional_market_snapshot` | parameters: `wojewodztwo`, `branza` |
