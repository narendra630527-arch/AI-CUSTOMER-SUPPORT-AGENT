"""
Text Chunker module for splitting documents into overlapping chunks for embedding.
"""
from typing import List, Dict, Any

class TextChunker:
    def __init__(self, chunk_size: int = 400, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk_documents(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Takes list of document objects and produces flat list of text chunks with metadata.
        """
        all_chunks = []
        for doc in documents:
            text = doc["content"]
            file_name = doc["file_name"]
            
            chunks = self.chunk_text(text)
            for idx, chunk_text in enumerate(chunks):
                all_chunks.append({
                    "chunk_id": f"{file_name}_chunk_{idx}",
                    "text": chunk_text,
                    "metadata": {
                        "source": file_name,
                        "file_path": doc["file_path"],
                        "chunk_index": idx,
                        "total_chunks": len(chunks)
                    }
                })
        return all_chunks

    def chunk_text(self, text: str) -> List[str]:
        """
        Splits a single block of text by paragraphs and sentences.
        """
        paragraphs = text.split("\n\n")
        chunks = []
        current_chunk = []
        current_len = 0

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue

            para_len = len(para)
            if current_len + para_len > self.chunk_size and current_chunk:
                chunks.append("\n\n".join(current_chunk))
                # keep overlap from previous chunk
                overlap_text = current_chunk[-1] if current_chunk else ""
                current_chunk = [overlap_text, para] if len(overlap_text) <= self.chunk_overlap else [para]
                current_len = sum(len(c) for c in current_chunk)
            else:
                current_chunk.append(para)
                current_len += para_len

        if current_chunk:
            chunks.append("\n\n".join(current_chunk))

        return chunks
