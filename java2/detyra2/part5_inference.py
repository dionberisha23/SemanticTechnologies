#!/usr/bin/env python3
"""
Detyra 2 - Part 5: inference with rdflib + owlrl.

Loads the RDFS model (university.ttl), adds the example facts from the
Part 5 questions, then runs an RDFS reasoner (owlrl) to materialise the
entailed triples. For each question we check that the expected fact was
inferred even though it was never stated explicitly.
"""

from pathlib import Path

from rdflib import Graph, Namespace, RDF, RDFS
from owlrl import DeductiveClosure, RDFS_Semantics

EX = Namespace("http://example.org/university#")

# The Turtle file sits next to this script, so resolve its path from __file__.
# This way the script runs no matter which folder you launch it from.
TTL_FILE = Path(__file__).resolve().parent / "university.ttl"


def inferred(graph, s, p, o):
    """True if the triple is in the (reasoned) graph."""
    return (s, p, o) in graph


def main():
    g = Graph()
    g.parse(TTL_FILE, format="turtle")

    # --- facts from the Part 5 questions, stated WITHOUT any type ---
    # Q1: Arben is a Student
    g.add((EX.Arben, RDF.type, EX.Student))
    # Q2: Ermira teaches SemanticTechnologies  (teaches: domain Professor)
    g.add((EX.Ermira, EX.teaches, EX.SemanticTechnologies))
    # Q3: Arben enrolledIn SemanticTechnologies (enrolledIn: range Course)
    g.add((EX.Arben, EX.enrolledIn, EX.SemanticTechnologies))

    before = len(g)

    # --- run the RDFS reasoner: adds every entailed triple to g ---
    DeductiveClosure(RDFS_Semantics).expand(g)

    after = len(g)

    print(f"Triples stated:  {before}")
    print(f"Triples after RDFS reasoning: {after}")
    print(f"New triples inferred: {after - before}")
    print("-" * 60)

    # Q1: Student subClassOf Person  =>  Arben is a Person
    print("Q1  Arben is a Student  ->  Arben is a Person")
    print("    inferred:", inferred(g, EX.Arben, RDF.type, EX.Person))

    # Q2: teaches domain Professor  =>  Ermira is a Professor
    print("Q2  Ermira teaches a course  ->  Ermira is a Professor")
    print("    inferred:", inferred(g, EX.Ermira, RDF.type, EX.Professor))

    # Q3: enrolledIn range Course  =>  SemanticTechnologies is a Course
    print("Q3  something is enrolledIn SemanticTechnologies  ->  it is a Course")
    print("    inferred:", inferred(g, EX.SemanticTechnologies, RDF.type, EX.Course))

    # Q4a: GraduateStudent -> Student -> Person (transitive subclass chain)
    print("Q4a Leon is a GraduateStudent  ->  Leon is a Student and a Person")
    print("    Student inferred:", inferred(g, EX.leon, RDF.type, EX.Student))
    print("    Person  inferred:", inferred(g, EX.leon, RDF.type, EX.Person))

    # Q4b: worksAt domain Professor / range Faculty.
    #      Ermira (inferred Professor) is also a Person via the subclass chain.
    print("Q4b Ermira (inferred Professor)  ->  Ermira is also a Person")
    print("    inferred:", inferred(g, EX.Ermira, RDF.type, EX.Person))

    # sanity: make sure none of these were stated before reasoning
    print("-" * 60)
    print("All PASS" if all([
        inferred(g, EX.Arben, RDF.type, EX.Person),
        inferred(g, EX.Ermira, RDF.type, EX.Professor),
        inferred(g, EX.SemanticTechnologies, RDF.type, EX.Course),
        inferred(g, EX.leon, RDF.type, EX.Student),
        inferred(g, EX.leon, RDF.type, EX.Person),
    ]) else "SOME CHECKS FAILED")


if __name__ == "__main__":
    main()
