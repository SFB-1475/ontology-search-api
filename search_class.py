
class Search_class():
    def __init__(self, model, synonyms_module):
        self.model = model
        self.synonyms_module = synonyms_module
    def search(self, query, k):
        query_vector = self.model.model.encode([query])
        top_k = self.model.index.search(query_vector, k)
        ids = [_id for _id in top_k[1].tolist()[0]]
        scores = [score for score in top_k[0].tolist()[0]]
        #urls = [self.model.urls[_id] for _id in ids]
        #broader = [self.model.broader[_id] for _id in ids]
        #broader_label = [self.model.broader_label[_id] for _id in ids]


        skos_values = {field: [self.model.skos_fields[field][_id] for _id in ids] 
                       for field in self.model.skos_fields}
        seach_fields = [self.model.search_fields[_id] for _id in ids]
    # Create the output
        result = [{"id": ids[i], "score": scores[i], "search_field" : seach_fields[i],
               "fields": {field: skos_values[field][i] for field in self.model.skos_fields}}
        for i in range(len(ids))]

        return result



    # def search(self, query, k):
    #     query_vector = self.model.model.encode([query])
    #     top_k = self.model.index.search(query_vector, k)
    #     ids = [_id for _id in top_k[1].tolist()[0]]
    #     scores = [score for score in top_k[0].tolist()[0]]
    #     labels = [self.model.domains[_id] for _id in ids]
    #     urls = [self.model.urls[_id] for _id in ids]
    #     broader = [self.model.broader[_id] for _id in ids]
    #     broader_label = [self.model.broader_label[_id] for _id in ids]
    
    #     return [{"id": id, "prefLabel":label, "score":score, "uri":url,
    #              "broader": [{"uri": broader, "prefLabel": broader_label}] }
    #             for id, label, score, url, broader, broader_label
    #             in zip(ids, labels, scores, urls, broader, broader_label)]
    
    def get_model(self, model_name):
        self.model.create_search_fields()
        self.model.load_model(model_name)
        self.model.load_fields()
    
    def get_synonyms(self, word):
        synonyms = self.synonyms_module.search_synonyms(word)
        return synonyms
    
    def combined_synonyms_method(self, query, k):
        synonyms = self.get_synonyms(query)
        synonyms_string = " ".join(synonyms)
        results = self.search(synonyms_string, k)
        return results
    
    def sort_results(self, dicts):
        sorted_dicts = sorted(dicts, key=lambda x: x["score"])

        combined_dict = {}

        for d in sorted_dicts:
            id_value = d["id"]
            score_value = d["score"]

            if id_value not in combined_dict or score_value < combined_dict[id_value]["score"]:
                combined_dict[id_value] = d

        result_dicts = list(combined_dict.values())

        return result_dicts
    
    def seperate_synonyms_method(self, query, k):
        synonyms = self.get_synonyms(query)
        results = []
        for synonym in synonyms:
            result = self.search(synonym, k)
            results.extend(result)
        sorted_results = self.sort_results(results)
        return sorted_results