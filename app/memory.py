import os
from pathlib import Path

from dotenv import load_dotenv
from mem0 import MemoryClient


# Project root = folder containing .env
PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")


class AgentMemory:

    def __init__(self):
        api_key = os.getenv("MEM0_API_KEY")

        if not api_key:
            raise ValueError("MEM0_API_KEY is not set")

        self.client = MemoryClient(api_key=api_key)

    def add(self, messages, user_id):
        return self.client.add(
            messages,
            user_id=user_id,
        )

    def search(self, query, user_id, limit=5):
        return self.client.search(
            query,
            filters={"user_id": user_id},
            top_k=limit
        )