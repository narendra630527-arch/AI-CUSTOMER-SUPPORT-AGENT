"""
In-Memory Storage for Phase 1 Backend API.
Stores tickets in a dictionary keyed by ticket_id.
"""
from typing import Dict, Any

# In-memory ticket storage keyed by ticket_id
TICKETS_DB: Dict[str, Dict[str, Any]] = {}
