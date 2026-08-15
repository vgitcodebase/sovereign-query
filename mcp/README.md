# SQC over MCP

[MCP](https://modelcontextprotocol.io) is the emerging standard for connecting AI agents to
tools and data. This directory defines how to expose a **Sovereign Query node** as an MCP
server, so any MCP-capable agent (Claude, and others) can query your data *natively* — while
your data stays on the node.

## The two tools

An SQC MCP server advertises exactly two tools (see [`tools.json`](tools.json)):

- **`describe_data`** — returns the data's *shape* (field names only). The agent calls this
  first to learn what it can ask about. **No records are returned.**
- **`query_data`** — runs a structured query and returns a **cited answer**. The agent writes
  the query; the node holds the data and answers it.

## The sovereignty rule for MCP servers

An MCP tool result is normally fed back into the model's context. That would break the whole
point. **An SQC MCP server therefore returns the answer to the *user surface*, and returns to
the *model* only what the operator allows** — by default, a citation-level summary, never the
raw `rows`. The operator chooses, per deployment, whether the model sees the answer at all.

This is what makes "your AI never sees your data" true even inside an agent loop: the model
issues the tool call (the query) and is told *that it succeeded* and *where the answer went* —
the records themselves land with the human, not back in the prompt.

## Running one

A conforming MCP server wraps a node's `/describe` and `/query` endpoints (see
[`../SPEC.md`](../SPEC.md) §6) behind the two tools above. Any node that honors the contract
can sit behind it. [Validiti](https://validiti.com) ships a sealed reference node; the server
shim that adapts it to MCP is what belongs here — contributions welcome.
