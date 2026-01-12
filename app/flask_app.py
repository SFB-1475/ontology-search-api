from flask import Flask, request, jsonify

from .search_module import search_function, get_cashed_model
from .database import DataStore
from .settings import get_config, get_app_settings, get_model_settings

cfg = get_config()
app_cfg = get_app_settings(cfg)
model_cfg = get_model_settings(cfg)

DEFAULT_MODEL = model_cfg["default"]
DEFAULT_TOP_K = app_cfg["default_top_k"]
MAX_TOP_K = app_cfg["max_top_k"]

# warm up cache for default model
_ = get_cashed_model(DEFAULT_MODEL)

app = Flask(__name__)
data_store = DataStore()


@app.route("/", methods=["GET"])
def index():
    query = request.args.get("query")
    if not query:
        return jsonify({"error": "Query parameter is missing"}), 400

    # n with limits from config
    try:
        n = int(request.args.get("n", DEFAULT_TOP_K))
    except ValueError:
        return jsonify({"error": "n must be an integer"}), 400
    n = max(1, min(n, MAX_TOP_K))

    # model from request or default
    model_name = request.args.get("model", DEFAULT_MODEL)

    # synonym method flag (same behavior as before)
    use_separate = (request.args.get("use_separate_synonyms") != "False")

    # optional expansion flag: ?expand=true
    expand = request.args.get("expand", "false").lower() in ("1", "true", "yes", "y")

    # call the new search_function signature (NO model arg)
    result = search_function(
        query=query,
        n=n,
        model_name=model_name,
        use_separate_method=use_separate,
        expand=expand,
    )

    return jsonify({"results": result})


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
    app.run(debug=True)


if __name__ == "__main__":
    app.run(debug=True)
