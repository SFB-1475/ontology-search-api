from flask import Flask, request, jsonify
import os

from .search_module import search_function, init_search
from .database import DataStore
from .settings import get_config, get_app_settings, get_model_settings

cfg = get_config()
app_cfg = get_app_settings(cfg)
model_cfg = get_model_settings(cfg)

DEFAULT_MODEL = model_cfg["default"]
ALLOWED_MODELS = set(model_cfg["allowed"])
DEFAULT_TOP_K = app_cfg["default_top_k"]
MAX_TOP_K = app_cfg["max_top_k"]
MAX_QUERY_LENGTH = app_cfg["max_query_length"]
ALLOWED_SEARCH_MODES = {"semantic", "literal"}
ALLOWED_SOURCES = {"skos", "gitlab_issues", "all"}
TRUTHY_VALUES = {"1", "true", "yes", "y", "on"}
FALSY_VALUES = {"0", "false", "no", "n", "off"}

# Preload the default semantic model and index during app import.
# With Gunicorn's --preload this happens once in the master process instead
# of timing out on the first request inside a worker.
_ = init_search(DEFAULT_MODEL)

app = Flask(__name__)
data_store = DataStore()


def _parse_bool_arg(name, raw_value, default):
    if raw_value is None:
        return default

    value = str(raw_value).strip().lower()
    if value in TRUTHY_VALUES:
        return True
    if value in FALSY_VALUES:
        return False
    raise ValueError(f"{name} must be a boolean")


@app.route("/", methods=["GET"])
def index():
    query = request.args.get("query")
    if query is None:
        return jsonify({"error": "Query parameter is missing"}), 400
    query = " ".join(query.strip().split())
    if not query:
        return jsonify({"error": "Query parameter must not be empty"}), 400
    if len(query) > MAX_QUERY_LENGTH:
        return jsonify({"error": f"query must be at most {MAX_QUERY_LENGTH} characters"}), 400

    # n with limits from config
    try:
        n = int(request.args.get("n", DEFAULT_TOP_K))
    except ValueError:
        return jsonify({"error": "n must be an integer"}), 400
    n = max(1, min(n, MAX_TOP_K))

    # model from request or default
    model_name = request.args.get("model", DEFAULT_MODEL)
    if model_name != DEFAULT_MODEL and not ALLOWED_MODELS:
        return jsonify({"error": "Custom models are disabled"}), 400
    if ALLOWED_MODELS and model_name not in ALLOWED_MODELS:
        return jsonify({"error": "model must be one of the configured allowed models"}), 400

    # synonym method flag (same behavior as before)
    try:
        use_separate = _parse_bool_arg(
            "use_separate_synonyms",
            request.args.get("use_separate_synonyms"),
            app_cfg["default_use_separate_synonyms"],
        )
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    search_mode = request.args.get("search_mode")
    if search_mode is None:
        literal_flag = request.args.get("literal") or request.args.get("use_literal_search")
        try:
            use_literal = _parse_bool_arg("literal", literal_flag, False)
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
        search_mode = "literal" if use_literal else "semantic"
    else:
        search_mode = search_mode.strip().lower()

    if search_mode not in ALLOWED_SEARCH_MODES:
        return jsonify({"error": "search_mode must be one of: semantic, literal"}), 400

    # optional expansion flag: ?expand=true
    try:
        expand = _parse_bool_arg("expand", request.args.get("expand"), False)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    source = request.args.get("source")
    if source is not None:
        source = source.strip().lower()
        if source not in ALLOWED_SOURCES:
            return jsonify({"error": "source must be one of: skos, gitlab_issues, all"}), 400

    # call the new search_function signature (NO model arg)
    result = search_function(
        query=query,
        n=n,
        model_name=model_name,
        use_separate_method=use_separate,
        expand=expand,
        search_mode=search_mode,
        source=source,
    )

    return jsonify({"results": result, "search_mode": search_mode, "source": source or "all"})


@app.route("/store_data", methods=["POST"])
def store_data():
    data = request.json
    data_store.store_data(data)
    return jsonify({"message": "Data stored successfully"})


@app.route("/get_data", methods=["GET"])
def get_data():
    data = data_store.get_all_data()
    return jsonify({"data": data})


def run_flask_app():
    app.run(debug=_debug_enabled())


def _debug_enabled():
    return os.getenv("FLASK_DEBUG", "").strip().lower() in TRUTHY_VALUES


if __name__ == "__main__":
    app.run(
        debug=_debug_enabled(),
        host=os.getenv("FLASK_HOST", "0.0.0.0"),
        port=int(os.getenv("FLASK_PORT", "5000")),
    )
