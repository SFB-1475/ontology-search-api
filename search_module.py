import faiss
import numpy as np
import torch
import os
import pandas as pd
from sentence_transformers import SentenceTransformer
from model import Model

script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)
model = Model()
csv_data = pd.read_csv('parsed_semdom.csv')


#comment
def search(query, k, model_name):
    
    model.load_model(model_name)
    query_vector = model.model.encode([query])
    top_k = model.index.search(query_vector, k)
    ids = [_id for _id in top_k[1].tolist()[0]]
    scores = [score for score in top_k[0].tolist()[0]]
    labels = [model.domains[_id] for _id in ids]
    urls = [model.urls[_id] for _id in ids]
    return [{"id": id, "label":label, "score":score, "url":url} for id, label, score, url in zip(ids, labels, scores, urls)]

# Define your_search_function
def search_function(query, n, model_name):
    # Preprocessing
    # query -> query

    # Call the function to load resources if they haven't been loaded yet
    # QUESTION: do we need to memoize that or can we just do that whenever we initialize the flask app?
    #load_resources()

    # query, count -> results
    result = search(query, n, model_name)
    # Put your code here to process the query using the loaded resources and return the appropriate results.
    # This code will be executed for each unique query, but the loading part will be skipped for subsequent queries.

    # Postprocessing
    # results -> results

    return result

csv_data = pd.read_csv('parsed_semdom.csv')
