import unittest
import os
from rag.dedup.sha256_dedup import SHA256Dedup
from rag.chunking.semantic_chunker import SemanticChunker
from rag.ingest.tutorial_ingest import TutorialIngestor
from mcp.pyc64_server.server import PYC64Server
from workflows.ingest.scrape_and_index import ScrapeAndIndexPipeline
from rag.qdrant_client import QdrantClient

class TestC64HermesMigration(unittest.TestCase):

    def setUp(self):
        self.temp_db_path = "memory/test_dedup_registry.json"
        if os.path.exists(self.temp_db_path):
            os.remove(self.temp_db_path)

    def tearDown(self):
        if os.path.exists(self.temp_db_path):
            os.remove(self.temp_db_path)

    def test_sha256_dedup(self):
        dedup = SHA256Dedup(registry_path=self.temp_db_path)
        content = "test content"
        hash_val = dedup.generate_id(content)

        # Initially not a duplicate
        self.assertFalse(dedup.is_duplicate(hash_val))

        # Register hash
        self.assertTrue(dedup.register(hash_val))

        # Now it is a duplicate
        self.assertTrue(dedup.is_duplicate(hash_val))

        # Registering again should return False
        self.assertFalse(dedup.register(hash_val))

    def test_semantic_chunker(self):
        chunker = SemanticChunker()
        text = """# Section 1
This is a test of VIC-II border color register $D020.
LDA #$01
STA $D020
RTS
"""
        chunks = chunker.chunk_document(text, "test_doc.md")
        self.assertEqual(len(chunks), 1)

        chunk = chunks[0]
        self.assertIn("Section 1", chunk["content"])
        self.assertEqual(chunk["metadata"]["language"], "Assembly")
        self.assertIn("VIC-II", chunk["metadata"]["chip_hardware"])
        self.assertIn("$D020", chunk["metadata"]["memory_addresses"])
        self.assertIn("LDA", chunk["metadata"]["instruction_mnemonics"])

    def test_tutorial_ingestion(self):
        # Create a tiny temporary ingestion directory
        temp_dir = "knowledge/tutorial/temp_test/"
        os.makedirs(temp_dir, exist_ok=True)
        try:
            with open(os.path.join(temp_dir, "capitolo99.md"), "w", encoding="utf-8") as f:
                f.write("""# Capitolo 99: Test
Questo è un test di ingestione con il registro $D400 (SID).
""")

            ingestor = TutorialIngestor(collection_name="temp_test_collection")
            res = ingestor.ingest_directory(temp_dir)
            self.assertEqual(res["status"], "success")
            self.assertGreaterEqual(res["scanned_files"], 1)
            self.assertGreaterEqual(res["processed_chunks"], 1)
        finally:
            if os.path.exists(os.path.join(temp_dir, "capitolo99.md")):
                os.remove(os.path.join(temp_dir, "capitolo99.md"))
            if os.path.exists(temp_dir):
                os.rmdir(temp_dir)

    def test_scrape_and_index_pipeline(self):
        pipeline = ScrapeAndIndexPipeline(collection_name="temp_scraped_test")
        res = pipeline.run_pipeline()
        self.assertEqual(res["status"], "success")
        self.assertGreater(res["scraped_articles"], 0)
        self.assertGreaterEqual(res["indexed_chunks"], 1)

    def test_pyc64_compilation_and_transpilation(self):
        server = PYC64Server()
        source = """border_color = 1
background_color = 0
print("HELLO")
"""
        # Test transpilation
        trans_res = server.call_tool("transpile_python", {"source_code": source})
        self.assertEqual(trans_res["status"], "success")
        self.assertIn("lda #1", trans_res["assembly_code"].lower())
        self.assertIn("sta $d020", trans_res["assembly_code"].lower())
        self.assertIn("lda #0", trans_res["assembly_code"].lower())
        self.assertIn("sta $d021", trans_res["assembly_code"].lower())
        self.assertIn("jsr $ffd2", trans_res["assembly_code"].lower())

        # Test compilation
        comp_res = server.call_tool("compile_python", {"source_code": source, "output_path": "temp_py_out.prg"})
        self.assertEqual(comp_res["status"], "success")
        self.assertTrue(comp_res["size"] > 0)

        if os.path.exists("temp_py_out.prg"):
            os.remove("temp_py_out.prg")

if __name__ == '__main__':
    unittest.main()
