import faiss
import numpy as np
import torch
import os
import pandas as pd
from sentence_transformers import SentenceTransformer
from model import Model
from synonyms import Synonyms_module
from search_class import Search_class
import threading
from collections import OrderedDict


script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)
_model = Model()
_synonyms_instance = Synonyms_module()
_synonyms_instance.load_synonyms_from_csv()
_lock = threading.Lock()

_MAX_MODELS = 2


_cashed_models = OrderedDict()

# we load model and save it, if there are more than 2 models we delete the older ones
def get_cashed_model(model_name:str):
    with _lock:
        c_model = _cashed_models.get(model_name)
        if c_model is not None:
            _cashed_models.move_to_end(model_name)
            return c_model
        c_model = Search_class(_model, _synonyms_instance)
        c_model.get_model(model_name)
        _cashed_models[model_name] = c_model
        _cashed_models.move_to_end(model_name)

        while len(_cashed_models) > _MAX_MODELS:
            _, old_model = _cashed_models.popitem(last=False)
            del old_model
        return c_model




    
# Define your_search_function
def search_function(model:Search_class, query: str, n: int, use_separate_method: bool):
    
    if use_separate_method:
        result = model.seperate_synonyms_method(query, n)
    else:
        result = model.combined_synonyms_method(query, n)

    # Call the function to load resources if they haven't been loaded yet
    # QUESTION: do we need to memoize that or can we just do that whenever we initialize the flask app?
    #load_resources()

    # query, count -> results
    
    # Put your code here to process the query using the loaded resources and return the appropriate results.
    # This code will be executed for each unique query, but the loading part will be skipped for subsequent queries.

    # Postprocessing
    # results -> results

    return result




