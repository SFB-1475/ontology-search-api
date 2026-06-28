import unittest
from unittest.mock import patch

import werkzeug

from app.flask_app import DEFAULT_MODEL, app


class FlaskAppValidationTests(unittest.TestCase):
    def setUp(self):
        if not hasattr(werkzeug, "__version__"):
            werkzeug.__version__ = "3"
        self.client = app.test_client()

    @patch("app.flask_app.search_function", return_value=[])
    def test_blank_query_is_rejected(self, _search_function):
        response = self.client.get("/", query_string={"query": "   "})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json(), {"error": "Query parameter must not be empty"})

    @patch("app.flask_app.search_function", return_value=[])
    def test_query_is_normalized_before_search(self, search_function):
        response = self.client.get("/", query_string={"query": "  alpha   beta  "})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(search_function.call_args.kwargs["query"], "alpha beta")

    @patch("app.flask_app.search_function", return_value=[])
    def test_query_length_limit_is_enforced(self, _search_function):
        response = self.client.get("/", query_string={"query": "a" * 257})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json(), {"error": "query must be at most 256 characters"})

    @patch("app.flask_app.search_function", return_value=[])
    def test_invalid_source_is_rejected(self, _search_function):
        response = self.client.get("/", query_string={"query": "alpha", "source": "unknown"})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json(), {"error": "source must be one of: skos, gitlab_issues, all"})

    @patch("app.flask_app.search_function", return_value=[])
    def test_invalid_expand_value_is_rejected(self, _search_function):
        response = self.client.get("/", query_string={"query": "alpha", "expand": "maybe"})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json(), {"error": "expand must be a boolean"})

    @patch("app.flask_app.search_function", return_value=[])
    def test_valid_sources_are_accepted(self, search_function):
        for source in ("skos", "gitlab_issues", "all"):
            with self.subTest(source=source):
                response = self.client.get("/", query_string={"query": "alpha", "source": source})

                self.assertEqual(response.status_code, 200)
                self.assertEqual(search_function.call_args.kwargs["source"], source)

    @patch("app.flask_app.search_function", return_value=[])
    def test_use_separate_synonyms_accepts_falsey_values(self, search_function):
        response = self.client.get("/", query_string={"query": "alpha", "use_separate_synonyms": "false"})

        self.assertEqual(response.status_code, 200)
        self.assertFalse(search_function.call_args.kwargs["use_separate_method"])

    @patch("app.flask_app.search_function", return_value=[])
    def test_invalid_use_separate_synonyms_is_rejected(self, _search_function):
        response = self.client.get("/", query_string={"query": "alpha", "use_separate_synonyms": "sometimes"})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json(), {"error": "use_separate_synonyms must be a boolean"})

    @patch("app.flask_app.search_function", return_value=[])
    def test_literal_flag_switches_search_mode(self, search_function):
        response = self.client.get("/", query_string={"query": "alpha", "literal": "yes"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["search_mode"], "literal")
        self.assertEqual(search_function.call_args.kwargs["search_mode"], "literal")

    @patch("app.flask_app.search_function", return_value=[])
    def test_invalid_literal_flag_is_rejected(self, _search_function):
        response = self.client.get("/", query_string={"query": "alpha", "literal": "sometimes"})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json(), {"error": "literal must be a boolean"})

    @patch("app.flask_app.search_function", return_value=[])
    def test_default_model_is_allowed(self, search_function):
        response = self.client.get("/", query_string={"query": "alpha", "model": DEFAULT_MODEL})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(search_function.call_args.kwargs["model_name"], DEFAULT_MODEL)

    @patch("app.flask_app.search_function", return_value=[])
    def test_non_default_model_is_rejected_when_allowlist_is_empty(self, _search_function):
        response = self.client.get("/", query_string={"query": "alpha", "model": "other-model"})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json(), {"error": "Custom models are disabled"})


if __name__ == "__main__":
    unittest.main()
