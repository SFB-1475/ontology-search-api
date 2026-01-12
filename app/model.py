import faiss
from sentence_transformers import SentenceTransformer

from .ontology_utils import Ontology
from .settings import get_config


_CFG = get_config()
_ONT = Ontology(config=_CFG)


class Model:
    """Holds the embedding model + FAISS index + ontology-derived records."""

    def __init__(self, ontology=None, cfg=None):
        self.cfg = cfg or _CFG
        self.ontology = ontology or _ONT

        self.model = None
        self.model_name = None
        self.index = None

        # Aligned by concept index
        self.search_fields = None  # list[str]
        self.records = None        # list[dict]

    def create_search_fields(self):
        """Compute the searchable text list from [fields] search."""
        search_dict = self.ontology.get_search_data()
        self.search_fields = [". ".join(items) for items in zip(*list(search_dict.values()))]

    def load_return_records(self):
        """Compute per-concept records for [fields] return."""
        self.records = self.ontology.extract_return_records()

    def load_model(self, model_name):
        """Load SentenceTransformer and build FAISS index if model changes."""
        if self.model_name == model_name and self.model is not None and self.index is not None:
            return

        if self.search_fields is None:
            raise RuntimeError("search_fields not initialized; call create_search_fields() first")

        self.model_name = model_name
        self.model = SentenceTransformer(model_name)

        embeddings = self.model.encode(self.search_fields)
        self.index = faiss.IndexFlatL2(embeddings.shape[1])
        self.index.add(embeddings)

    def ensure_ready(self, model_name):
        """Prepare search fields, return records, and FAISS index."""
        if self.search_fields is None:
            self.create_search_fields()
        if self.records is None:
            self.load_return_records()

        self.load_model(model_name)

        if len(self.search_fields) != len(self.records):
            raise ValueError(
                f"Mismatch: search_fields has {len(self.search_fields)} entries but records has {len(self.records)}."
            )

    def record_for_index(self, idx):
        if self.records is None:
            raise RuntimeError("records not loaded")
        return self.records[idx]

    def fields_for_index(self, idx):
        rec = self.record_for_index(idx)
        return {k: v for k, v in rec.items() if k != "id"}
