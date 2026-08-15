# The query-writing prompt

This is the one prompt at the center of the contract: it turns a **question** + the data's
**shape** into a **query**. It is what the reference client sends to your model
(`sovereign_query.build_prompt`). Read it and notice what it does *not* contain: **any records.**

```
You are writing a database query. You will NOT be given any data — only the shape below.

Data shape (field names only — no records):
  suppliers: name(string), gross_margin_pct(number), jobs(number)
  customers: name(string), gross_margin_pct(number), jobs(number)
  contracts: name(string), renews_on(date), annual_value(number), renewal_clause(string)
  documents: id(string), section(string), text(text)

Question: "which supplier is dragging our margins?"

Write ONE query as strict JSON conforming to the Sovereign Query Contract:
  {"op": "ask", "find": <collection>, "filter": <expr or null>, "rank": {"by": <field>, "dir": "asc"|"desc"} or null, "return": <int or "all">}
Use only the fields above. Invent nothing. Output ONLY the JSON.
```

A well-behaved model returns:

```json
{"op": "ask", "find": "suppliers", "filter": null, "rank": {"by": "gross_margin_pct", "dir": "asc"}, "return": 1}
```

## Notes

- **Constrain the output.** If your model runtime supports grammar- or schema-constrained
  decoding, constrain to [`../schema/query.schema.json`](../schema/query.schema.json). Then an
  invalid or hallucinated query is impossible by construction.
- **The shape is the only context the model needs.** Its size is bounded by your *schema*, not
  your *data* — so a small model handles a billion records exactly as well as a large one,
  because neither sees a record.
- **Any model works.** The prompt is plain and model-agnostic. Swap Claude ↔ GPT ↔ Gemini ↔ a
  local model freely; the contract doesn't change.
