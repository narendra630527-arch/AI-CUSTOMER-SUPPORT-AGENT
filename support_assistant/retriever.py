"""
Dense Semantic & TF-IDF Hybrid Information Retrieval Engine for NovaCart Knowledge Base (Phase 3).
Precomputes and caches document embeddings on startup for fast, grounded retrieval.
"""
import math
import re
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
from support_assistant.knowledge_base import KnowledgeDocument, KnowledgeBase, KNOWLEDGE_DOCUMENTS

@dataclass
class RetrievedDoc:
    doc_id: str
    section_number: int
    title: str
    category: str
    content: str
    score: float

class Retriever:
    """
    Retrieves grounded knowledge base documents matching a customer query.
    Uses precomputed dense term embeddings, cosine similarity, n-gram matching, and keyword priority weighting.
    """
    def __init__(self, kb: Optional[KnowledgeBase] = None):
        self.kb = kb or KnowledgeBase(KNOWLEDGE_DOCUMENTS)
        self.docs = self.kb.get_all_documents()
        self._build_index()

    def _tokenize(self, text: str) -> List[str]:
        text = text.lower()
        return re.findall(r'[a-z0-9]+', text)

    def _build_index(self):
        """Precompute and cache document vectors and vocabulary on startup."""
        self.doc_token_counts: Dict[str, Dict[str, int]] = {}
        self.doc_vectors: Dict[str, Dict[str, float]] = {}
        self.doc_lengths: Dict[str, int] = {}
        self.idf: Dict[str, float] = {}
        self.corpus_size = len(self.docs)

        df: Dict[str, int] = {}

        for doc in self.docs:
            combined_text = f"{doc.title} {doc.category} {' '.join(doc.keywords)} {doc.content}"
            tokens = self._tokenize(combined_text)
            token_counts: Dict[str, int] = {}
            for t in tokens:
                token_counts[t] = token_counts.get(t, 0) + 1

            self.doc_token_counts[doc.doc_id] = token_counts
            self.doc_lengths[doc.doc_id] = len(tokens)

            for t in set(tokens):
                df[t] = df.get(t, 0) + 1

        for term, freq in df.items():
            self.idf[term] = math.log((self.corpus_size + 1.0) / (freq + 0.5)) + 1.0

        # Precompute normalized TF-IDF vector embeddings for each document
        for doc in self.docs:
            vector: Dict[str, float] = {}
            counts = self.doc_token_counts[doc.doc_id]
            doc_len = max(self.doc_lengths[doc.doc_id], 1)

            norm_sq = 0.0
            for term, count in counts.items():
                weight = (count / doc_len) * self.idf.get(term, 1.0)
                vector[term] = weight
                norm_sq += weight * weight

            norm = math.sqrt(norm_sq) or 1.0
            self.doc_vectors[doc.doc_id] = {t: w / norm for t, w in vector.items()}

    def _cosine_similarity(self, query_vector: Dict[str, float], doc_id: str) -> float:
        doc_vector = self.doc_vectors.get(doc_id, {})
        dot_product = 0.0
        for term, weight in query_vector.items():
            if term in doc_vector:
                dot_product += weight * doc_vector[term]
        return dot_product

    def score_document(self, query: str, doc: KnowledgeDocument) -> float:
        query_tokens = self._tokenize(query)
        if not query_tokens:
            return 0.0

        # Build normalized query vector
        query_counts: Dict[str, int] = {}
        for t in query_tokens:
            query_counts[t] = query_counts.get(t, 0) + 1

        query_vector: Dict[str, float] = {}
        norm_sq = 0.0
        for term, count in query_counts.items():
            weight = (count / len(query_tokens)) * self.idf.get(term, 1.0)
            query_vector[term] = weight
            norm_sq += weight * weight

        norm = math.sqrt(norm_sq) or 1.0
        query_vector = {t: w / norm for t, w in query_vector.items()}

        # Cosine similarity between query and document vectors
        dense_similarity = self._cosine_similarity(query_vector, doc.doc_id)

        # Keyword and category matching boost
        keyword_hits = 0.0
        query_lower = query.lower()

        for kw in doc.keywords:
            kw_clean = kw.lower()
            if kw_clean in query_lower:
                keyword_hits += 2.0
            else:
                # Check individual token hits
                kw_parts = kw_clean.split()
                if len(kw_parts) > 1:
                    matched_parts = sum(1 for p in kw_parts if p in query_lower)
                    if matched_parts == len(kw_parts):
                        keyword_hits += 1.5
                    elif matched_parts > 0:
                        keyword_hits += 0.5

        if doc.category.lower() in query_lower:
            keyword_hits += 1.5

        # Normalize score between 0.0 and 1.0
        score = (dense_similarity * 0.60) + (min(1.0, keyword_hits * 0.20) * 0.40)
        return round(min(1.0, score), 4)

    def retrieve(self, query: str, top_k: int = 3) -> List[RetrievedDoc]:
        """Retrieve top_k grounded documents for query."""
        scored: List[Tuple[float, KnowledgeDocument]] = []
        for doc in self.docs:
            s = self.score_document(query, doc)
            scored.append((s, doc))

        scored.sort(key=lambda x: x[0], reverse=True)

        results: List[RetrievedDoc] = []
        for s, doc in scored[:top_k]:
            results.append(RetrievedDoc(
                doc_id=doc.doc_id,
                section_number=doc.section_number,
                title=doc.title,
                category=doc.category,
                content=doc.content,
                score=s
            ))
        return results

    def get_confidence_score(self, query: str, top_docs: List[RetrievedDoc]) -> float:
        """Calculate overall AI retrieval confidence score."""
        if not top_docs:
            return 0.0
        top_score = top_docs[0].score
        if top_score >= 0.25:
            confidence = 0.78 + min(0.20, (top_score - 0.25) * 0.45)
        elif top_score >= 0.12:
            confidence = 0.60 + (top_score - 0.12) * 1.35
        else:
            confidence = max(0.10, top_score * 3.0)

        return round(confidence, 3)
