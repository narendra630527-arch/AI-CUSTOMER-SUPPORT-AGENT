"""
Conversation memory manager for storing and retrieving recent conversation turns per session.
"""
from typing import List, Dict, Any, Optional

class SessionMemoryManager:
    def __init__(self, max_turns: int = 5):
        self.max_turns = max_turns
        self.sessions: Dict[str, List[Dict[str, str]]] = {}

    def add_turn(self, session_id: str, user_message: str, agent_response: str):
        """
        Appends user query and agent response pair to session history.
        """
        if session_id not in self.sessions:
            self.sessions[session_id] = []

        self.sessions[session_id].append({
            "user": user_message,
            "agent": agent_response
        })

        # Trim to keep last max_turns
        if len(self.sessions[session_id]) > self.max_turns:
            self.sessions[session_id] = self.sessions[session_id][-self.max_turns:]

    def get_formatted_history(self, session_id: str) -> str:
        """
        Returns string representation of recent turns for LLM prompt context.
        """
        turns = self.sessions.get(session_id, [])
        if not turns:
            return ""

        formatted = []
        for t in turns:
            formatted.append(f"User: {t['user']}")
            formatted.append(f"Agent: {t['agent']}")

        return "\n".join(formatted)

    def clear_session(self, session_id: str):
        if session_id in self.sessions:
            del self.sessions[session_id]
