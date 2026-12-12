
import json
from pathlib import Path

MEMORY_FILE = Path(__file__).parent.parent / "jarvis_memory.json"


def load_memory():
    if not MEMORY_FILE.exists():
        return []

    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return []


def save_memory(memories):
    with open(MEMORY_FILE, "w", encoding="utf-8") as file:
        json.dump(memories, file, indent=4, ensure_ascii=False)


def remember(information):
    information = information.strip()

    if not information:
        return "What would you like me to remember?"

    memories = load_memory()

    if information.lower() in [item.lower() for item in memories]:
        return "I already remember that."

    memories.append(information)
    save_memory(memories)

    return "I'll remember that."


def recall():
    memories = load_memory()

    if not memories:
        return "I don't have anything saved yet."

    return "Here's what I remember: " + ". ".join(memories)


def forget(information):
    memories = load_memory()
    updated = [
        item for item in memories
        if information.lower() not in item.lower()
    ]

    if len(updated) == len(memories):
        return "I couldn't find that in my memory."

    save_memory(updated)
    return "I've removed that information from my memory."
