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





