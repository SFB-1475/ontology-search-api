import faiss
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel
from sentence_transformers import SentenceTransformer

from .ontology_utils import Ontology
from .settings import get_config
from .sources import build_sources


_CFG = get_config()
_ONT = Ontology(config=_CFG)


class Model:
    """Holds the embedding model + FAISS index + source-derived documents."""

    def __init__(self, ontology=None, cfg=None, sources=None):
        self.cfg = cfg or _CFG
        self.ontology = ontology or _ONT
        self.sources = sources or build_sources(self.ontology, self.cfg)

        self.model = None
        self.model_name = None
        self.index = None
        self.lexical_vectorizer = None
        self.lexical_matrix = None
        self.normalized_search_fields = None

        # Aligned by document index
        self.documents = None      # list[SearchDocument]
        self.search_fields = None  # list[str], derived from documents

    def load_documents(self):
        """Load normalized search documents from configured sources."""
        documents = []
        for source in self.sources:
            documents.extend(source.documents())

        self.documents = documents
        self.search_fields = [doc.search_text for doc in documents]

    def create_search_fields(self):
        """Compatibility wrapper: compute searchable text from source documents."""
        if self.documents is None:
            self.load_documents()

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

    def normalize_search_text(self, text):
        return " ".join(str(text).lower().split())

    def build_lexical_index(self):
        """Build a fuzzy lexical index over configured search fields."""
        if self.search_fields is None:
            raise RuntimeError("search_fields not initialized; call create_search_fields() first")
        if self.lexical_vectorizer is not None and self.lexical_matrix is not None:
            return

        self.normalized_search_fields = [self.normalize_search_text(text) for text in self.search_fields]
        self.lexical_vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
        self.lexical_matrix = self.lexical_vectorizer.fit_transform(self.normalized_search_fields)

    def ensure_base_ready(self):
        """Prepare source documents shared by all search modes."""
        if self.documents is None or self.search_fields is None:
            self.load_documents()

        if len(self.search_fields) != len(self.documents):
            raise ValueError(
                f"Mismatch: search_fields has {len(self.search_fields)} entries but documents has {len(self.documents)}."
            )

    def ensure_ready(self, model_name):
        """Prepare search fields, return records, and FAISS index."""
        self.ensure_base_ready()
        self.load_model(model_name)

    def ensure_lexical_ready(self):
        """Prepare search fields, return records, and lexical index."""
        self.ensure_base_ready()
        self.build_lexical_index()

    def document_for_index(self, idx):
        if self.documents is None:
            raise RuntimeError("documents not loaded")
        return self.documents[idx]

    def record_for_index(self, idx):
        doc = self.document_for_index(idx)
        return {"id": doc.id, **doc.fields}

    def source_for_index(self, idx):
        return self.document_for_index(idx).source

    def fields_for_index(self, idx):
        return dict(self.document_for_index(idx).fields)

    def lexical_search(self, query, k, source=None):
        self.ensure_lexical_ready()

        query_text = self.normalize_search_text(query)
        query_vec = self.lexical_vectorizer.transform([query_text])
        similarities = linear_kernel(query_vec, self.lexical_matrix).ravel()

        ranked = similarities.argsort()[::-1]

        results = []
        for idx in ranked:
            if source and self.source_for_index(int(idx)) != source:
                continue
            similarity = float(similarities[idx])
            if similarity <= 0:
                continue
            rec = self.record_for_index(int(idx))
            results.append(
                {
                    "id": rec["id"],
                    "source": self.source_for_index(int(idx)),
                    "_idx": int(idx),
                    "score": 1.0 - similarity,
                    "search_field": self.search_fields[int(idx)],
                    "fields": self.fields_for_index(int(idx)),
                }
            )
            if len(results) >= k:
                break
        return results
