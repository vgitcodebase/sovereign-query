# The Sovereign Query Contract — v0.1

A small, model-agnostic contract for asking questions of your own data **without giving the
data to the model.** A *client* turns a natural-language question into a **query** (with the
help of any model you choose), and a *node* runs that query over your records and returns a
**cited answer**. The model sees only the data's *shape*; the node holds the data; the answer
goes to the caller.

This document defines three JSON documents — **Shape**, **Query**, **Answer** — and the two
node endpoints that exchange them. It says nothing about how a node stores or answers data;
any implementation that honors these documents is compliant.

---

## 1. Roles

| Role | Does | Never does |
|---|---|---|
| **Model** (Claude / GPT / Gemini / local / …) | Reads the **Shape** + the question → writes a **Query** | Receive any record, or the Answer |
| **Client** | Fetches the Shape, asks the model for a Query, sends it to the node, returns the Answer to the caller | Send records to the model |
| **Node** | Holds the data; runs the Query; returns a cited **Answer** | Expose how it stores or computes |

The sovereignty guarantee is structural: the only thing that ever reaches the model is the
**Shape** (field names) and the caller's **question**. Records — and the resulting Answer — do
not go back to the model unless the caller explicitly chooses to send them.

---

## 2. Shape — describing your data to a model

A **Shape** lists the *collections* a node exposes and the *fields* in each. It contains
**field names and types only — never records.** A client fetches it from the node and puts it
in front of the model so the model can write valid queries.

```json
{
  "sqc": "0.1",
  "collections": {
    "suppliers":  { "fields": { "name": "string", "gross_margin_pct": "number", "jobs": "number" } },
    "customers":  { "fields": { "name": "string", "gross_margin_pct": "number", "jobs": "number" } },
    "contracts":  { "fields": { "name": "string", "renews_on": "date", "annual_value": "number", "renewal_clause": "string" } },
    "documents":  { "fields": { "id": "string", "section": "string", "text": "string" } }
  }
}
```

Field types: `string` · `number` · `date` · `bool` · `text` (free text). Optional per-field
hints (`enum`, `unit`, `description`) MAY be included; a node MUST ignore hints it doesn't use.

Full JSON Schema: [`schema/shape.schema.json`](schema/shape.schema.json).

---

## 3. Query — what the model writes

A **Query** is a single JSON object. It is the *only* thing the model produces.

```json
{
  "op": "ask",
  "find": "suppliers",
  "filter": null,
  "rank": { "by": "gross_margin_pct", "dir": "asc" },
  "return": 1,
  "as_of": null
}
```

| Field | Meaning |
|---|---|
| `op` | The verb — one of the abilities in §5. Default `ask`. |
| `find` | The collection to query (must exist in the Shape). |
| `filter` | A condition, or `null`. See §4. |
| `rank` | `{ "by": <field>, "dir": "asc"\|"desc" }`, or `null`. |
| `return` | A number, or `"all"`. |
| `as_of` | An ISO-8601 timestamp to answer *as of* that moment, or `null` (now). |

A node MUST reject a Query that references a field or collection absent from its Shape. A
client SHOULD constrain the model to emit only this structure (e.g. grammar-constrained
decoding) so an invalid or hallucinated query is impossible by construction.

Full JSON Schema: [`schema/query.schema.json`](schema/query.schema.json).

### 4. Filters

`filter` is either `null` or a small expression tree:

```json
{ "field": "renews_on", "op": "within_days", "value": 90 }
```

Comparison ops: `eq` `ne` `lt` `lte` `gt` `gte` `contains` `within_days` `before` `after`.
Boolean composition: `{ "all": [ …filters ] }` / `{ "any": [ …filters ] }` / `{ "not": filter }`.

---

## 5. Abilities (`op`)

The same contract drives more than questions. Each verb is written by the model exactly the
same way — the *answer* stays on the node.

| `op` | Meaning | Notes |
|---|---|---|
| `ask` | Return records / a computed answer | default |
| `count` | Return an exact count over **all** matches | not a sample |
| `prove` | Return a verifiable receipt for the matched record(s) | tamper-evidence |
| `history` | Return the version timeline of a record | uses `find` + record id in `filter` |
| `restore` | Restore a record to `as_of` | write op; node MAY require elevated auth |

A node MUST advertise which `op` values it supports (see `/describe`, §6). Unsupported ops
return `error.code = "unsupported_op"`.

---

## 6. Endpoints

A node exposes two endpoints. Transport is HTTPS; auth is a bearer token the caller holds.

### `GET /describe`
Returns the **Shape** plus node capabilities:

```json
{ "sqc": "0.1", "collections": { … }, "ops": ["ask","count","prove","history"], "node": "any label" }
```

### `POST /query`
Body is a **Query**. Returns an **Answer**:

```json
{
  "answer": "Northgate Passivation — 14.0% vs 21.9% book, across 38 jobs.",
  "rows": [ { "name": "Northgate Passivation", "gross_margin_pct": 14.0, "jobs": 38 } ],
  "sources": [ { "id": "WO-100132", "note": "margin 12.4%" }, { "id": "WO-100587", "note": "margin 13.9%" } ],
  "meta": { "scanned": "9,412 records", "took_ms": 0.4 }
}
```

| Field | Meaning |
|---|---|
| `answer` | A human-readable statement of the result. |
| `rows` | The data rows (the caller receives these; a client MUST NOT forward them to the model unless the caller opts in). |
| `sources` | Citations — the records the answer is drawn from. |
| `meta` | Free-form: how much was scanned, timing, etc. |

Errors: `{ "error": { "code": "…", "message": "…" } }` with codes
`invalid_query` · `unknown_field` · `unsupported_op` · `unauthorized`.

Full JSON Schema: [`schema/answer.schema.json`](schema/answer.schema.json).

---

## 7. Sovereignty requirements (normative)

A compliant **client** MUST:
1. Send the model **only** the Shape and the caller's question — never any `rows`, `sources`,
   or record contents.
2. Treat the Answer as belonging to the **caller**, not the model. It MUST NOT return `rows`
   or `sources` to the model to "phrase" unless the caller explicitly enables that, and then
   only the specific fields the caller approves.
3. Never require the model to hold data in context to answer — the node answers over all data.

A compliant **node** MUST:
1. Reject queries referencing fields/collections outside its Shape.
2. Return citations sufficient to verify each figure in the Answer.
3. Never require the caller to expose how the node stores or computes.

---

## 8. Versioning

`sqc` is the contract version. Clients and nodes SHOULD reject a major-version mismatch and
MAY ignore unknown optional fields within the same major version. `0.x` is a developer preview
and may change; `1.0` will be stable.
