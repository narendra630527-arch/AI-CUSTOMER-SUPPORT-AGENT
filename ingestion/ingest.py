"""
CLI Ingestion Script: Loads policy documents from folder, chunks them, embeds them, and stores in ChromaDB.
"""
import os
import sys

# Ensure root is in sys.path
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from ingestion.document_loader import DocumentLoader
from ingestion.chunker import TextChunker
from ingestion.vector_store import VectorStoreManager

def run_ingestion(docs_dir: str = "./policy_docs", db_dir: str = "./ingestion/chroma_db"):
    print("=" * 60)
    print(" [INGESTION] STARTING DOCUMENT INGESTION PIPELINE")
    print("=" * 60)
    print(f"  * Policy Docs Directory : {os.path.abspath(docs_dir)}")
    print(f"  * Vector DB Directory    : {os.path.abspath(db_dir)}")

    loader = DocumentLoader(docs_dir)
    documents = loader.load_documents()
    print(f"\n[STEP 1] Loaded {len(documents)} document(s) from disk:")
    for doc in documents:
        print(f"  * {doc['file_name']} ({len(doc['content'])} chars)")

    if not documents:
        print("  [ERROR] No documents found to ingest!")
        return 0

    chunker = TextChunker(chunk_size=400, chunk_overlap=50)
    chunks = chunker.chunk_documents(documents)
    print(f"\n[STEP 2] Generated {len(chunks)} text chunk(s)")

    vector_store = VectorStoreManager(db_dir=db_dir)
    count = vector_store.add_chunks(chunks)

    print("\n" + "=" * 60)
    print(f" [SUCCESS] INGESTION COMPLETE! Indexed {count} chunks in ChromaDB.")
    print("=" * 60)
    return count

if __name__ == "__main__":
    run_ingestion()
