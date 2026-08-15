"""
Audit logger for tracking each customer query, source path taken (RAG / LIVE_API / GENERAL_LLM), response, and escalation status.
"""
import os
import json
from datetime import datetime
from typing import Dict, Any, List

class QueryLogger:
    def __init__(self, log_file: str = "./query_audit_logs.json"):
        self.log_file = os.path.abspath(log_file)
        self._ensure_log_file()

    def _ensure_log_file(self):
        if not os.path.exists(self.log_file):
            with open(self.log_file, "w", encoding="utf-8") as f:
                json.dump([], f)

    def log_query(
        self,
        session_id: str,
        query: str,
        source_used: str,
        confidence_score: float,
        response: str,
        escalate: bool,
        escalation_reason: str = "",
        metadata: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Appends an audit log entry.
        """
        entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "session_id": session_id,
            "query": query,
            "source_used": source_used,
            "confidence_score": confidence_score,
            "response": response,
            "escalate": escalate,
            "escalation_reason": escalation_reason,
            "metadata": metadata or {}
        }

        try:
            logs = self.get_all_logs()
            logs.append(entry)
            with open(self.log_file, "w", encoding="utf-8") as f:
                json.dump(logs, f, indent=2)
        except Exception as e:
            print(f"Error writing audit log: {e}")

        return entry

    def get_all_logs(self) -> List[Dict[str, Any]]:
        try:
            if os.path.exists(self.log_file):
                with open(self.log_file, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception as e:
            print(f"Error reading audit logs: {e}")
        return []
