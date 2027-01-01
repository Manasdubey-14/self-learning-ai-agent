def calculate(expression: str):
    """
    Safely evaluate a basic mathematical expression.
    """

    allowed_characters = "0123456789+-*/(). "

    if not all(char in allowed_characters for char in expression):
        return {
            "success": False,
            "error": "Invalid characters in expression."
        }

    try:
        result = eval(expression, {"__builtins__": {}}, {})

        return {
            "success": True,
            "expression": expression,
            "result": result
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }