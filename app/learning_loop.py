from app.memory import AgentMemory
from app.local_memory import LocalMemory
from app.executor import execute_task
from app.evaluator import evaluate_result
from app.lesson import extract_lesson
from app.learning import save_lesson


def run_learning_loop(user_input, user_id="demo_user", document=None):
    # 1. Retrieve existing Mem0 memories
    memory = AgentMemory()
    memory_results = memory.search(
        user_input,
        user_id=user_id,
        limit=5
    )

    mem0_memories = memory_results.get("results", [])

    # 2. Retrieve newly learned local memories
    local_memory = LocalMemory()
    local_memories = local_memory.search(
        user_input,
        user_id=user_id,
        limit=5
    )

    # 3. Combine both memory sources
    all_memories = [
        item.get("memory", "")
        for item in mem0_memories + local_memories
        if item.get("memory")
    ]

    memory_text = "\n".join(
        f"- {item}" for item in all_memories
    )

    # 4. Execute task
    execution = execute_task(
        user_input=user_input,
        memory_text=memory_text,
        document=document
    )

    # 5. Evaluate execution
    evaluation = evaluate_result(
        action=execution.get("action"),
        tool_result=execution.get("tool_result")
    )

    # 6. Extract and save meaningful lessons locally
    lesson = None

    if (
        execution.get("action") != "answer"
        or evaluation.get("success") is False
    ):
        lesson = extract_lesson(
            user_input=user_input,
            action=execution.get("action"),
            tool_result=execution.get("tool_result"),
            evaluation=evaluation
        )

        if lesson:
            save_lesson(
                lesson=lesson,
                user_id=user_id
            )

    return {
        "answer": execution.get("final_answer"),
        "action": execution.get("action"),
        "tool_input": execution.get("tool_input"),
        "tool_result": execution.get("tool_result"),
        "evaluation": evaluation,
        "lesson": lesson,
        "memories_used": memory_text
    }