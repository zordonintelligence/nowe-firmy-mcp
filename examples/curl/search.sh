#!/usr/bin/env bash
# Search companies registered in the last 7 days, in IT, with a declared e-mail.
set -euo pipefail

: "${NF_KEY:?set NF_KEY first (panel: API & MCP)}"
: "${NF_ENDPOINT:=https://nowe-firmy.pl/api/mcp}"

curl -sS "$NF_ENDPOINT" \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H "Authorization: Bearer $NF_KEY" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{
        "name":"search_new_companies",
        "arguments":{
          "pkdSections":["62"],
          "datePreset":"last7",
          "hasEmail":true,
          "limit":5,
          "sortBy":"dataRozpoczecia",
          "sortDir":"desc"
        }}}'
