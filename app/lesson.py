
import ollama

MODEL_NAME = "qwen2.5:7b"
OLLAMA_HOST = "http://127.0.0.1:11434"

client = ollama.Client(host=OLLAMA_HOST)


def extract_lesson(
    user_input,
    action,
    tool_result,
    evaluation
):
    """Extract a conservative lesson supported by the actual execution."""

    if not tool_result:
        return (
            f"The {action} tool returned no result; "
            "check the tool output before drawing conclusions."
        )

    if tool_result.get("success") is not True:
        error = tool_result.get("error", "Unknown tool error")
        return (
            f"The {action} tool failed with an error; "
            f"inspect the error before retrying: {error}"
        )

    if action == "web_search":
        results = tool_result.get("results", [])

        if not results:
            return (
                "The web search returned no results; "
                "do not claim that the requested information was found."
            )

        return (
            "Web search returned results; check their relevance "
            "to the exact query before treating them as evidence."
        )

    if action == "pdf_document":
        excerpts = tool_result.get("excerpts", [])

        if not excerpts:
            return (
                "The PDF extraction returned no excerpts; "
                "do not answer document-specific questions without evidence."
            )

    prompt = f"""
You are a conservative learning component for an AI agent.

Extract ONE reusable lesson supported by the actual execution.
Do not invent causes, strategies, or outcomes.

User request:
{user_input}

Action actually taken:
{action}

Actual tool result:
{tool_result}

Evaluation:
{evaluation}

Rules:
- Describe only behavior or outcomes supported by the supplied data.
- For calculator success, state when calculator use is appropriate.
- For web search, distinguish successful retrieval from finding an answer.
- For PDF extraction, recommend grounding answers in extracted text.
- Never claim the user's task was completed merely because a tool ran.
- Never invent filters, causes, strategies, or facts.
- Keep the lesson to one concise sentence.
- Return only the lesson text.
"""

    response = client.chat(
        model=MODEL_NAME,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    lesson = response["message"]["content"].strip()

    if not lesson:
        return "Use the actual tool result as evidence before drawing conclusions."

    return lesson
