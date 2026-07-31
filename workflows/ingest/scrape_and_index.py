from skills.crawl_web.spiders.codebase64 import Codebase64Spider
from skills.crawl_web.processor import CrawlProcessor
from rag.dedup.sha256_dedup import SHA256Dedup
from rag.chunking.semantic_chunker import SemanticChunker
from rag.qdrant_client import QdrantClient
import os

class ScrapeAndIndexPipeline:
    """
    An integrated workflow pipeline that runs web crawling spiders,
    processes raw text & frontmatter, checks for SHA256 duplicates,
    divides text via semantic chunker, and indexes the results into Qdrant.
    """
    def __init__(self, collection_name="scraped_kb"):
        self.collection_name = collection_name
        self.spider = Codebase64Spider()
        self.processor = CrawlProcessor()
        self.dedup = SHA256Dedup(registry_path="memory/scraped_dedup_registry.json")
        self.chunker = SemanticChunker()
        self.qdrant = QdrantClient()
        self.qdrant.create_collection(self.collection_name)

    def run_pipeline(self) -> dict:
        stats = {
            "scraped_articles": 0,
            "duplicates_skipped": 0,
            "indexed_chunks": 0,
            "status": "success"
        }

        # 1. Run spider to scrape articles
        articles = self.spider.scrape_articles()

        for art in articles:
            url = art["url"]
            stats["scraped_articles"] += 1

            # 2. Generate deterministic ID and check duplicates
            url_hash = self.dedup.generate_id(url)
            if self.dedup.is_duplicate(url_hash):
                stats["duplicates_skipped"] += 1
                continue

            # Register url hash
            self.dedup.register(url_hash)

            # 3. Process frontmatter and content
            raw_text = art["content"]
            frontmatter, content = self.processor.parse_frontmatter(raw_text)

            # 4. Chunk document
            chunks = self.chunker.chunk_document(content, source_name=url)

            points = []
            for idx, chunk in enumerate(chunks):
                chunk_hash = self.dedup.generate_id(f"{url}_{idx}")

                # Merge chunk's extracted metadata with frontmatter
                merged_metadata = {
                    **chunk["metadata"],
                    **frontmatter,
                    "url": url
                }

                points.append({
                    "id": hash(chunk_hash) % (10**8),
                    "payload": {
                        "content": chunk["content"],
                        **merged_metadata
                    }
                })
                stats["indexed_chunks"] += 1

            # 5. Index into vectorstore (Qdrant)
            if points:
                self.qdrant.upsert_points(self.collection_name, points)

        return stats

if __name__ == "__main__":
    pipeline = ScrapeAndIndexPipeline()
    res = pipeline.run_pipeline()
    print(f"Pipeline executed: {res}")
