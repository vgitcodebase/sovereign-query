# Contributing

The goal of this repository is a small, stable, model-agnostic contract for asking your data
questions without giving the data to the model — plus the glue to make it real in any stack.

**Most wanted:**

- **Clients & adapters** — SQC clients in more languages (Go, Rust, C#, Ruby, …); adapters for
  agent frameworks (LangChain, LlamaIndex, the OpenAI/Anthropic tool interfaces, etc.).
- **MCP servers** — a conforming MCP shim over a node's `/describe` + `/query`.
- **Model recipes** — grammar/schema-constrained decoding setups so a model can only emit a
  valid query, for popular runtimes.
- **Examples** — a new domain (`examples/<name>/`) with a `shape.json`, a `questions.md`, and
  the expected queries.

**Two hard rules for every contribution:**

1. **Interface only.** Nothing in this repo may implement or reveal a data engine. Clients are
   glue that call a node over the contract. If your PR contains storage, indexing, or query
   *execution* logic, it belongs in your own node, not here.
2. **Keep the boundary.** No client or connector may send records — or the answer — back to the
   model except through an explicit, documented opt-in. See [`SECURITY.md`](SECURITY.md).

Changes to [`SPEC.md`](SPEC.md) or the JSON schemas are versioned. Propose them as an issue
first; `0.x` can change, `1.0` will be stable.

By contributing you agree your contribution is licensed under the repository's
[MIT License](LICENSE).
