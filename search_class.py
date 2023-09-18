
class Search_class():
    def __init__(self, model, synonyms_module):
        self.model = model
        self.synonyms_module = synonyms_module
    def search(self, query, k):
        query_vector = self.model.model.encode([query])
        top_k = self.model.index.search(query_vector, k)
        ids = [_id for _id in top_k[1].tolist()[0]]
        scores = [score for score in top_k[0].tolist()[0]]
        labels = [self.model.domains[_id] for _id in ids]
        urls = [self.model.urls[_id] for _id in ids]
        broader = [self.model.broader[_id] for _id in ids]
        broader_label = [self.model.broader_label[_id] for _id in ids]
        if "universe" in query:
            print(broader)
        return [{"id": id, "label":label, "score":score, "url":url, 
                 "broader": broader, "broader_label":broader_label} for id, label, score, url, broader, broader_label in zip(ids, labels, scores, urls, 
                                                                                                                             broader, broader_label)]
    
    def get_model(self, model_name):
        self.model.load_model(model_name)
    
    def get_synonyms(self, word):
        synonyms = self.synonyms_module.search_synonyms(word)
        return synonyms
    
    def combined_synonyms_method(self, query, k):
        synonyms = self.get_synonyms(query)
        synonyms_string = " ".join(synonyms)
        results = self.search(query, k)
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