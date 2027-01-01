
import ollama

from app.memory import AgentMemory
from app.local_memory import LocalMemory


MODEL_NAME = "qwen2.5:7b"
OLLAMA_HOST = "http://127.0.0.1:11434"
USER_ID = "demo_user"

client = ollama.Client(host=OLLAMA_HOST)


def ask_llm(user_input, memory_text):
    """Send the user's request and relevant memories to the local LLM."""

    system_prompt = """
You are a helpful AI agent with long-term memory.

You have access to memories from previous interactions with the user.

Your job is to:
1. Answer the user's current question directly.
2. Use relevant memories when they contain the answer.
3. Never ignore information explicitly present in the memories.
4. Never claim that you do not know something when the answer
   is clearly present in the memories.
5. Do not invent information.
6. Do not mention the memory system unless the user asks about it.
"""

    user_prompt = f"""
Current user request:

{user_input}

Relevant long-term memories:

{memory_text}

Use the memories above when they are relevant to the user's request.
"""

    response = client.chat(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
    )

    return response["message"]["content"]


def main():
    memory = AgentMemory()
    local_memory = LocalMemory()

    print("\n===================================")
    print("      SELF-LEARNING AI AGENT")
    print("===================================\n")

    user_input = input("You: ")

    print("\nSearching memory...")

    # Retrieve existing Mem0 memories
    memory_response = memory.search(
        user_input,
        user_id=USER_ID
    )

    memory_results = memory_response.get("results", [])

    # Retrieve locally stored memories
    local_results = local_memory.search(
        user_input,
        user_id=USER_ID
    )

    all_memories = memory_results + local_results

    print("\nRelevant memories:")

    if all_memories:
        for item in all_memories:
            print("-", item.get("memory", ""))
    else:
        print("- No relevant memories found.")

    memory_text = "\n".join(
        f"- {item.get('memory', '')}"
        for item in all_memories
        if item.get("memory")
    )

    if not memory_text:
        memory_text = "No relevant memories found."

    print("\nThinking...\n")

    response = ask_llm(
        user_input,
        memory_text
    )

    print("Agent:", response)

    # Save the interaction locally instead of using Mem0's add API.
    print("\nSaving interaction locally...")

    local_memory.add(
        lesson=f"User asked: {user_input}\nAgent responded: {response}",
        user_id=USER_ID
    )

    print("Interaction saved locally.")


if __name__ == "__main__":
    main()
