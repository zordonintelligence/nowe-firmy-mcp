# Security policy

## Reporting a vulnerability

Email **hi@zordonintelligence.pl** with:

- the affected endpoint or tool,
- reproduction steps (request shape, without your API key),
- observed vs expected behaviour,
- whether data was exposed.

Please **do not open a public issue** for security reports. We aim to acknowledge within two
business days.

## Scope

- `https://nowe-firmy.pl/api/mcp` and `/api/v1/*`
- authentication, scopes and quota enforcement
- data exposure beyond the plan (e.g. paid fields returned on a free key)
- injection through tool arguments

## Out of scope

- missing rate limits on public marketing pages,
- reports about data being "public in CEIDG" — that is the nature of the registry,
- social engineering.

## No bug bounty

We do not run a paid bounty programme. We credit reporters in the changelog if they wish.

## Keys

If you leaked a key, delete it in the panel (**API & MCP**) and create a new one. Keys are
revoked immediately.
