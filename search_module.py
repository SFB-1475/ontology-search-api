import faiss
import numpy as np
import torch
import os
import pandas as pd
from sentence_transformers import SentenceTransformer

# this model overall had the best performance (including semantic search)
# Define global variables to store the loaded resources
domains = None
domains_embds = None

# Function to load the transformer model and read the CSV file
def load_resources():
    global domains, domains_embds, model, index
    if domains_embds is None:
        # Code to load the transformer model here
        model = SentenceTransformer('msmarco-MiniLM-L-12-v3')

    if domains is None:
        # Code to read the CSV file here
        csv_data = pd.read_csv('parsed_semdom.csv')

        domains = csv_data["domains"].tolist()
        domains_embds=model.encode(domains)
        index = faiss.IndexFlatL2(domains_embds.shape[1])
        index.add(domains_embds)
        faiss.write_index(index, 'domains')
        index = faiss.read_index('domains')

def search(query, k):
    query_vector = model.encode([query])
    top_k = index.search(query_vector, k)

    return [domains[_id] for _id in top_k[1].tolist()[0]]

# Define your_search_function
def search_function(query):

    # Call the function to load resources if they haven't been loaded yet
    load_resources()
    result = search(query, 5)
    # Put your code here to process the query using the loaded resources and return the appropriate results.
    # This code will be executed for each unique query, but the loading part will be skipped for subsequent queries.

    return result

csv_data = pd.read_csv('parsed_semdom.csv')
