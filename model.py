import faiss
import numpy as np
import torch
import os
import pandas as pd
from sentence_transformers import SentenceTransformer
script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)

class Model:
  def __init__(self):
      self.model = None
      self.model_name = None
      self.empty_values = [None]
      self.csv_data = pd.read_csv('parsed_semdom.csv', na_values = self.empty_values)
      self.index = None
      self.domains = None
      self.broader = None
  def load_model(self, model_name):
      if not self.model_name or self.model_name != model_name:
          self.csv_data= self.csv_data.where(pd.notna(self.csv_data), None)
          self.model_name = model_name 
          self.model = SentenceTransformer(model_name)
          self.domains = self.csv_data["domains"].tolist()
          self.urls = self.csv_data["skosmos_url"].tolist()
          self.broader = self.csv_data["broader_url"].tolist()
          self.broader_label = self.csv_data["broader_label"].tolist()
          

          domains_embds = self.model.encode(self.domains)
          self.index = faiss.IndexFlatL2(domains_embds.shape[1])
          self.index.add(domains_embds)
        
              
      