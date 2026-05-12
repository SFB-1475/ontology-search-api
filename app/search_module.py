import threading
from collections import OrderedDict

from .model import Model
from .ontology_utils import Ontology
from .settings import get_config
from .synonyms import Synonyms_module
from .search_class import Search_class


# Shared resources
_CFG = get_config()
_ONTOLOGY = Ontology(config=_CFG)

_SYNONYMS = Synonyms_module()
_SYNONYMS.load_synonyms_from_csv()


_LOCK = threading.Lock()
_MAX_MODELS = 2
_CACHED = OrderedDict()  # model_name -> Search_class


def get_cached_model(model_name: str):
    """LRU cache of Search_class instances keyed by model_name.

    Important: each cached entry gets its own Model instance.
    Otherwise different cached model_names would overwrite shared state.
    """
    with _LOCK:
        svc = _CACHED.get(model_name)
        if svc is not None:
            _CACHED.move_to_end(model_name)
            return svc

        m = Model(ontology=_ONTOLOGY, cfg=_CFG)
        svc = Search_class(m, _SYNONYMS)

        _CACHED[model_name] = svc
        _CACHED.move_to_end(model_name)

        while len(_CACHED) > _MAX_MODELS:
            _, old = _CACHED.popitem(last=False)
            del old

        return svc


# Backwards-compatible name (you used this earlier)
get_cashed_model = get_cached_model


def init_search(model_name: str):
    """Initialize (or fetch cached) search instance for a model name."""
    svc = get_cached_model(model_name)
    svc.get_model(model_name)
    return svc


def search_function(
    query: str,
    n: int,
    model_name: str,
    use_separate_method: bool,
    *,
    expand: bool = False,
    search_mode: str = "semantic",
    source: str | None = None,
):
    """Run a query (matches your Flask usage).

    Example:
      result = search_function(query, n, model_name, method)

    If expand=True, relation expansions configured in [expand] are applied.
    """
    svc = get_cached_model(model_name)

    if source == "all":
        source = None

    if search_mode == "literal":
        result = svc.literal_search(query, n, source=source)
    elif use_separate_method:
        result = svc.seperate_synonyms_method(query, n, model_name, source=source)
    else:
        result = svc.combined_synonyms_method(query, n, model_name, source=source)

    if expand:
        skos_results = [r for r in result if r.get("source") == "skos"]
        expanded_by_id = {r["id"]: r for r in _ONTOLOGY.expand_results(skos_results)}
        result = [expanded_by_id.get(r["id"], r) for r in result]

    return result
