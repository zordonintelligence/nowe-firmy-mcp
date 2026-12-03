/**
 * Minimal MCP client for nowe-firmy.pl — fetch only, Node 18+.
 *
 * Usage:
 *   export NF_KEY="nf_live_..."
 *   npx tsx examples/typescript/client.ts
 */

const ENDPOINT = process.env.NF_ENDPOINT ?? "https://nowe-firmy.pl/api/mcp";
const KEY = process.env.NF_KEY ?? "";

interface JsonRpcResponse {
  result?: { tools?: Array<{ name: string }>; structuredContent?: any };
  error?: { code: number; message: string };
}

async function rpc(method: string, params?: unknown, id = 1): Promise<JsonRpcResponse> {
  const response = await fetch(ENDPOINT, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json, text/event-stream",
      Authorization: `Bearer ${KEY}`,
    },
    body: JSON.stringify({ jsonrpc: "2.0", id, method, ...(params ? { params } : {}) }),
  });

  if (!response.ok) {
    throw new Error(`HTTP ${response.status}: ${(await response.text()).slice(0, 400)}`);
  }

  const remaining = response.headers.get("x-quota-daily-remaining");
  if (remaining) console.error(`[quota remaining: ${remaining}]`);

  const contentType = response.headers.get("content-type") ?? "";
  const raw = await response.text();

  if (contentType.includes("text/event-stream")) {
    const line = raw
      .split("\n")
      .reverse()
      .find((candidate) => candidate.startsWith("data:"));
    if (!line) throw new Error("empty SSE response");
    return JSON.parse(line.slice(5).trim());
  }

  return JSON.parse(raw);
}

async function main(): Promise<void> {
  if (!KEY) throw new Error("Set NF_KEY (panel: API & MCP)");

  const tools = await rpc("tools/list");
  console.log("tools:", tools.result?.tools?.map((tool) => tool.name).join(", "));

  const result = await rpc(
    "tools/call",
    {
      name: "search_new_companies",
      arguments: { pkdSections: ["62"], datePreset: "last7", hasEmail: true, limit: 5 },
    },
    2,
  );

  const payload = result.result?.structuredContent;
  if (!payload) throw new Error("unexpected response shape");

  console.log(`found ${payload.count} companies (hasMore=${payload.hasMore})`);
  for (const company of payload.companies) {
    console.log(`- ${company.nazwaFirmy} | ${company.miasto} | ${company.status}`);
  }
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
