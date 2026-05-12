import os
import argparse
import sys
import configparser
from rdflib import Graph, Namespace, RDF, URIRef, Literal 
from rdflib.namespace import SKOS



script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)



def create_parser():
    parser = argparse.ArgumentParser(description="A search tool for mapping ontologies")
    parser.add_argument("-l", "--load", help="Load data from turtle file")
    parser.add_argument("-a", "--add", help="Add a new skos field to be returned")
    parser.add_argument("-r", "--remove", help="Prevent a skos field from being returned")






    return parser


def load_data(file_path):
    if os.path.isfile(file_path):
        graph = Graph()
        graph.parse(file_path)
        #graph = normalize(graph)
        graph.serialize(destination="ontology.ttl")
        print(f"Data from {file_path} has been uploaded and saved.")
        
    else:
        print(f"File {file_path} does not exist.")  

def normalize(Graph):
    skos = Namespace("http://www.w3.org/2004/02/skos/core#")
    skos_properties = get_skos_properties(Graph)
    print(skos_properties)
    for concept in Graph.subjects(RDF.type, SKOS.Concept):

        for prop in skos_properties:

            if not (concept, prop, None) in Graph:
                Graph.add((concept, prop, Literal("xxxx")))
    return Graph
def get_skos_properties(Graph):
    skos = Namespace("http://www.w3.org/2004/02/skos/core#")
    skos_properties = set()

    for s, p, o in Graph:
        if str(p).startswith(str(skos)):

            skos_properties.add(p)
    return skos_properties

def main():
    config = configparser.ConfigParser()  
    config.read('config.ini')
    parser = create_parser()
    args = parser.parse_args()
    if args.load:
            load_data(args.load)
    elif args.add:
        if config.has_section("Fields_for_return"):
             config['Fields_for_return'][args.add] = args.add
        else:
            config['Fields_for_return'] = {}
            config['Fields_for_return'][args.add] = args.add
    elif args.remove:
        config['Fields_for_return'][args.remove] = "False"
        
    with open('config.ini', 'w') as configfile:
        config.write(configfile)

       
            
        
    

if __name__ == "__main__":
    main()

    