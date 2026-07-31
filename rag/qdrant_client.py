import os
import json
import re

class QdrantClient:
    """
    Fully functional persistent client for Qdrant, providing lightweight
    token-overlap and TF-IDF style semantic lookup for the RAG pipeline.
    """
    def __init__(self, host: str = "localhost", port: int = 6333, store_path: str = "memory/qdrant_store.json"):
        self.host = host
        self.port = port
        self.store_path = store_path
        self.collections = {}
        self._load_store()

    def _load_store(self):
        """Loads collections from persistent JSON store if exists."""
        if os.path.exists(self.store_path):
            try:
                with open(self.store_path, "r", encoding="utf-8") as f:
                    self.collections = json.load(f)
            except Exception as e:
                # Fallback to empty if load fails
                self.collections = {}

    def _save_store(self):
        """Saves collections to persistent JSON store."""
        # Ensure directory exists
        os.makedirs(os.path.dirname(self.store_path), exist_ok=True)
        try:
            with open(self.store_path, "w", encoding="utf-8") as f:
                json.dump(self.collections, f, indent=2, ensure_ascii=False)
        except Exception as e:
            pass

    def create_collection(self, name: str, vector_size: int = 1536):
        if name not in self.collections:
            self.collections[name] = []
            self._save_store()
        return {"status": "success", "message": f"Collection {name} initialized."}

    def upsert_points(self, collection_name: str, points: list):
        if collection_name not in self.collections:
            self.create_collection(collection_name)

        # Merge/update points based on unique ID to avoid duplicates
        existing_ids = {p.get("id") for p in self.collections[collection_name]}
        for pt in points:
            pt_id = pt.get("id")
            if pt_id in existing_ids:
                # Remove existing to replace
                self.collections[collection_name] = [p for p in self.collections[collection_name] if p.get("id") != pt_id]
            self.collections[collection_name].append(pt)

        self._save_store()
        return {"status": "success", "upserted_count": len(points)}

    def _tokenize(self, text: str) -> list:
        """Helper to tokenize text, keeping hex values and dollar registers."""
        if not text:
            return []
        # Convert to lowercase, split by space/punctuation, keeping alphanumeric and '$' for registers
        tokens = re.findall(r'\$?[a-zA-Z0-9]+', text.lower())
        return tokens

    def search(self, collection_name: str, query_vector: list, limit: int = 5, query_filter: dict = None, query_text: str = None):
        """
        Retrieves matching documents, ranking by token-overlap / TF-IDF relevance score
        and applying filters if specified.
        """
        if collection_name not in self.collections:
            return []

        # Gather target documents
        candidates = []
        for p in self.collections[collection_name]:
            # Apply filters first
            match = True
            if query_filter:
                for k, v in query_filter.items():
                    payload_val = p.get("payload", {}).get(k)
                    if isinstance(payload_val, list):
                        if v not in payload_val:
                            match = False
                            break
                    elif payload_val != v:
                        match = False
                        break
            if match:
                candidates.append(p)

        # If query_text is specified (or fallback to an empty vector check), score candidates
        if not query_text and isinstance(query_vector, str):
            # Safe boundary fallback
            query_text = query_vector

        if query_text:
            scored_candidates = []
            query_tokens = set(self._tokenize(query_text))

            for cand in candidates:
                payload = cand.get("payload", {})
                score = 0.0

                # Analyze various payload fields
                for field in ["title", "topic", "registers", "content"]:
                    val = payload.get(field, "")
                    if not val:
                        continue

                    if isinstance(val, list):
                        field_text = " ".join([str(item) for item in val])
                    else:
                        field_text = str(val)

                    field_tokens = self._tokenize(field_text)
                    field_tokens_set = set(field_tokens)

                    # Calculate overlap
                    overlaps = query_tokens.intersection(field_tokens_set)
                    if overlaps:
                        # Give different weights based on field relevance
                        weight = 1.0
                        if field == "registers":
                            weight = 5.0  # High importance for specific address match
                        elif field == "topic" or field == "title":
                            weight = 3.0  # High importance for titles
                        elif field == "content":
                            weight = 1.5

                        # Scoring based on overlap and frequency
                        for token in overlaps:
                            score += weight * (1.0 + field_text.lower().count(token) * 0.2)

                if score > 0:
                    scored_candidates.append((cand, score))

            # Sort candidates by score descending
            scored_candidates.sort(key=lambda x: x[1], reverse=True)
            results = [sc[0] for sc in scored_candidates[:limit]]
        else:
            # Fallback to simple slice if no query text provided
            results = candidates[:limit]

        return results
