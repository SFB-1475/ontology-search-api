# Documentation
This a documentation for the project. It's a search appilication for finding a skos
entity based on maching the search query with the skos text fields. 
## Functionality
The application provides an API endpoint that takes queries (as text queries) and return
a list of skos entries that are closest matches. 

## Matching
Matching is based on vector semantics. 
The SKOS text fields and queries are transformed into BERT word embeddings. 
Then the application finds for the input vector n (5 by default) SKOS field vectors 
that are most similar to the input vector. Next to these vectors, the application returns 
the SKOS fields that are associated with them. 

## How to run
To run the application start the `flask_app.py` script. It allows you to send requests 
via the API endpoint. 
Before that, upload a SKOS vocabulary as a turtle file (`.ttl` file). 
You can use a command line for that (`--load <file_path>`) or upload the file to the directory 
manually (it should be named `ontology.ttl`).
Second, configure the settings in the config.ini file. It has the following sections:
1. Fields for return. This section is for SKOS fields that you want to be returned alongside 
vectors that were used for search.
2. Fields for search. These fields will be combined and encoded as vectors for search. 

## API
- `/` -  retrieve the list of the closest matches among your SKOS file (`GET`). 

**Parameters**: 
1) `query`: your query as a string 2) `n` - number of the closest matches returned. By default `n` = 5.
3) `model`: the name of the model used for the encoding of the strings to vectors. By default `model`=msmarco-MiniLM-L-12-v3 
4) `use_separate_synonyms`: if true then the separate synonyms method will be used if false combined synonyms method is used. 
By default, it’s true.
5) `source`: optional source filter. Use `skos`, `gitlab_issues`, or omit it to search all enabled sources.
The result is a JSON file. This is an example of it for `n`=1:
```
{“results”: {fields: {field name: value} list}, “id”:id of the search index, “score”: vector similarity score, 
“search_field”: combined SKOS fields that were encoded into a vector}
```

## GitLab issues
Configure `[gitlab_issues]` in `config.ini`, set the token environment variable configured by `token_env`, then run:

```
python -m app.sync_gitlab_issues
```

The command fetches matching issues into the local cache configured by `cache_file`. Search requests read that local cache; they do not call GitLab directly. To include cached issues in search, add `gitlab_issues` to `[sources] enabled`.









