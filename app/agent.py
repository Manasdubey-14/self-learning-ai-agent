import json
import ollama

OLLAMA_HOST = "http://127.0.0.1:11434"
client = ollama.Client(host=OLLAMA_HOST)


MODEL_NAME = "qwen2.5:7b"
SUPPORTED_ACTIONS = {"calculator", "web_search", "pdf_document", "answer"}


def plan_task(user_input: str, has_document: bool = False):
    # A document upload is request-scoped evidence. Do not ask the general
    # planner to decide whether to ignore it or replace it with a web search.
    if has_document:
        return {"action": "pdf_document", "input": user_input.strip()}

    prompt = f"""
You are the planning component of an AI agent.

You have access to these tools:

calculator
- Use it for mathematical calculations.
- The input must be a mathematical expression.

web_search
- Use it for current, changing, or externally verifiable information.
- Use it for research, news, recent releases, live prices, events, or when the
  user asks you to search or look something up.
- The input must be a focused web-search query.

Decide whether the user's request requires a tool. Prefer web_search when the
answer may have changed since the model was trained. Do not use web_search for
ordinary explanations or mathematical calculations.

Return ONLY valid JSON.

If a calculator is needed:
{{
    "action": "calculator",
    "input": "mathematical expression"
}}

If web search is needed:
{{
    "action": "web_search",
    "input": "focused search query"
}}

If no tool is needed:
{{
    "action": "answer",
    "input": ""
}}

User request:
{user_input}
"""

    response = client.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    content = response["message"]["content"].strip()

    try:
        plan = json.loads(content)

        action = plan.get("action")

        if action not in SUPPORTED_ACTIONS:
            raise ValueError("Planner returned an unsupported action.")

        if action == "pdf_document" and not has_document:
            raise ValueError("Planner selected a document tool without a document.")

        if action != "answer" and not plan.get("input", "").strip():
            raise ValueError("Planner returned an empty tool input.")

        # The document endpoint is specifically for document-grounded requests.
        # Do not allow an uploaded document to be silently ignored.
        if has_document and action == "answer":
            return {"action": "pdf_document", "input": user_input}

        return plan

    except (json.JSONDecodeError, ValueError, AttributeError):
        return {
            "action": "pdf_document" if has_document else "answer",
            "input": user_input if has_document else ""
        }
