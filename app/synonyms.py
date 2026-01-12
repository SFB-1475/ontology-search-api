import pandas as pd
import os 
from .paths import SYNONYMS_PATH



class Synonyms_module:
  def __init__(self):
    self.synonyms_lists = None
    
  def load_synonyms_from_csv(self):
    synonyms_lists = []
    
    # Read the CSV file into a DataFrame
    df = pd.read_csv(SYNONYMS_PATH)
    
    for index, row in df.iterrows():
        word = row['word']
        synonym = row['synonym']
        in_chain = False
        for synonyms_list in synonyms_lists:
            if word in synonyms_list:
                in_chain = True
                synonyms_list.append(synonym)
            elif synonym in synonyms_list:
                synonyms_list.append(word)
                in_chain = True
        if not in_chain:
            synonyms_list = [word, synonym]
            synonyms_lists.append(synonyms_list)
    self.synonyms_lists = synonyms_lists
    

  def search_synonyms(self, word):
    for synonyms_list in self.synonyms_lists:
        if word in synonyms_list:
            return synonyms_list
    return [word]
    





