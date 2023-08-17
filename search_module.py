import faiss
import numpy as np
import torch
import os
import pandas as pd
from sentence_transformers import SentenceTransformer

model = SentenceTransformer('msmarco-MiniLM-L-12-v3')
csv_data = pd.read_csv('parsed_semdom.csv')
# this model overall had the best performance (including semantic search)
# Define global variables to store the loaded resources
domains = csv_data["domains"].tolist()
domains_embds=model.encode(domains)
index = faiss.IndexFlatL2(domains_embds.shape[1])
index.add(domains_embds)
# QUESTION: Do we need to write to disk and reload?
faiss.write_index(index, 'domains')
index = faiss.read_index('domains')


def search(query, k):
    query_vector = model.encode([query])
    top_k = index.search(query_vector, k)
    ids = [_id for _id in top_k[1].tolist()[0]]
    scores = [score for score in top_k[0].tolist()[0]]
    labels = [domains[_id] for _id in ids]
    return [{"id": id, "label":label, "score":score} for id, label, score in zip(ids, labels, scores)]

# Define your_search_function
def search_function(query, n):
    # Preprocessing
    # query -> query

    # Call the function to load resources if they haven't been loaded yet
    # QUESTION: do we need to memoize that or can we just do that whenever we initialize the flask app?
    #load_resources()

    # query, count -> results
    result = search(query, n)
    # Put your code here to process the query using the loaded resources and return the appropriate results.
    # This code will be executed for each unique query, but the loading part will be skipped for subsequent queries.

    # Postprocessing
    # results -> results

    return result

csv_data = pd.read_csv('parsed_semdom.csv')
