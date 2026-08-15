"""
Sovereign Query Contract — reference client (Python, stdlib only).

This file is glue, on purpose. It contains no data engine. It does exactly four things:

    1. describe()          fetch the node's SHAPE (field names only — never records)
    2. write_query(...)     ask YOUR model to turn a question + the shape into a query
    3. run(query)          send the query to your node, get a cited answer back
    4. ask(question, llm)  the three above, chained

The sovereignty boundary is auditable right here: the only thing ever passed to `llm`
is the shape and your question (see `write_query`). Records and the answer never go back
to the model unless YOU choose to send them. Bring any model; bring any compliant node.

MIT-licensed. See ../../SPEC.md for the contract.
"""

import json
import re
import urllib.request

SQC_VERSION = "0.1"


class SovereignQuery:
    def __init__(self, node_url, api_key=None):
        self.base = node_url.rstrip("/")
        self.key = api_key

    # --- transport (glue) -------------------------------------------------
    def _req(self, method, path, payload=None):
        headers = {"Content-Type": "application/json"}
        if self.key:
            headers["Authorization"] = "Bearer " + self.key
        data = json.dumps(payload).encode() if payload is not None else None
        req = urllib.request.Request(self.base + path, data=data, headers=headers, method=method)
        with urllib.request.urlopen(req) as r:
            return json.load(r)

    # --- 1. shape ---------------------------------------------------------
    def describe(self):
        """Return the node's SHAPE + capabilities. Field names only; no records."""
        return self._req("GET", "/describe")

    # --- 2. the model writes the query -----------------------------------
    def build_prompt(self, question, shape):
        """The exact text handed to the model. Note: it carries the SHAPE and the
        QUESTION only. There is not one record in here."""
        collections = shape.get("collections", {})
        lines = []
        for name, spec in collections.items():
            fields = spec.get("fields", {})
            rendered = ", ".join(
                "%s(%s)" % (f, t if isinstance(t, str) else t.get("type", "string"))
                for f, t in fields.items()
            )
            lines.append("  %s: %s" % (name, rendered))
        shape_block = "\n".join(lines)
        return (
            "You are writing a database query. You will NOT be given any data — only the shape below.\n\n"
            "Data shape (field names only — no records):\n" + shape_block + "\n\n"
            'Question: "' + question + '"\n\n'
            "Write ONE query as strict JSON conforming to the Sovereign Query Contract:\n"
            '  {"op": "ask", "find": <collection>, "filter": <expr or null>,'
            ' "rank": {"by": <field>, "dir": "asc"|"desc"} or null, "return": <int or "all">}\n'
            "Use only the fields above. Invent nothing. Output ONLY the JSON."
        )

    def write_query(self, question, shape, llm):
        """Call YOUR model (a `str -> str` callable) to produce a query from the shape.
        The model sees the prompt above — the shape and the question, nothing else."""
        reply = llm(self.build_prompt(question, shape))
        return self._extract_json(reply)

    @staticmethod
    def _extract_json(text):
        if isinstance(text, dict):
            return text
        m = re.search(r"\{.*\}", text, re.S)
        return json.loads(m.group(0) if m else text)

    # --- 3. the node answers ---------------------------------------------
    def run(self, query):
        """Send a query to the node; return its cited Answer. The node holds the data."""
        return self._req("POST", "/query", query)

    # --- 4. one call ------------------------------------------------------
    def ask(self, question, llm):
        shape = self.describe()
        query = self.write_query(question, shape, llm)
        return self.run(query)
