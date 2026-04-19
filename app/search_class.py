class Search_class:
    def __init__(self, model, synonyms_module):
        self.model = model
        self.synonyms_module = synonyms_module

    def get_model(self, model_name):
        # Idempotent: does nothing if already loaded
        self.model.ensure_ready(model_name)

    def get_synonyms(self, word):
        return self.synonyms_module.search_synonyms(word)

    def search(self, query, k, model_name):
        self.get_model(model_name)
        query_vec = self.model.model.encode([query])
        distances, indices = self.model.index.search(query_vec, k)

        idxs = indices.tolist()[0]
        scores = distances.tolist()[0]

        results = []
        for i, idx in enumerate(idxs):
            rec = self.model.record_for_index(idx)
            results.append(
                {
                    "id": rec["id"],
                    "source": self.model.source_for_index(idx),
                    "_idx": idx,
                    "score": scores[i],
                    "search_field": self.model.search_fields[idx],
                    "fields": self.model.fields_for_index(idx),
                }
            )
        return results

    def literal_search(self, query, k):
        return self.model.lexical_search(query, k)

    def combined_synonyms_method(self, query, k, model_name):
        synonyms = self.get_synonyms(query)
        if not synonyms:
            return self.search(query, k, model_name)
        return self.search(" ".join(synonyms), k, model_name)

    def sort_results(self, dicts):
        sorted_dicts = sorted(dicts, key=lambda x: x["score"])
        combined = {}
        for d in sorted_dicts:
            cid = d["id"]
            if cid not in combined or d["score"] < combined[cid]["score"]:
                combined[cid] = d
        return list(combined.values())

    def seperate_synonyms_method(self, query, k, model_name):
        synonyms = self.get_synonyms(query)
        if not synonyms:
            return self.search(query, k, model_name)

        results = []
        for synonym in synonyms:
            results.extend(self.search(synonym, k, model_name))

        return self.sort_results(results)
