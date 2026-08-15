# Job-shop example — questions → queries

Given [`shape.json`](shape.json), here is what a model writes for common questions. Feed the
shape + a question to any model with the [prompt](../../prompts/write-query.md); it produces the
query on the right. Notice: the model needs only the field names above — never a record.

| You ask | Your model writes |
|---|---|
| *"which supplier is dragging our margins?"* | `{"op":"ask","find":"suppliers","rank":{"by":"gross_margin_pct","dir":"asc"},"return":1}` |
| *"who's our most profitable customer?"* | `{"op":"ask","find":"customers","rank":{"by":"gross_margin_pct","dir":"desc"},"return":1}` |
| *"how many contracts auto-renew in the next 90 days?"* | `{"op":"count","find":"contracts","filter":{"field":"renews_on","op":"within_days","value":90}}` |
| *"which procedures mention part HX-42?"* | `{"op":"ask","find":"documents","filter":{"field":"text","op":"contains","value":"HX-42"},"return":"all"}` |
| *"prove the certificate for lot HT-260512"* | `{"op":"prove","find":"documents","filter":{"field":"text","op":"contains","value":"HT-260512"}}` |

The node runs the query and returns a **cited answer** — for the first row, something like:

```json
{
  "answer": "Northgate Passivation — 14.0% vs 21.9% book, across 38 jobs.",
  "rows": [ { "name": "Northgate Passivation", "gross_margin_pct": 14.0, "jobs": 38 } ],
  "sources": [ { "id": "WO-100132", "note": "margin 12.4%" }, { "id": "WO-100587", "note": "margin 13.9%" } ],
  "meta": { "scanned": "9,412 records", "took_ms": 0.4 }
}
```

Run it live at **[validiti.com/ask-your-data](https://validiti.com/ask-your-data-7c3f1a2e.html)** —
copy the prompt into your own Claude/GPT and paste the query back to watch the loop close.
