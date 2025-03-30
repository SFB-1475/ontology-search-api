import faiss
import numpy as np
import torch
import os
import pandas as pd
from rdflib import Graph
from rdflib import Graph, Namespace, RDF, URIRef 
from rdflib.namespace import SKOS
from sentence_transformers import SentenceTransformer
import configparser

script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)


class Model:
  def __init__(self):
      self.model = None
      self.model_name = None
      self.empty_values = [None]
      self.ontology_data = self.load_ontology()
      self.index = None
      self.domains = None
      self.broader = None
      self.skos_fields = {}
      self.search_fields = None
  def load_model(self, model_name):
      if not self.model_name or self.model_name != model_name:
          self.model_name = model_name 
          self.model = SentenceTransformer(model_name)
          search_embds = self.model.encode(self.search_fields)
          self.index = faiss.IndexFlatL2(search_embds.shape[1])
          self.index.add(search_embds)
  def load_fields(self):
      config = configparser.ConfigParser()  
      config.read('config.ini')
      fields = dict(config.items('Fields_for_return')).values()
      if_url = dict(config.items('Search'))["return_url"]
      
      if if_url == "True":
         self.skos_fields["url"] = []
      for field in fields:
          self.skos_fields[field] = []
      
      self.skos_fields["broader_label"] = []
      for s in self.ontology_data.subjects(RDF.type, None):
          for field in fields:
              skos_value = self.ontology_data.value(s, getattr(SKOS, field))
              if field == "broader":
                 new_s = self.ontology_data.value(s, getattr(SKOS, "broader"))
                 broader_label = self.ontology_data.value(new_s, getattr(SKOS, "prefLabel"))
                 self.skos_fields["broader_label"].append(broader_label)
              #print(skos_value)
              self.skos_fields[field].append(str(skos_value))
          if if_url == "True":
              url = str(s)
              self.skos_fields["url"].append(url)

          
      
            
          
                  
              
      #self.skos_fields = {field: [str(value) for value 
                              #in self.ontology_data.objects(predicate=getattr(SKOS, field))] 
                              #for field in fields}
  
  def create_search_fields(self):
      config = configparser.ConfigParser()  
      config.read('config.ini')
      fields = dict(config.items('Fields_for_search')).values()
      search_dict = {}
      for field in fields:
          search_dict[field] = []
      for s in self.ontology_data.subjects(RDF.type, None):
          for field in fields:
              skos_value = self.ontology_data.value(s, getattr(SKOS, field))
              search_dict[field].append(str(skos_value))

              

      




      #seach_list = [[str(value) for value 
                              #in self.ontology_data.objects(predicate=getattr(SKOS, field))] 
                              #for field in fields]
       
      
      combined_list = [". ".join(items) for items in zip(*list(search_dict.values()))]
      self.search_fields = combined_list
  


  def load_ontology(self):
      try:
          graph = Graph()
          graph.parse("ontology.ttl")
          return graph
      except:
          print("Uploud your ontology file")
      

     
              
      