import configparser
import tempfile
import unittest
from pathlib import Path

from app import settings


class SettingsTests(unittest.TestCase):
    def test_get_list_splits_csv_values(self):
        cfg = configparser.ConfigParser()
        cfg.optionxform = str
        cfg.read_dict({"section": {"items": "alpha, beta , gamma"}})

        self.assertEqual(settings.get_list("section", "items", cfg=cfg), ["alpha", "beta", "gamma"])

    def test_get_app_settings_parses_types(self):
        cfg = configparser.ConfigParser()
        cfg.optionxform = str
        cfg.read_dict(
            {
                "app": {
                    "return_url": "false",
                    "default_top_k": "7",
                    "max_top_k": "21",
                    "default_use_separate_synonyms": "true",
                    "max_query_length": "123",
                }
            }
        )

        self.assertEqual(
            settings.get_app_settings(cfg),
            {
                "return_url": False,
                "default_top_k": 7,
                "max_top_k": 21,
                "default_use_separate_synonyms": True,
                "max_query_length": 123,
            },
        )

    def test_get_model_settings_returns_empty_allowed_list(self):
        cfg = configparser.ConfigParser()
        cfg.optionxform = str
        cfg.read_dict({"models": {"default": "model-a", "allowed": ""}})

        self.assertEqual(settings.get_model_settings(cfg), {"default": "model-a", "allowed": []})

    def test_get_expand_settings_builds_relation_specs(self):
        cfg = configparser.ConfigParser()
        cfg.optionxform = str
        cfg.read_dict(
            {
                "expand": {
                    "relations": "broader, related",
                    "broader_fields": "prefLabel, definition",
                    "broader_max_items": "3",
                    "broader_max_depth": "2",
                    "related_fields": "prefLabel",
                    "related_max_items": "4",
                    "related_max_depth": "1",
                }
            }
        )

        self.assertEqual(
            settings.get_expand_settings(cfg),
            {
                "relations": ["broader", "related"],
                "specs": {
                    "broader": {"fields": ["prefLabel", "definition"], "max_items": 3, "max_depth": 2},
                    "related": {"fields": ["prefLabel"], "max_items": 4, "max_depth": 1},
                },
            },
        )

    def test_get_search_fields_requires_fields_section(self):
        cfg = configparser.ConfigParser()
        cfg.optionxform = str

        with self.assertRaisesRegex(ValueError, r"missing \[fields\] section"):
            settings.get_search_fields(cfg)

    def test_get_return_fields_requires_non_empty_value(self):
        cfg = configparser.ConfigParser()
        cfg.optionxform = str
        cfg.read_dict({"fields": {"return": ""}})

        with self.assertRaisesRegex(ValueError, r"\[fields\] return must contain at least one field"):
            settings.get_return_fields(cfg)

    def test_get_config_reads_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "config.ini"
            config_path.write_text("[app]\ndefault_top_k = 5\n", encoding="utf-8")
            original_cache = settings._CONFIG_CACHE
            try:
                settings._CONFIG_CACHE = None
                cfg = settings.get_config(config_path)
            finally:
                settings._CONFIG_CACHE = original_cache

        self.assertEqual(cfg.getint("app", "default_top_k"), 5)


if __name__ == "__main__":
    unittest.main()
