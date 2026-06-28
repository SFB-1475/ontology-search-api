import unittest
from unittest.mock import Mock, patch

from app import search_module


class SearchModuleTests(unittest.TestCase):
    def test_source_all_is_normalized_to_none_for_literal_search(self):
        service = Mock()
        service.literal_search.return_value = [{"id": "1", "source": "skos"}]

        with patch("app.search_module.get_cached_model", return_value=service):
            result = search_module.search_function(
                query="alpha",
                n=5,
                model_name="model-a",
                use_separate_method=True,
                search_mode="literal",
                source="all",
            )

        self.assertEqual(result, [{"id": "1", "source": "skos"}])
        service.literal_search.assert_called_once_with("alpha", 5, source=None)

    def test_combined_synonym_path_is_used_when_requested(self):
        service = Mock()
        service.combined_synonyms_method.return_value = [{"id": "1", "source": "skos"}]

        with patch("app.search_module.get_cached_model", return_value=service):
            result = search_module.search_function(
                query="alpha",
                n=3,
                model_name="model-a",
                use_separate_method=False,
                search_mode="semantic",
                source="skos",
            )

        self.assertEqual(result, [{"id": "1", "source": "skos"}])
        service.combined_synonyms_method.assert_called_once_with("alpha", 3, "model-a", source="skos")

    def test_separate_synonym_path_is_used_when_requested(self):
        service = Mock()
        service.seperate_synonyms_method.return_value = [{"id": "1", "source": "gitlab_issues"}]

        with patch("app.search_module.get_cached_model", return_value=service):
            result = search_module.search_function(
                query="alpha",
                n=3,
                model_name="model-a",
                use_separate_method=True,
                search_mode="semantic",
                source="gitlab_issues",
            )

        self.assertEqual(result, [{"id": "1", "source": "gitlab_issues"}])
        service.seperate_synonyms_method.assert_called_once_with(
            "alpha",
            3,
            "model-a",
            source="gitlab_issues",
        )

    def test_expand_only_applies_to_skos_results(self):
        service = Mock()
        service.combined_synonyms_method.return_value = [
            {"id": "sk1", "source": "skos"},
            {"id": "gl1", "source": "gitlab_issues"},
        ]
        expanded = [{"id": "sk1", "source": "skos", "fields": {"prefLabel": "Expanded"}}]

        with patch("app.search_module.get_cached_model", return_value=service), patch(
            "app.search_module._ONTOLOGY.expand_results",
            return_value=expanded,
        ) as expand_results:
            result = search_module.search_function(
                query="alpha",
                n=3,
                model_name="model-a",
                use_separate_method=False,
                expand=True,
                search_mode="semantic",
                source=None,
            )

        expand_results.assert_called_once_with([{"id": "sk1", "source": "skos"}])
        self.assertEqual(
            result,
            [
                {"id": "sk1", "source": "skos", "fields": {"prefLabel": "Expanded"}},
                {"id": "gl1", "source": "gitlab_issues"},
            ],
        )


if __name__ == "__main__":
    unittest.main()
