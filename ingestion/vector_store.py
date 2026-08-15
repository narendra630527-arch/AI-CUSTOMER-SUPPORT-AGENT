"""
Vector Store manager using ChromaDB for storing and retrieving policy document embeddings.
"""
import os
import math
from typing import List, Dict, Any, Optional

try:
    import chromadb
    HAS_CHROMADB = True
except ImportError:
    HAS_CHROMADB = False


class SimpleEmbeddingEngine:
    """
    Lightweight, dependency-free embedding & similarity engine fallback 
    used for fast vector calculations if external embedding APIs are offline.
    """
    @staticmethod
    def embed(text: str, dim: int = 64) -> List[float]:
        words = text.lower().replace("\n", " ").split()
        vec = [0.0] * dim
        for w in words:
            h = hash(w) % dim
            vec[h] += 1.0
        norm = math.sqrt(sum(v*v for v in vec))
        if norm > 0:
            vec = [v / norm for v in vec]
        return vec

    @staticmethod
    def cosine_similarity(v1: List[float], v2: List[float]) -> float:
        dot = sum(a * b for a, b in zip(v1, v2))
        return float(dot)


class VectorStoreManager:
    def __init__(self, db_dir: str = "./ingestion/chroma_db", collection_name: str = "policy_docs"):
        self.db_dir = os.path.abspath(db_dir)
        self.collection_name = collection_name
        self.client = None
        self.collection = None

        os.makedirs(self.db_dir, exist_ok=True)
        self._init_chroma()

    def _init_chroma(self):
        if HAS_CHROMADB:
            try:
                self.client = chromadb.PersistentClient(path=self.db_dir)
                self.collection = self.client.get_or_create_collection(name=self.collection_name)
                print(f"[OK] Initialized ChromaDB collection '{self.collection_name}' at {self.db_dir}")
            except Exception as e:
                print(f"ChromaDB initialization error: {e}. Operating in memory vector mode.")
                self.client = None
                self.collection = None
        else:
            print("ChromaDB library not available yet. Operating in fallback vector mode.")

    def add_chunks(self, chunks: List[Dict[str, Any]]) -> int:
        """
        Adds text chunks into ChromaDB vector database.
        """
        if not chunks:
            return 0

        ids = [c["chunk_id"] for c in chunks]
        documents = [c["text"] for c in chunks]
        metadatas = [c["metadata"] for c in chunks]
        embeddings = [SimpleEmbeddingEngine.embed(c["text"]) for c in chunks]

        if self.collection:
            try:
                self.collection.upsert(
                    ids=ids,
                    documents=documents,
                    metadatas=metadatas,
                    embeddings=embeddings
                )
                print(f"[OK] Successfully indexed {len(chunks)} chunks in ChromaDB!")
                return len(chunks)
            except Exception as e:
                print(f"Error adding chunks to ChromaDB: {e}")

        # In-memory storage fallback if Chroma collection is not active
        if not hasattr(self, "_memory_store"):
            self._memory_store = []
        for c, emb in zip(chunks, embeddings):
            self._memory_store.append({
                "id": c["chunk_id"],
                "text": c["text"],
                "metadata": c["metadata"],
                "embedding": emb
            })
        return len(chunks)

    def query(self, query_text: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Queries the vector database for the top_k most relevant policy document chunks.
        Returns list of matches with text, metadata, and similarity score (0.0 to 1.0).
        """
        query_emb = SimpleEmbeddingEngine.embed(query_text)

        if self.collection:
            try:
                results = self.collection.query(
                    query_embeddings=[query_emb],
                    n_results=top_k
                )

                formatted = []
                if results and results.get("documents") and results["documents"][0]:
                    docs = results["documents"][0]
                    metas = results["metadatas"][0] if results.get("metadatas") else [{}] * len(docs)
                    ids = results["ids"][0] if results.get("ids") else [""] * len(docs)
                    distances = results["distances"][0] if results.get("distances") else [0.0] * len(docs)

                    for d, m, i, dist in zip(docs, metas, ids, distances):
                        # Convert L2 distance squared ||v1 - v2||^2 = 2(1 - cosine_sim) to cosine similarity
                        similarity = max(0.0, min(1.0, 1.0 - (dist / 2.0)))
                        formatted.append({
                            "chunk_id": i,
                            "text": d,
                            "metadata": m,
                            "similarity_score": round(similarity, 4)
                        })
                return formatted
            except Exception as e:
                print(f"Error querying ChromaDB: {e}. Falling back to memory store.")

        # Fallback memory store query
        if hasattr(self, "_memory_store") and self._memory_store:
            scored = []
            for item in self._memory_store:
                score = SimpleEmbeddingEngine.cosine_similarity(query_emb, item["embedding"])
                scored.append({
                    "chunk_id": item["id"],
                    "text": item["text"],
                    "metadata": item["metadata"],
                    "similarity_score": round(score, 4)
                })
            scored.sort(key=lambda x: x["similarity_score"], reverse=True)
            return scored[:top_k]

        return []
