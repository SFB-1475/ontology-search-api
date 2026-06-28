# Search Engine

Flask API for searching a SKOS vocabulary and optionally cached GitLab issues.

## What It Does

- Searches SKOS concepts using semantic search with `sentence-transformers` and FAISS.
- Supports a lexical fallback mode based on TF-IDF character n-grams.
- Can combine results from local ontology data and a cached GitLab issue export.

## Repository Layout

- `app/`: application code
- `data/ontology.ttl`: bundled ontology data
- `data/synonyms.csv`: synonym list used by query expansion
- `config.ini`: runtime configuration
- `config.example.ini`: safe configuration template for new setups
- `wsgi.py`: WSGI entrypoint

Runtime artifacts such as the SQLite database and cached GitLab issues are intentionally not tracked.

## Requirements

Python 3.11+ is recommended.

Install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configuration

The app reads `config.ini` by default. Start from `config.example.ini` when setting up a new environment:

```bash
cp config.example.ini config.ini
```

The `[paths]` section controls the data file names under `data/`.

Environment variables override file locations when needed:

- `CONFIG_PATH`
- `DATA_DIR`
- `ONTOLOGY_PATH`
- `SYNONYMS_PATH`
- `DB_PATH`
- `GITLAB_ISSUES_PATH`

For GitLab issue syncing, set:

```bash
export GITLAB_TOKEN="your_token_here"
```

Model switching through the API is disabled unless `[models].allowed` contains explicit model names.

## Running The App

Development server:

```bash
python -m app.flask_app
```

Optional runtime variables:

- `FLASK_HOST` defaults to `0.0.0.0`
- `FLASK_PORT` defaults to `5000`
- `FLASK_DEBUG` is off by default; set `true` only for local debugging

WSGI entrypoint:

```bash
gunicorn wsgi:application
```

## Docker

Build the image:

```bash
docker build -t search-engine .
```

The build downloads the default sentence-transformer model into the image, so
the first build can take noticeably longer than later rebuilds.

Run the container:

```bash
docker run --rm -p 5000:5000 search-engine
```

The container preloads the default semantic model on startup. Startup still
needs to build the in-memory search index, but it should not download the model
from Hugging Face during `docker run`.

Quick smoke tests:

```bash
curl "http://localhost:5000/?query=test&search_mode=literal"
curl "http://localhost:5000/?query=test"
```

If you only want to verify that the HTTP server is up, this should return a
`400` JSON error and still confirms the app is responding:

```bash
curl "http://localhost:5000/"
```

## Loading GitLab Issues

To refresh the local GitLab issue cache:

```bash
python -m app.sync_gitlab_issues
```

This writes `data/gitlab_issues.json` unless overridden by environment variables.

## API

`GET /`

Query parameters:

- `query` required search string
- `n` optional number of results
- `model` optional sentence-transformer model name, only accepted when explicitly allowlisted
- `use_separate_synonyms` optional synonym expansion mode
- `search_mode` optional `semantic` or `literal`
- `expand` optional boolean for SKOS relation expansion
- `source` optional `skos`, `gitlab_issues`, or `all`

When `[models].allowed` is empty, requests use the configured default model and alternate `model` values are rejected.

Example:

```bash
curl "http://127.0.0.1:5000/?query=ontology&search_mode=literal&n=5"
```
