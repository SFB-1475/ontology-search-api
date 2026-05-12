from .base import SearchDocument


class SkosSource:
    """Convert configured SKOS ontology fields into normalized search documents."""

    source_name = "skos"

    def __init__(self, ontology):
        self.ontology = ontology

    def documents(self) -> list[SearchDocument]:
        search_dict = self.ontology.get_search_data()
        search_texts = [". ".join(items) for items in zip(*list(search_dict.values()))]
        records = self.ontology.extract_return_records()

        if len(search_texts) != len(records):
            raise ValueError(
                f"Mismatch: search_texts has {len(search_texts)} entries but records has {len(records)}."
            )

        documents = []
        for search_text, record in zip(search_texts, records):
            doc_id = record["id"]
            fields = {k: v for k, v in record.items() if k != "id"}
            documents.append(
                SearchDocument(
                    id=doc_id,
                    source=self.source_name,
                    search_text=search_text,
                    fields=fields,
                    url=fields.get("url"),
                )
            )

        return documents
