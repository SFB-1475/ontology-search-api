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

    return [domains[_id] for _id in top_k[1].tolist()[0]]

# Define your_search_function
def search_function(query):
    # Call the function to load resources if they haven't been loaded yet
    # QUESTION: do we need to memoize that or can we just do that whenever we initialize the flask app?
    #load_resources()
    result = search(query, 5)
    # Put your code here to process the query using the loaded resources and return the appropriate results.
    # This code will be executed for each unique query, but the loading part will be skipped for subsequent queries.

    return result

csv_data = pd.read_csv('parsed_semdom.csv')
