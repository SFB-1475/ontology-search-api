# ontology_utils.py
from pathlib import Path

from rdflib import Graph, Namespace, RDF, Literal
from rdflib.namespace import SKOS

from .paths import ONTOLOGY_PATH
from .settings import (
    get_config,
    get_app_settings,
    get_search_fields,
    get_return_fields,
    get_fallbacks,
    get_expand_settings,
)


class Ontology:
    def __init__(self, ontology_path=ONTOLOGY_PATH, config=None):
        self.path = Path(ontology_path)
        self.config = config or get_config()
        self.ontology = self.load_ontology()

    # ---------- config access (delegates to settings.py) ----------

    def get_app_settings(self):
        return get_app_settings(self.config)

    def get_search_fields(self):
        return get_search_fields(self.config)

    def get_return_fields(self):
        return get_return_fields(self.config)

    def get_fallbacks(self):
        return get_fallbacks(self.config)

    def get_expand_settings(self):
        return get_expand_settings(self.config)

    # ---------- ontology loading ----------

    def load_ontology(self):
        if not self.path.exists():
            raise FileNotFoundError(f"Ontology file not found at: {self.path}")

        graph = Graph()
        try:
            graph.parse(self.path)  # or graph.parse(self.path, format="turtle")
        except Exception as e:
            raise ValueError(f"Failed to parse ontology at {self.path}: {e}") from e

        return graph

    # ---------- helpers ----------

    def get_search_data(self):
        """Return a dict {field_name: [values...]} for configured search fields."""
        search_fields = self.get_search_fields()
        search_dict = {field: [] for field in search_fields}

        for s in self.ontology.subjects(RDF.type, SKOS.Concept):
            for field in search_fields:
                pred = getattr(SKOS, field, None)
                if pred is None:
                    search_dict[field].append("")
                    continue
                skos_value = self.ontology.value(s, pred)
                search_dict[field].append("" if skos_value is None else str(skos_value))

        return search_dict

    def get_skos_properties(self, graph):
        skos_ns = Namespace("http://www.w3.org/2004/02/skos/core#")
        props = set()
        for _, p, _ in graph:
            if str(p).startswith(str(skos_ns)):
                props.add(p)
        return props

    def normalize(self, graph, fill_value=""):
        """Optional. Usually better to handle missing fields via fallbacks."""
        skos_properties = self.get_skos_properties(graph)

        for concept in graph.subjects(RDF.type, SKOS.Concept):
            for prop in skos_properties:
                if (concept, prop, None) not in graph:
                    graph.add((concept, prop, Literal(fill_value)))

        return graph

    # ---------- extraction for indexing/return ----------

    def extract_return_records(self):
        """Extract per-concept dicts for configured return fields.

        - Applies [fallbacks] for missing values.
        - Adds url if [app] return_url is true.
        - Fields listed in [expand] relations are ALWAYS lists (even if only one value).
        """
        return_fields = self.get_return_fields()
        fallbacks = self.get_fallbacks()
        app_cfg = self.get_app_settings()
        return_url = bool(app_cfg.get("return_url", False))

        expand_cfg = self.get_expand_settings()
        expand_relations = expand_cfg.get("relations", [])

        records = []
        for s in self.ontology.subjects(RDF.type, SKOS.Concept):
            rec = {"id": str(s)}

            for field in return_fields:
                pred = getattr(SKOS, field, None)

                if pred is None:
                    rec[field] = fallbacks.get(field, [] if field in expand_relations else "")
                    continue

                values = [str(o) for o in self.ontology.objects(s, pred)]

                if not values:
                    rec[field] = fallbacks.get(field, [] if field in expand_relations else "")
                else:
                    if field in expand_relations:
                        rec[field] = values
                    else:
                        rec[field] = values[0] if len(values) == 1 else values

            if return_url:
                rec["url"] = str(s)

            records.append(rec)

        return records

    # ---------- expansion (post-processing) ----------

    def _extract_node_fields(self, node_uri, fields, fallbacks):
        """Extract configured fields for a referenced concept node."""
        out = {"id": str(node_uri)}

        for f in fields:
            if f == "url":
                out["url"] = str(node_uri)
                continue

            pred = getattr(SKOS, f, None)
            if pred is None:
                out[f] = fallbacks.get(f, "")
                continue

            vals = [str(o) for o in self.ontology.objects(node_uri, pred)]
            if not vals:
                out[f] = fallbacks.get(f, "")
            elif len(vals) == 1:
                out[f] = vals[0]
            else:
                out[f] = vals

        return out

    def expand_result(self, result_dict):
        """Expand relations for a single result.

        Supports two result shapes:
          1) relation fields at top-level
          2) relation fields nested under result_dict['fields'] (your API)

        Expanded data is attached as <rel>_expanded.
        """
        from rdflib import URIRef  # local import

        expand_cfg = self.get_expand_settings()
        relations = expand_cfg.get("relations", [])
        specs = expand_cfg.get("specs", {})
        if not relations:
            return result_dict

        fallbacks = self.get_fallbacks()
        out = dict(result_dict)

        target = out
        if isinstance(out.get("fields"), dict):
            target = dict(out["fields"])  # copy
            out["fields"] = target

        for rel in relations:
            spec = specs.get(rel, {})
            fields = spec.get("fields", [])
            max_items = int(spec.get("max_items", 5))
            max_depth = int(spec.get("max_depth", 1))

            ids = target.get(rel, [])
            if ids is None:
                ids = []
            if not isinstance(ids, list):
                ids = [ids]

            if max_items <= 0 or not ids:
                target[f"{rel}_expanded"] = []
                continue

            rel_pred = getattr(SKOS, rel, None)

            expanded = []
            seen = set()
            frontier = []

            for x in ids:
                try:
                    u = URIRef(str(x))
                except Exception:
                    continue
                k = str(u)
                if k not in seen:
                    frontier.append(u)

            depth = 0
            while frontier and depth < max_depth and len(expanded) < max_items:
                next_frontier = []
                for u in frontier:
                    k = str(u)
                    if k in seen:
                        continue
                    seen.add(k)

                    expanded.append(self._extract_node_fields(u, fields, fallbacks))
                    if len(expanded) >= max_items:
                        break

                    if rel_pred is not None and depth + 1 < max_depth:
                        for nxt in self.ontology.objects(u, rel_pred):
                            try:
                                nu = URIRef(str(nxt))
                            except Exception:
                                continue
                            nk = str(nu)
                            if nk not in seen:
                                next_frontier.append(nu)

                frontier = next_frontier
                depth += 1

            target[f"{rel}_expanded"] = expanded

        return out

    def expand_results(self, results):
        return [self.expand_result(r) for r in results]
