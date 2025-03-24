from flask import Flask, request, jsonify
import os
# Import your search engine function here. Replace 'your_search_function' with the actual name.
from search_module import search_function
from database import DataStore

    
app = Flask(__name__)
data_store = DataStore()
# Define the API endpoint to handle incoming queries
@app.route('/', methods=['GET'])
def index():
    # Get the query parameter from the request
    query = request.args.get('query')
    n = int(request.args.get('n', 5))

    model_name = request.args.get('model')
    if not model_name:
        model_name = 'msmarco-MiniLM-L-12-v3'
    # Check if the query is provided
    if not query:
        return jsonify({'error': 'Query parameter is missing'}), 400
    
    method = (request.args.get("use_separate_synonyms") != "False")

    # Call your search engine function here, passing the query as an argument
    # Replace 'your_search_function' with the actual function name and
    # 'your_search_module' with the module containing the function.
    result = search_function(query, n, model_name, method)

    # Assuming your_search_function returns a list of dictionaries with 'word' and 'id' keys.
    # Example: [{'word': 'apple', 'id': 123}, {'word': 'banana', 'id': 456}, ...]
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