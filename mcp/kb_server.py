import json
import os
import re
import hashlib
from rag.qdrant_client import QdrantClient

class C64KBServer:
    def __init__(self):
        self.name = "c64_kb"
        self.client = QdrantClient()
        self.collection_name = "reference_docs"
        self.client.create_collection(self.collection_name)

    def get_tools(self):
        return [
            {
                "name": "search",
                "description": "Queries historical reference material vectors in Qdrant.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string"},
                        "filters": {"type": "object"}
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "index_document",
                "description": "Indexes a document into Qdrant/SQLite storage.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "document_path": {"type": "string"},
                        "metadata": {"type": "object"}
                    },
                    "required": ["document_path"]
                }
            },
            {
                "name": "get_document",
                "description": "Gets an indexed document details.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "doc_id": {"type": "string"}
                    },
                    "required": ["doc_id"]
                }
            },
            {
                "name": "get_graph",
                "description": "Returns node relationships from knowledge_graph.json.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "topic": {"type": "string"}
                    },
                    "required": ["topic"]
                }
            },
            {
                "name": "sync",
                "description": "Forces RAG indices synchronization.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "source": {"type": "string"}
                    },
                    "required": ["source"]
                }
            }
        ]

    def _parse_and_extract_chunks(self, document_path, metadata=None):
        """
        Parses a markdown document into chunks grouped by headers and extracts C64-specific registers.
        """
        chunks = []
        if not os.path.exists(document_path):
            return chunks

        try:
            with open(document_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Identify category based on path or file
            path_parts = os.path.normpath(document_path).split(os.sep)
            category = path_parts[-2] if len(path_parts) > 1 else "general"

            # Parse markdown sections by headers (#, ##, ###)
            sections = re.split(r'\n(?=#+ )', content)

            for index, section in enumerate(sections):
                section = section.strip()
                if not section:
                    continue

                # Extract title
                header_match = re.match(r'^(#+)\s+(.*)', section)
                title = header_match.group(2).split('\n')[0].strip() if header_match else f"Section {index}"

                # Extract clean body text
                body = section
                if header_match:
                    body = section[header_match.end():].strip()

                # Find hex memory registers (e.g. $D020, $FFD2, $C000)
                registers = list(set(re.findall(r'\$[0-9a-fA-F]{4}', section)))

                # Generate determinisic ID from section content hash
                content_hash = hashlib.sha256(section.encode('utf-8')).hexdigest()[:16]
                pt_id = f"{category}_{content_hash}"

                payload = {
                    "source": document_path,
                    "title": title,
                    "content": body,
                    "topic": category,
                    "registers": registers
                }

                if metadata:
                    payload.update(metadata)

                chunks.append({
                    "id": pt_id,
                    "payload": payload
                })

        except Exception as e:
            # Silent recovery or logging in stderr
            import sys
            sys.stderr.write(f"Error parsing document {document_path}: {e}\n")

        return chunks

    def call_tool(self, name, params):
        if name == "search":
            query = params.get("query", "")
            filters = params.get("filters")

            # Retrieve search results using our TF-IDF styled search engine
            matches = self.client.search(
                collection_name=self.collection_name,
                query_vector=[],
                limit=5,
                query_filter=filters,
                query_text=query
            )
            return {"status": "success", "results": matches}

        elif name == "index_document":
            document_path = params.get("document_path")
            metadata = params.get("metadata") or {}

            if not os.path.exists(document_path):
                return {"status": "error", "message": f"Document not found at path: {document_path}"}

            chunks = self._parse_and_extract_chunks(document_path, metadata)
            if not chunks:
                return {"status": "success", "message": "No indexable content found.", "indexed": False}

            self.client.upsert_points(self.collection_name, chunks)
            return {"status": "success", "indexed": True, "chunks_count": len(chunks), "doc_id": document_path}

        elif name == "get_document":
            doc_id = params.get("doc_id")
            # Find the point with matching ID or matching source file path in payload
            all_points = self.client.collections.get(self.collection_name, [])
            match = None
            for p in all_points:
                if p.get("id") == doc_id or p.get("payload", {}).get("source") == doc_id:
                    match = p
                    break

            if match:
                return {"status": "success", "id": match.get("id"), "payload": match.get("payload")}
            return {"status": "error", "message": f"Document with ID/path '{doc_id}' not found."}

        elif name == "get_graph":
            topic = params.get("topic", "").lower()

            # Build C64 concept relations graph
            all_nodes = [
                {"id": "c64", "label": "Commodore 64", "group": "system"},
                {"id": "cpu", "label": "MOS 6510 CPU", "group": "hardware"},
                {"id": "vicii", "label": "VIC-II Video", "group": "hardware"},
                {"id": "sid", "label": "SID Audio", "group": "hardware"},
                {"id": "cia", "label": "CIA I/O", "group": "hardware"},
                {"id": "kernal", "label": "KERNAL ROM", "group": "system"},
                {"id": "basic", "label": "BASIC V2 ROM", "group": "system"},
                {"id": "border_color", "label": "Border Color ($D020)", "group": "register"},
                {"id": "background_color", "label": "Background Color ($D021)", "group": "register"},
                {"id": "sprites", "label": "Sprite Controls ($D015)", "group": "register"},
                {"id": "sound_env", "label": "Envelope controls ($D400)", "group": "register"},
                {"id": "joystick", "label": "Joystick ports ($DC00)", "group": "register"},
                {"id": "chrout", "label": "CHROUT ($FFD2)", "group": "routine"},
                {"id": "getin", "label": "GETIN ($FFE4)", "group": "routine"},
                {"id": "plot", "label": "PLOT ($FFF0)", "group": "routine"}
            ]

            all_edges = [
                {"source": "c64", "target": "cpu", "type": "contains"},
                {"source": "c64", "target": "vicii", "type": "contains"},
                {"source": "c64", "target": "sid", "type": "contains"},
                {"source": "c64", "target": "cia", "type": "contains"},
                {"source": "c64", "target": "kernal", "type": "contains"},
                {"source": "c64", "target": "basic", "type": "contains"},
                {"source": "cpu", "target": "kernal", "type": "executes"},
                {"source": "vicii", "target": "border_color", "type": "maps"},
                {"source": "vicii", "target": "background_color", "type": "maps"},
                {"source": "vicii", "target": "sprites", "type": "maps"},
                {"source": "sid", "target": "sound_env", "type": "maps"},
                {"source": "cia", "target": "joystick", "type": "maps"},
                {"source": "kernal", "target": "chrout", "type": "exports"},
                {"source": "kernal", "target": "getin", "type": "exports"},
                {"source": "kernal", "target": "plot", "type": "exports"}
            ]

            # Optional filtering based on topic
            if topic:
                filtered_nodes = [n for n in all_nodes if topic in n["id"] or topic in n["label"].lower() or topic in n["group"]]
                node_ids = {n["id"] for n in filtered_nodes}
                # Also include direct neighbors
                for edge in all_edges:
                    if edge["source"] in node_ids:
                        node_ids.add(edge["target"])
                    elif edge["target"] in node_ids:
                        node_ids.add(edge["source"])

                filtered_nodes = [n for n in all_nodes if n["id"] in node_ids]
                filtered_edges = [e for e in all_edges if e["source"] in node_ids and e["target"] in node_ids]
                return {"status": "success", "nodes": filtered_nodes, "edges": filtered_edges}

            return {"status": "success", "nodes": all_nodes, "edges": all_edges}

        elif name == "sync":
            source_dir = params.get("source") or "knowledge"
            if not os.path.exists(source_dir):
                return {"status": "error", "message": f"Source directory '{source_dir}' does not exist."}

            indexed_files = []
            # Walk knowledge directory subfolders recursively
            for root, dirs, files in os.walk(source_dir):
                for file in files:
                    if file.endswith(".md") or file.endswith(".json"):
                        file_path = os.path.join(root, file)
                        # We skip standard readme to focus on reference manuals
                        if file == "README.md":
                            continue

                        index_res = self.call_tool("index_document", {"document_path": file_path})
                        if index_res.get("status") == "success" and index_res.get("indexed"):
                            indexed_files.append(file_path)

            return {
                "status": "success",
                "synced": True,
                "indexed_files_count": len(indexed_files),
                "indexed_files": indexed_files
            }

        else:
            return {"status": "error", "message": f"Unknown tool: {name}"}
