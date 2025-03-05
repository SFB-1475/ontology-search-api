import requests
import pandas as pd
class Request_module:
    def __init__(self):
        self.url = "http://127.0.0.1:5000/"
        self.models = ["msmarco-MiniLM-L-12-v3"]
        self.queries = []
        self.model_results = {}
        self.df = pd.read_csv("parsed_semdom.csv")
        self.values = []
    def send_quries(self):
        for model in self.models:
            for query in self.queries:
                result_parent = self.send_request(query, model)[0]["uri"]
                for child_query in self.queries[query]:
                    results_child = self.send_request(child_query, model)
                    n2 = 0
                    for n, result_child in enumerate(results_child):
                        if self.find_parent(result_child['uri'], result_parent):
                            n2 = 1 / (n + 1)
                            break
                    self.values.append(n2)

                    #print(self.find_parent(results_child, result_parent))
                

    
    def send_request(self, query, model):
        params = {'query':query, 'model':model}

        # Send the GET request
        response = requests.get(self.url, params=params)

        # Check the response
        if response.status_code == 200:
            print("!!")
        # Print the response content (this will be the JSON response from your API)
            results = response.json()['results']
            return results
    def find_parent(self, concept, parent):
        if concept == parent:
            print("!!!!!!!")
            return True
            
        parent_row = self.df.loc[self.df['skosmos_url'] == concept]
        if not parent_row['broader_url'].values:
             return False
        parent_url = parent_row['broader_url'].values[0]
        if parent_url == parent:
            return True
        else:
            return self.find_parent(parent_url, parent)
            
        return False
            



    
    
        
    