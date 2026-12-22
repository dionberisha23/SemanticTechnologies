# Detyra 2 — University Semantic Knowledge Graph (RDF / RDFS)

A design-only semantic model for a university, covering **students, professors,
courses and faculties**, expressed with **RDF** and **RDFS** in **Turtle** syntax.
No software implementation is required — the deliverable is the model itself.

All four parts of the assignment live in a single file: [`university.ttl`](university.ttl).

## Prefixes used

```turtle
@prefix ex:   <http://example.org/university#> .   # our university vocabulary
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
```

Every class and property also carries **`rdfs:label`** (English + Albanian) and
**`rdfs:comment`**, and the file is organised with section comments.

---

## Part 1 — Classes and hierarchy

**6 classes** declared as `a rdfs:Class`, linked with `rdfs:subClassOf`:

| Class | Hierarchy |
|-------|-----------|
| `ex:Person` | top class |
| `ex:Student` | `rdfs:subClassOf ex:Person` |
| `ex:GraduateStudent` | `rdfs:subClassOf ex:Student` |
| `ex:Professor` | `rdfs:subClassOf ex:Person` |
| `ex:Course` | standalone |
| `ex:Faculty` | standalone |

Hierarchy in words: **Person → Student → GraduateStudent**, and **Person → Professor**.

## Part 2 — Properties (with domain and range)

**13 properties** declared as `a rdf:Property`, each with `rdfs:domain` and `rdfs:range`.

**Object properties** (resource → resource):

| Property | Domain → Range |
|----------|----------------|
| `ex:enrolledIn` | Student → Course |
| `ex:teaches` | Professor → Course |
| `ex:offeredBy` | Course → Faculty |
| `ex:worksAt` | Professor → Faculty |
| `ex:studiesAt` | Student → Faculty |
| `ex:hasAdvisor` | GraduateStudent → Professor |
| `ex:headedBy` | Faculty → Professor |
| `ex:hasPrerequisite` | Course → Course (self-referential) |

**Datatype properties** (resource → literal):

| Property | Domain → Range |
|----------|----------------|
| `ex:hasName` | Person → `xsd:string` |
| `ex:hasEmail` | Person → `xsd:string` |
| `ex:studentID` | Student → `xsd:string` |
| `ex:courseCode` | Course → `xsd:string` |
| `ex:credits` | Course → `xsd:integer` |

## Part 3 — RDF triples (instances)

**10 individuals** describing a concrete university. Uses typed literals
(`"6"^^xsd:integer`), language tags (`@en`), the prerequisite link between two
courses, and the `GraduateStudent` class.

| Individual | Type | Highlights |
|------------|------|-----------|
| `ex:FIEK` | Faculty | headed by `ex:profArben` |
| `ex:FSHMN` | Faculty | — |
| `ex:profArben` | Professor | worksAt FIEK; teaches CS101, CS201 |
| `ex:profElira` | Professor | worksAt FIEK; teaches DB305 |
| `ex:CS101` | Course | "Introduction to Programming", 6 credits |
| `ex:CS201` | Course | "Data Structures", prerequisite CS101 |
| `ex:DB305` | Course | "Database Systems", 5 credits |
| `ex:dion` | Student | studiesAt FIEK; enrolledIn CS101, CS201 |
| `ex:arta` | Student | studiesAt FIEK; enrolledIn CS101 |
| `ex:leon` | GraduateStudent | enrolledIn DB305; advisor profArben |

## Part 4 — The RDFS model in Turtle

Parts 1–3 **together** are the RDFS model in Turtle: the class declarations and
hierarchy (Part 1), the property declarations with domain/range (Part 2), and the
instance triples that use them (Part 3).

## Part 5 — Inference with a reasoner (Python)

The inference questions are answered programmatically in
[`part5_inference.py`](part5_inference.py), using **rdflib** to hold the graph
and **owlrl** as the RDFS reasoner.

What the script does:

1. Loads `university.ttl` (the classes, properties and instances).
2. Adds the example facts from the questions **without stating any type** —
   `Arben a Student`, `Ermira teaches SemanticTechnologies`,
   `Arben enrolledIn SemanticTechnologies`.
3. Runs the RDFS reasoner, which materialises every entailed triple:

   ```python
   from owlrl import DeductiveClosure, RDFS_Semantics
   DeductiveClosure(RDFS_Semantics).expand(g)
   ```

4. Checks that each expected type was **inferred**, not declared:

   | Question | Inferred fact | Rule used |
   |----------|---------------|-----------|
   | Q1 | `Arben a Person` | `rdfs:subClassOf` (Student ⊑ Person) |
   | Q2 | `Ermira a Professor` | `rdfs:domain` of `teaches` |
   | Q3 | `SemanticTechnologies a Course` | `rdfs:range` of `enrolledIn` |
   | Q4 | `Leon a Student`, `Leon a Person` | subclass chain (GraduateStudent ⊑ Student ⊑ Person) |

### How to run it

```bash
pip install rdflib owlrl
python part5_inference.py
```

Expected output: the reasoner starts from the stated triples and derives ~188
new ones, and every check prints `inferred: True`, ending with `All PASS`.

---

## Checking it parses

The model validates with [rdflib](https://rdflib.readthedocs.io/):

```bash
python -c "import rdflib; g=rdflib.Graph().parse('university.ttl'); print(len(g))"
```

Totals: **6 classes, 13 properties (all with domain + range), 10 individuals**,
154 triples in all.
