"""
RAG Engine module for similarity retrieval and threshold-based evaluation.
"""
from typing import Dict, Any, List, Tuple
from ingestion.vector_store import VectorStoreManager

class RAGEngine:
    POLICY_KEYWORDS = {
        "return", "returns", "refund", "refunds", "shipping", "ship", "delivery", "deliver",
        "overnight", "express", "international", "carrier", "tracking", "package", "packages",
        "account", "password", "security", "2fa", "authentication", "lockout", "privacy",
        "item", "items", "packaging", "receipt", "exchange", "exchanges", "policy", "policies",
        "customs", "duties", "tax", "damaged", "lost", "stolen", "missing", "cancel", "cancellation",
        "billing", "bill", "charge", "charged", "invoice", "debit", "credit", "card", "payment", "payments",
        "subscription", "renew", "renewal", "expire", "app", "crash", "screen", "load", "sync", "error", "429", "hacked", "hack"
    }

    def __init__(self, vector_store: VectorStoreManager, similarity_threshold: float = 0.50):
        self.vector_store = vector_store
        self.similarity_threshold = similarity_threshold

    def search_policy(self, query: str, top_k: int = 3) -> Tuple[bool, float, str, List[Dict[str, Any]]]:
        """
        Executes vector search.
        Returns: (is_match, top_score, formatted_context_str, matches_list)
        """
        matches = self.vector_store.query(query_text=query, top_k=top_k)
        
        if not matches:
            return False, 0.0, "", []

        top_match = matches[0]
        top_score = top_match["similarity_score"]
        
        # Verify query contains policy-related domain context
        words = set(query.lower().replace("?", "").replace("!", "").replace(".", "").split())
        has_domain_keyword = bool(words.intersection(self.POLICY_KEYWORDS))
        
        # Dynamic threshold: lower threshold if explicit policy keyword is present, higher threshold if generic
        effective_threshold = 0.25 if has_domain_keyword else 0.65
        is_match = top_score >= effective_threshold

        if not is_match:
            return False, top_score, "", matches

        context_parts = []
        for idx, m in enumerate(matches, 1):
            if m["similarity_score"] >= (self.similarity_threshold - 0.15): # include close secondary chunks
                source = m["metadata"].get("source", "Policy Doc")
                context_parts.append(f"[Document Chunk {idx} - Source: {source} (Match Score: {m['similarity_score']})]\n{m['text']}")

        context_text = "\n\n".join(context_parts)
        return is_match, top_score, context_text, matches
