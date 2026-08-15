"""
Example: ask a sovereign node a plain-English question.

You supply the model. This example shows the shape of an `llm` callable — wire it to
whichever model you use (Claude, GPT, Gemini, or a local one). SQC never calls a model
for you and never holds your key.
"""

from sovereign_query import SovereignQuery


def my_llm(prompt: str) -> str:
    """Return the model's reply to `prompt` (which will be a JSON query).

    Wire this to your own model. For example, with the Anthropic SDK:

        from anthropic import Anthropic
        client = Anthropic()  # your key, your account
        def my_llm(prompt):
            msg = client.messages.create(
                model="claude-sonnet-5",
                max_tokens=256,
                messages=[{"role": "user", "content": prompt}],
            )
            return msg.content[0].text

    The prompt handed to your model contains only the data's SHAPE and the question —
    never a record. Verify that yourself in sovereign_query.build_prompt().
    """
    raise NotImplementedError("Wire my_llm to your own model.")


if __name__ == "__main__":
    sq = SovereignQuery(node_url="https://demo-node.validiti.com", api_key="demo")

    answer = sq.ask("which supplier is dragging our margins?", llm=my_llm)

    print(answer["answer"])                 # computed on the node
    for s in answer.get("sources", []):     # every figure tied to a record
        print("  •", s["id"], "—", s.get("note", ""))
    print(answer.get("meta", {}))
