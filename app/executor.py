from app.agent import plan_task
from app.tools.registry import get_tool
from app.response import generate_document_answer, generate_final_answer


def execute_task(user_input: str, memory_text="", document=None):

    # 1. Document uploads are a separate, evidence-grounded flow. They must
    # not be routed through the general planner, which may select web_search.
    if document is not None:
        plan = {"action": "pdf_document", "input": user_input}
    else:
        plan = plan_task(user_input)

    action = plan.get("action")
    tool_input = plan.get("input", "")

    tool_result = None

    # 2. Execute tool if required
    if action in {"calculator", "web_search", "pdf_document"}:

        tool = get_tool(action)

        if tool is None:
            return {
                "success": False,
                "action": action,
                "tool_input": tool_input,
                "tool_result": None,
                "final_answer": f"The {action} tool is unavailable right now.",
                "error": f"{action} tool not found."
            }

        if action == "pdf_document":
            tool_result = tool(question=tool_input, document=document)
        else:
            tool_result = tool(tool_input)

        if not tool_result.get("success"):
            if action == "pdf_document":
                final_answer = (
                    "I couldn't answer from the uploaded PDF: "
                    f"{tool_result.get('error', 'No readable text was extracted.')}"
                )
            else:
                final_answer = (
                    f"I couldn't complete the {action} request. "
                    "Please try again shortly."
                )

            return {
                "success": False,
                "action": action,
                "tool_input": tool_input,
                "tool_result": tool_result,
                "final_answer": final_answer,
            }

    elif action != "answer":
        return {
            "success": False,
            "action": action,
            "tool_input": tool_input,
            "tool_result": None,
            "final_answer": "I couldn't complete that request.",
            "error": f"Unsupported action: {action}"
        }

    # 3. Generate final answer
    if action == "pdf_document":
        final_answer = generate_document_answer(
            user_input=user_input,
            tool_result=tool_result,
        )
    else:
        final_answer = generate_final_answer(
            user_input=user_input,
            tool_result=tool_result,
            memory_text=memory_text
        )

    return {
        "success": True,
        "action": action,
        "tool_input": tool_input,
        "tool_result": tool_result,
        "final_answer": final_answer
    }
