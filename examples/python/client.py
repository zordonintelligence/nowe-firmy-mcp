#!/usr/bin/env python3
"""Minimal MCP client for nowe-firmy.pl — standard library only.

Usage:
    export NF_KEY="nf_live_..."
    python3 examples/python/client.py
"""

import json
import os
import sys
import urllib.error
import urllib.request

ENDPOINT = os.environ.get("NF_ENDPOINT", "https://nowe-firmy.pl/api/mcp")
KEY = os.environ.get("NF_KEY", "")


def rpc(method: str, params: dict | None = None, req_id: int = 1) -> dict:
    """Call the server and return the JSON-RPC response.

    The server may answer with application/json or an SSE stream; both are handled.
    """
    body = {"jsonrpc": "2.0", "id": req_id, "method": method}
    if params is not None:
        body["params"] = params

    request = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "Authorization": f"Bearer {KEY}",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            raw = response.read().decode("utf-8")
            content_type = response.headers.get("Content-Type", "")
            quota = response.headers.get("X-Quota-Daily-Remaining")
    except urllib.error.HTTPError as exc:
        sys.exit(f"HTTP {exc.code}: {exc.read().decode('utf-8', 'replace')[:400]}")

    if quota:
        print(f"[quota remaining: {quota}]", file=sys.stderr)

    # The server currently answers application/json; the SSE branch keeps the client
    # compatible with Streamable HTTP servers that stream.
    if "text/event-stream" in content_type:
        for line in reversed(raw.splitlines()):
            if line.startswith("data:"):
                return json.loads(line[5:].strip())
        sys.exit("empty SSE response")

    return json.loads(raw)


def main() -> None:
    if not KEY:
        sys.exit("Set NF_KEY (panel: API & MCP)")

    def unwrap(payload: dict) -> dict:
        if "error" in payload:
            err = payload["error"]
            sys.exit(f"JSON-RPC {err.get('code')}: {err.get('message')}")
        return payload["result"]

    listed = unwrap(rpc("tools/list"))
    names = [tool["name"] for tool in listed["tools"]]
    print("tools:", ", ".join(names))

    result = rpc(
        "tools/call",
        {
            "name": "search_new_companies",
            "arguments": {
                "pkdSections": ["62"],
                "datePreset": "last7",
                "hasPhone": True,
                "limit": 5,
            },
        },
        req_id=2,
    )

    payload = unwrap(result)["structuredContent"]
    print(f"found {payload['count']} companies (hasMore={payload['hasMore']})")
    for company in payload["companies"]:
        print(f"- {company.get('nazwaFirmy')} | {company.get('miasto')} | {company.get('status')}")


if __name__ == "__main__":
    main()
