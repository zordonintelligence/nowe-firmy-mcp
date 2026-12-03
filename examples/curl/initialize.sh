#!/usr/bin/env bash
# Handshake only — does not consume the daily quota.
set -euo pipefail

: "${NF_ENDPOINT:=https://nowe-firmy.pl/api/mcp}"

curl -sS "$NF_ENDPOINT" \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{
        "protocolVersion":"2025-06-18","capabilities":{},
        "clientInfo":{"name":"curl","version":"0"}}}'
