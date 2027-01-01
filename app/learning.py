from app.local_memory import LocalMemory


def save_lesson(lesson, user_id="demo_user"):
    memory = LocalMemory()
    return memory.add(
        lesson=lesson,
        user_id=user_id
    )