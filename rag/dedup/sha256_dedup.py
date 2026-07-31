import hashlib
import json
import os

class SHA256Dedup:
    """
    Handles SHA256-based content deduplication and deterministic ID generation
    to prevent duplicate entries in vector stores and metadata databases.
    """
    def __init__(self, registry_path="memory/dedup_registry.json"):
        self.registry_path = registry_path
        self.registry = self._load_registry()

    def _load_registry(self):
        if os.path.exists(self.registry_path):
            try:
                with open(self.registry_path, "r", encoding="utf-8") as f:
                    return set(json.load(f))
            except Exception:
                return set()
        return set()

    def _save_registry(self):
        os.makedirs(os.path.dirname(self.registry_path), exist_ok=True)
        try:
            with open(self.registry_path, "w", encoding="utf-8") as f:
                json.dump(list(self.registry), f, indent=2)
        except Exception as e:
            print(f"Error saving dedup registry: {e}")

    def generate_id(self, key_string: str) -> str:
        """Generates a deterministic SHA256 hex string based on a URL, file path or text."""
        return hashlib.sha256(key_string.encode("utf-8")).hexdigest()

    def is_duplicate(self, content_hash: str) -> bool:
        """Checks if the hash is already in our registry."""
        return content_hash in self.registry

    def register(self, content_hash: str) -> bool:
        """Registers a hash if not present. Returns True if registered, False if it was a duplicate."""
        if self.is_duplicate(content_hash):
            return False
        self.registry.add(content_hash)
        self._save_registry()
        return True

    def clear(self):
        self.registry.clear()
        self._save_registry()
