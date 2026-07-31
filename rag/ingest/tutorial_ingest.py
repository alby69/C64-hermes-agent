import os
from rag.chunking.semantic_chunker import SemanticChunker
from rag.dedup.sha256_dedup import SHA256Dedup
from rag.qdrant_client import QdrantClient

class TutorialIngestor:
    """
    Ingests tutorial files into the local RAG engine (Qdrant Client).
    Integrates SHA256 deduplication and Semantic Chunking.
    """
    def __init__(self, collection_name="tutorial_docs"):
        self.collection_name = collection_name
        self.chunker = SemanticChunker()
        self.deduplicator = SHA256Dedup(registry_path="memory/tutorial_dedup_registry.json")
        self.qdrant = QdrantClient()
        self.qdrant.create_collection(self.collection_name)

    def ingest_directory(self, dir_path: str) -> dict:
        results = {
            "scanned_files": 0,
            "processed_chunks": 0,
            "duplicates_skipped": 0,
            "status": "success"
        }

        if not os.path.exists(dir_path):
            results["status"] = "error"
            results["message"] = f"Directory {dir_path} does not exist"
            return results

        # Traverse directory recursively
        for root, _, files in os.walk(dir_path):
            for file in files:
                if file.endswith(".md") or file.endswith(".asm") or file.endswith(".bas"):
                    file_path = os.path.join(root, file)
                    results["scanned_files"] += 1

                    try:
                        with open(file_path, "r", encoding="utf-8") as f:
                            content = f.read()

                        # Check overall file deduplication
                        file_hash = self.deduplicator.generate_id(content)
                        if self.deduplicator.is_duplicate(file_hash):
                            results["duplicates_skipped"] += 1
                            continue

                        self.deduplicator.register(file_hash)

                        # Chunk document
                        source_rel_path = os.path.relpath(file_path, dir_path)
                        chunks = self.chunker.chunk_document(content, source_rel_path)

                        points = []
                        for idx, chunk in enumerate(chunks):
                            chunk_id = self.deduplicator.generate_id(f"{file_path}_{idx}")

                            # Simple embedding vector mock for local TF-IDF / Qdrant Client compatibility
                            # Our local Qdrant Client uses payload filtering and simple TF-IDF or text matching.
                            points.append({
                                "id": hash(chunk_id) % (10**8),  # Local QdrantClient expects int id or string
                                "payload": {
                                    "content": chunk["content"],
                                    **chunk["metadata"]
                                }
                            })
                            results["processed_chunks"] += 1

                        if points:
                            self.qdrant.upsert_points(self.collection_name, points)

                    except Exception as e:
                        print(f"Error ingesting file {file_path}: {e}")

        return results

if __name__ == "__main__":
    ingestor = TutorialIngestor()
    res = ingestor.ingest_directory("knowledge/tutorial/")
    print(f"Ingestion complete: {res}")
