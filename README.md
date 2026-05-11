
# Documentation
This a documentation for the project. It's a search appilication that can search through skos fields and gitlab issues.
## Functionality
The application provides an API endpoint that takes queries (as text queries) and return
a list of skos entires and/or gitlab issues that most closely match the query.
 

## Matching
Matching is based on vector semantics or literal search.
The skos fields / gitlub issues are transformed into search fields based on what is specified in [fields] and [gitlab_issues]. If semantic search is chosen, then the search fields and queries are transformed into BERT embeddings.  
Tre associated with them. hen the application finds for the input vector n (5 by default) SKOS field vectors 

## parametres for the main endpoint Get /
 1. query - required. The search request. Example:   `/?query=ontology`
 2. n - optional. number of results to be returned. Defaults to default_top_k from config.
 Example: `/?query=ontology&n=10`
 3. model - optional. SentenceTransformer model name for semantic search. Defaults to [models] default. Example: `/?query=ontology&model=msmarco-MiniLM-L-12-v3`
 4.  use_separate_synonyms - optional. Controls synonym expansion behavior for semantic search.
 5.  search_mode - Optional. Either:

  semantic
  literal

  If omitted, the app checks literal or use_literal_search. If neither is true, it uses semantic.
  Examples:
  `/?query=ontology&search_mode=semantic`
  `/?query=ontology&search_mode=literal`

6.  expand
  Optional. True  values expand configured SKOS relations. This only affects SKOS results. GitLab issue results are left unchanged. expand lets the API replace configured relation IDs with full objects. For each relation listed in [expand].relations, the response keeps the original relation field, such as broader, and adds a new field <relation>_expanded, such as
  broader_expanded, containing the selected fields from the related concepts.

7. source
  Optional. Filters results by source.
Supported values:

  skos
  gitlab_issues
  all

 If omitted, all enabled sources are searched together.
 ## Response 
 
  
  `{
    "results": [
      {
        "id": "...",
        "source": "skos",
        "_idx": 123,
        "score": 0.42,
        "search_field": "...",
        "fields": {
          "...": "..."
        }
      }
    ],
    "search_mode": "semantic",
    "source": "all"
  }`
 Fields in each result:

  1. id
  Internal ID for the indexed document.

  Examples:

  SKOS: concept URI
  GitLab: gitlab_issues:<project>:<iid>

  2. source
  Where the result came from:

  skos
  gitlab_issues

  3. _idx
  Internal index position in the combined document list.

  score
  Search score.

  score meaning depends on mode.

  - semantic: FAISS L2 distance, so lower is better
  - literal: 1.0 - similarity, so lower is also better

  4. search_field
  The exact combined text that was indexed for that document.

  Examples:

  - SKOS: combination of configured SKOS search fields
  - GitLab: combination of configured GitLab issue search_fields

  fields
  Structured return for the source.
   Examples:

  SKOS:

  `{
    "prefLabel": "Food",
    "definition": "...",
    "scopeNote": "...",
    "broader": ["..."],
    "notation": "...",
    "url": "..."
  }`

  GitLab issues:

  `{
    "project": "sfb-1475/tram",
    "iid": 42,
    "title": "Search fails for labels",
    "state": "opened",
    "labels": ["bug", "search"],
    "author": "alice",
    "created_at": "...",
    "updated_at": "...",
    "url": "..."
  }`
  Exact fields depen on what is specified in config file.

## How to run
For the GitLab token in the console run this command:
`export GITLAB_TOKEN='your_token_here'`

To run the application start the `flask_app.py` script. It allows you to send requests 
via the API endpoint. 
Before that, upload a SKOS vocabulary as a turtle file (`.ttl` file). 
You can use a command line for that (`--load <file_path>`) or upload the file to the directory 
manually (it should be named `ontology.ttl`).
 

To load gitlub issues run `python -m app.sync_gitlab_issues`









