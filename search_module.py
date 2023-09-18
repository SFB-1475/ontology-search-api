import faiss
import numpy as np
import torch
import os
import pandas as pd
from sentence_transformers import SentenceTransformer
from model import Model
from synonyms import Synonyms_module
from search_class import Search_class
script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)
model = Model()
csv_data = pd.read_csv('parsed_semdom.csv')
synonyms_instance = Synonyms_module()
synonyms_instance.load_synonyms_from_csv()


search_instance = Search_class(model, synonyms_instance)


        
        

    




# Define your_search_function
def search_function(query, n, model_name, use_separate_method):
    # Preprocessing
    # query -> query
    search_instance.get_model(model_name)

    if use_separate_method:
        result = search_instance.seperate_synonyms_method(query, n)
    else:
        result = search_instance.combined_synonyms_method(query, n)


    # Call the function to load resources if they haven't been loaded yet
    # QUESTION: do we need to memoize that or can we just do that whenever we initialize the flask app?
    #load_resources()

    # query, count -> results
    
    # Put your code here to process the query using the loaded resources and return the appropriate results.
    # This code will be executed for each unique query, but the loading part will be skipped for subsequent queries.

    # Postprocessing
    # results -> results

    return result




