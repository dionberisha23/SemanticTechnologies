# SemanticTechnologies

A small, self-contained demo of core **Semantic Web / RDF** techniques using
Python and [`rdflib`](https://rdflib.readthedocs.io/). The dataset models
**football clubs**, their leagues, stadiums and a player.

## Files

| File | Description |
|------|-------------|
| `mydata.ttl` | The source data in **Turtle**, with `ex`, `foaf`, `xsd`, `schema` prefixes |
| `process_graph.py` | Parses the Turtle, serializes to JSON-LD + RDF/XML, compares them, draws the graph |
| `mydata.jsonld` | Generated JSON-LD serialization |
| `mydata.rdf` | Generated RDF/XML serialization |
| `graph_sketch.png` | A node-link sketch of the resource-to-resource links |

## What the dataset demonstrates

- **8 resources** described with **42 triples** (clubs, leagues, stadiums, a person).
- **Typed literals** — e.g. `"1878-01-01"^^xsd:date`, `"74310"^^xsd:integer`.
- **Language tags** — e.g. `"The Red Devils"@en`, `"Barça"@ca`, `"Los Blancos"@es`.
- **Links between resources** — e.g. `schema:memberOf`, `ex:homeStadium`,
  `ex:rival`, `ex:playsFor`.

## Prefixes

```turtle
@prefix ex:     <http://example.org/football#> .
@prefix foaf:   <http://xmlns.com/foaf/0.1/> .
@prefix xsd:    <http://www.w3.org/2001/XMLSchema#> .
@prefix schema: <http://schema.org/> .
```

## Running

```bash
pip install rdflib networkx matplotlib
python process_graph.py
```

Quick parse check (prints the triple count):

```bash
python -c "import rdflib; g = rdflib.Graph().parse('mydata.ttl'); print(len(g))"
```

## JSON-LD vs RDF/XML

Both serializations are re-parsed and checked with `Graph.isomorphic()` — they
contain **exactly the same 42 triples** as the original Turtle. They differ only
in syntax:

- **JSON-LD** — JSON-native, friendly for the web and JavaScript tooling.
- **RDF/XML** — the original, more verbose W3C XML serialization.

## Graph sketch

![RDF graph sketch](graph_sketch.png)
