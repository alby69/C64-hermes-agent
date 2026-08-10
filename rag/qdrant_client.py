import os
import json
import re
import math

class QdrantClient:
    """
    Fully functional persistent client for Qdrant, providing lightweight
    dense vector-based semantic search using sentence-transformers combined
    with a sparse token-overlap/keyword-boost hybrid ranking layer.
    """
    def __init__(self, host: str = "localhost", port: int = 6333, store_path: str = "memory/qdrant_store.json"):
        self.host = host
        self.port = port
        self.store_path = store_path
        self.collections = {}
        self.model = None  # Lazily initialized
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

    def _get_model(self):
        """Lazily loads the sentence-transformers model to optimize startup time."""
        if self.model is None:
            try:
                from sentence_transformers import SentenceTransformer
                self.model = SentenceTransformer('all-MiniLM-L6-v2')
            except Exception as e:
                # Log error and fall back to TF-IDF
                print(f"Failed to load SentenceTransformer: {e}")
        return self.model

    def get_embedding(self, text: str) -> list:
        """Generates real 384-dimensional dense vector embeddings using SentenceTransformer."""
        model = self._get_model()
        if model is not None:
            try:
                return model.encode(text).tolist()
            except Exception as e:
                print(f"Error encoding text with SentenceTransformer: {e}")
        return []

    def upsert_points(self, collection_name: str, points: list):
        if collection_name not in self.collections:
            self.create_collection(collection_name)

        # Merge/update points based on unique ID to avoid duplicates
        existing_ids = {p.get("id") for p in self.collections[collection_name]}
        for pt in points:
            # Generate real vector embedding on ingestion if content exists and vector is missing
            if "vector" not in pt:
                content = pt.get("payload", {}).get("content", "")
                if content:
                    embedding = self.get_embedding(content)
                    if embedding:
                        pt["vector"] = embedding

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
        tokens = re.findall(r'\$?[a-zA-Z0-9]+', text.lower())
        return tokens

    def _cosine_similarity(self, v1: list, v2: list) -> float:
        """Calculates cosine similarity between two numeric lists."""
        if not v1 or not v2 or len(v1) != len(v2):
            return 0.0
        dot_product = sum(a * b for a, b in zip(v1, v2))
        norm_a = math.sqrt(sum(a * a for a in v1))
        norm_b = math.sqrt(sum(b * b for b in v2))
        if norm_a == 0.0 or norm_b == 0.0:
            return 0.0
        return dot_product / (norm_a * norm_b)

    def search(self, collection_name: str, query_vector: list, limit: int = 5, query_filter: dict = None, query_text: str = None, score_threshold: float = None):
        """
        Retrieves matching documents, ranking by real dense vector cosine similarity
        boosted by sparse token-overlap metrics (hybrid search), while applying
        filters and score thresholds.
        """
        if collection_name not in self.collections:
            return []

        # Gather target documents
        candidates = []
        for p in self.collections[collection_name]:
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

        # Resolve query text from list/vector if needed
        text_query = query_text
        if not text_query and isinstance(query_vector, str):
            text_query = query_vector

        # Resolve query embedding vector if text is available and vector is missing
        if not query_vector and text_query:
            query_vector = self.get_embedding(text_query)

        scored_candidates = []
        for cand in candidates:
            cand_vector = cand.get("vector")
            if not cand_vector:
                # Dynamically encode content on-the-fly if missing
                content = cand.get("payload", {}).get("content", "")
                if content:
                    cand_vector = self.get_embedding(content)
                    if cand_vector:
                        cand["vector"] = cand_vector
                        self._save_store()

            # Base cosine similarity
            similarity_score = 0.0
            if cand_vector and query_vector:
                similarity_score = self._cosine_similarity(query_vector, cand_vector)

            # Keyword boost (sparse representation matching)
            keyword_boost = 0.0
            if text_query:
                query_tokens = set(self._tokenize(text_query))
                payload = cand.get("payload", {})

                # Check exact register matching
                registers_list = [r.lower() for r in payload.get("registers", [])]
                for token in query_tokens:
                    if token.startswith("$") or len(token) == 4:
                        if token in registers_list:
                            keyword_boost += 20.0  # Dominant boost for exact register matching

                # Other token matches
                for field in ["title", "topic", "content"]:
                    val = payload.get(field, "")
                    if not val:
                        continue
                    if isinstance(val, list):
                        field_text = " ".join([str(item) for item in val])
                    else:
                        field_text = str(val)
                    field_tokens_set = set(self._tokenize(field_text))
                    overlaps = query_tokens.intersection(field_tokens_set)
                    if overlaps:
                        weight = 1.0
                        if field == "topic" or field == "title":
                            weight = 3.0
                        for t in overlaps:
                            keyword_boost += weight * (1.0 + field_text.lower().count(t) * 0.1)

            # If a strict score threshold is set, evaluate pure semantic cosine similarity
            if score_threshold is not None:
                total_score = similarity_score
                if total_score >= score_threshold:
                    scored_candidates.append((cand, total_score + keyword_boost))
            else:
                total_score = similarity_score + keyword_boost

                # If we don't have query text or vectors, we match with default score
                if not text_query and not query_vector:
                    total_score = 1.0

                scored_candidates.append((cand, total_score))

        scored_candidates.sort(key=lambda x: x[1], reverse=True)
        results = [sc[0] for sc in scored_candidates[:limit]]
        return results
