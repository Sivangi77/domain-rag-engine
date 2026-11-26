from collections import defaultdict
from typing import Dict, List


class ChatSessionStore:
    def __init__(self, max_turns: int = 10):
        self.max_turns = max_turns
        self._sessions: Dict[str, List[Dict[str, str]]] = defaultdict(list)

    def add_message(self, chat_id: str, role: str, content: str) -> None:
        self._sessions[chat_id].append({"role": role, "content": content})
        if len(self._sessions[chat_id]) > self.max_turns * 2:
            self._sessions[chat_id] = self._sessions[chat_id][-self.max_turns * 2 :]

    def get_history(self, chat_id: str) -> List[Dict[str, str]]:
        return list(self._sessions[chat_id])

    def format_history(self, chat_id: str) -> str:
        history = self.get_history(chat_id)
        return "\n".join(f"{m['role'].capitalize()}: {m['content']}" for m in history)

    def clear(self, chat_id: str) -> None:
        self._sessions.pop(chat_id, None)