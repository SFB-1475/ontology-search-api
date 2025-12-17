from flask import Flask, request, jsonify
import os
# Import your search engine function here. Replace 'your_search_function' with the actual name.
from search_module import search_function, get_cashed_model
from database import DataStore

#for speed in case the model is the same as default
DEFAULT_MODEL = "msmarco-MiniLM-L-12-v3"
_ = get_cashed_model(DEFAULT_MODEL)
    
app = Flask(__name__)
data_store = DataStore()
# Define the API endpoint to handle incoming queries
@app.route('/', methods=['GET'])
def index():
    # Get the query parameter from the request
    query = request.args.get('query')
    n = int(request.args.get('n', 5))

    model_name = request.args.get('model', DEFAULT_MODEL)
    method = (request.args.get("use_separate_synonyms") != "False")

    # Check if the query is provided
    if not query:
        return jsonify({'error': 'Query parameter is missing'}), 400
    # the models are cashed up to 2 models (could be more)
    model = get_cashed_model(model_name)
    result = search_function(model, query, n, method)

    result_dict = {"results": result}
    # Return the result as JSON response
    return jsonify(result_dict)

@app.route('/store_data', methods=['POST'])
def store_data():
    data = request.json
    data_store.store_data(data)
    return jsonify({'message': 'Data stored successfully'})

@app.route('/get_data', methods=['GET'])
def get_data():
    data = data_store.get_all_data()
    return jsonify({'data': data})

def run_flask_app():
    app.run(debug=True)

if __name__ == '__main__':
    app.run(debug=True)