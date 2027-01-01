
def evaluate_result(action, tool_result):
    """Evaluate tool execution and basic evidence availability."""

    if action == "answer":
        return {
            "success": True,
            "score": 1.0,
            "reason": "No tool was required by the planner."
        }

    supported_actions = {"calculator", "web_search", "pdf_document"}

    if action not in supported_actions:
        return {
            "success": False,
            "score": 0.0,
            "reason": f"Unknown action: {action}"
        }

    if not tool_result:
        return {
            "success": False,
            "score": 0.0,
            "reason": f"{action} returned no result."
        }

    if tool_result.get("success") is not True:
        return {
            "success": False,
            "score": 0.0,
            "reason": tool_result.get(
                "error",
                f"{action} execution failed."
            )
        }

    if action == "calculator":
        if "result" not in tool_result:
            return {
                "success": False,
                "score": 0.0,
                "reason": "Calculator reported success without a result."
            }

        return {
            "success": True,
            "score": 1.0,
            "reason": "Calculator returned a result."
        }

    if action == "web_search":
        results = tool_result.get("results", [])

        if not results:
            return {
                "success": True,
                "score": 0.6,
                "reason": "Search executed, but returned no results."
            }

        return {
            "success": True,
            "score": 1.0,
            "reason": f"Search returned {len(results)} result(s); answer relevance was not verified."
        }

    if action == "pdf_document":
        excerpts = tool_result.get("excerpts", [])

        if not excerpts:
            return {
                "success": True,
                "score": 0.6,
                "reason": "PDF extraction completed, but returned no excerpts."
            }

        return {
            "success": True,
            "score": 1.0,
            "reason": "PDF extraction returned excerpts; answer grounding was not independently verified."
        }
