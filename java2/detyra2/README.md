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

## Part 5 — Inference questions

**1. If Student is a subclass of Person, and Arben is an instance of Student, what can we infer about Arben?**

Arben is also a Person. Because `ex:Student rdfs:subClassOf ex:Person`, every instance of Student is automatically an instance of Person. So `ex:Arben rdf:type ex:Person` is inferred without being stated.

**2. If the property `teaches` has Professor as its domain, and Ermira teaches SemanticTechnologies, what can we infer about Ermira?**

Ermira is a Professor. `rdfs:domain` says: whatever is the subject of `teaches` must be of that type. So from `ex:Ermira ex:teaches ex:SemanticTechnologies`, the reasoner infers `ex:Ermira rdf:type ex:Professor`.

**3. If the property `enrolledIn` has Course as its range, and Arben enrolledIn SemanticTechnologies, what can we infer about SemanticTechnologies?**

SemanticTechnologies is a Course. `rdfs:range` constrains the object of the property, so `ex:SemanticTechnologies rdf:type ex:Course` is inferred.

**4. Two additional examples of new knowledge that can be inferred without declaring it explicitly:**

- `ex:leon` is a GraduateStudent, and GraduateStudent ⊑ Student ⊑ Person, so Leon is inferred to be both a Student and a Person (transitive subclass chain).
- `ex:worksAt` has domain Professor and range Faculty. From `ex:profArben ex:worksAt ex:FIEK`, the reasoner infers `ex:profArben` is a Professor and `ex:FIEK` is a Faculty, even if those types weren't declared.

**5. Difference between RDF and RDFS, and why RDFS is important for representing structured knowledge:**

- RDF is just the data layer: it lets you state facts as triples (subject–predicate–object), e.g. "Arben teaches SemanticTechnologies." It has no notion of what a class or a property means — it can't tell you Arben must be a Professor.
- RDFS is the schema layer on top: it adds vocabulary (`rdfs:Class`, `subClassOf`, `domain`, `range`) to describe how those terms relate.

RDFS matters because it lets a machine infer new facts instead of needing everything spelled out. You state a few triples plus the schema, and a reasoner derives the rest (types, subclass memberships). That's what turns a flat pile of triples into structured, queryable knowledge — and it keeps the data consistent, since the domain/range rules act as a shared contract for what each property expects.

---

## Checking it parses

The model validates with [rdflib](https://rdflib.readthedocs.io/):

```bash
python -c "import rdflib; g=rdflib.Graph().parse('university.ttl'); print(len(g))"
```

Totals: **6 classes, 13 properties (all with domain + range), 10 individuals**,
154 triples in all.
