
import ollama


MODEL_NAME = "qwen2.5:7b"
OLLAMA_HOST = "http://127.0.0.1:11434"

client = ollama.Client(host=OLLAMA_HOST)


def generate_document_answer(user_input, tool_result):
    """Answer a PDF question from extracted excerpts only."""

    excerpts = _valid_document_excerpts(tool_result)

    if not excerpts:
        return "I couldn't answer from the uploaded PDF because no readable excerpts were extracted."

    source_text = "\n\n".join(
        f"[Page {excerpt['page']}]\n{excerpt['text']}"
        for excerpt in excerpts
    )

    prompt = f"""
You answer questions about an uploaded PDF.

Use ONLY the PDF excerpts below as factual support. Do not use general
knowledge, memory, or web-search information. Every factual statement must be
supported by an excerpt and cite its page as [Page N]. If the excerpts do not
contain the answer, say: "I can't answer that from the readable text extracted
from this PDF."

PDF excerpts:
{source_text}

User question:
{user_input}

Give only the answer.
"""

    response = client.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )

    answer = response["message"]["content"].strip()

    if not answer:
        return "I can't answer that from the readable text extracted from this PDF."

    pages = ", ".join(f"p. {excerpt['page']}" for excerpt in excerpts)

    return f"{answer}\n\nEvidence pages: {pages}"


def _valid_document_excerpts(tool_result):
    if not isinstance(tool_result, dict):
        return []

    excerpts = tool_result.get("excerpts")

    if not isinstance(excerpts, list):
        return []

    return [
        {"page": excerpt["page"], "text": excerpt["text"].strip()}
        for excerpt in excerpts
        if isinstance(excerpt, dict)
        and isinstance(excerpt.get("page"), int)
        and excerpt["page"] > 0
        and isinstance(excerpt.get("text"), str)
        and excerpt["text"].strip()
    ]


def generate_final_answer(user_input, tool_result=None, memory_text=""):
    if tool_result:
        context = f"""
Tool result:
{tool_result}
"""
    else:
        context = "No tool was used."

    prompt = f"""
You are the final response component of an AI agent.

Answer the user's request clearly and directly.

Relevant long-term memory:
{memory_text}

{context}

User request:
{user_input}

Rules:
- Use the tool result when one is provided.
- Use relevant memory when it is provided.
- For web-search results, use only the returned titles and snippets as factual
  support. If they are insufficient, say so instead of filling gaps.
- When using web-search results, include the most relevant source URLs in the
  answer so the user can verify the information.
- When using a PDF result, answer only from the provided excerpts. Cite page
  numbers when they are available, and say when the excerpts do not contain
  the answer.
- Do not mention internal agent components.
- Do not invent information.
- Give only the final answer.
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

    return response["message"]["content"]
