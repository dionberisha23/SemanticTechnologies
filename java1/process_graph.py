"""
Semantic Technologies demo
---------------------------
Parse a Turtle file about football clubs with rdflib, report statistics,
serialize it to JSON-LD and RDF/XML, compare the two serializations, and
draw a simple sketch of the RDF graph.

Run:  py -3 process_graph.py
"""

import os
import rdflib
from rdflib import Graph, URIRef, Literal

HERE = os.path.dirname(os.path.abspath(__file__))
TTL = os.path.join(HERE, "mydata.ttl")


def parse_graph() -> Graph:
    g = Graph()
    g.parse(TTL, format="turtle")
    return g


def report(g: Graph) -> None:
    print("=" * 60)
    print("PARSE")
    print("=" * 60)
    print(f"Triples parsed : {len(g)}")

    subjects = set(g.subjects())
    print(f"Distinct subjects (resources): {len(subjects)}")

    # Count the different literal flavours we required.
    typed, langed, plain = 0, 0, 0
    for o in g.objects():
        if isinstance(o, Literal):
            if o.datatype is not None:
                typed += 1
            elif o.language is not None:
                langed += 1
            else:
                plain += 1
    print(f"Typed literals  : {typed}")
    print(f"Language-tagged : {langed}")
    print(f"Plain literals  : {plain}")

    # Links between resources = triples whose object is a URI in our data.
    links = sum(1 for _, _, o in g if isinstance(o, URIRef)
                and not str(o).startswith("http://schema.org")
                and not str(o).startswith("http://www.w3.org"))
    print(f"Resource-to-resource links (approx): {links}")


def serialize(g: Graph) -> None:
    print("\n" + "=" * 60)
    print("SERIALIZE  ->  JSON-LD and RDF/XML")
    print("=" * 60)

    jsonld = g.serialize(format="json-ld", auto_compact=True)
    rdfxml = g.serialize(format="pretty-xml")

    jpath = os.path.join(HERE, "mydata.jsonld")
    xpath = os.path.join(HERE, "mydata.rdf")
    with open(jpath, "w", encoding="utf-8") as f:
        f.write(jsonld)
    with open(xpath, "w", encoding="utf-8") as f:
        f.write(rdfxml)

    print(f"Wrote {os.path.basename(jpath)}  ({len(jsonld):>6} bytes)")
    print(f"Wrote {os.path.basename(xpath)}  ({len(rdfxml):>6} bytes)")

    # --- Comparison -----------------------------------------------------
    print("\n" + "-" * 60)
    print("COMPARE")
    print("-" * 60)

    # 1. Round-trip: re-parse each serialization and prove the graphs are
    #    identical (isomorphic) to the original. This is the real point:
    #    the bytes differ, the information does not.
    g_json = Graph().parse(data=jsonld, format="json-ld")
    g_xml = Graph().parse(data=rdfxml, format="xml")

    print(f"Original triples                : {len(g)}")
    print(f"JSON-LD re-parsed triples       : {len(g_json)}")
    print(f"RDF/XML re-parsed triples       : {len(g_xml)}")
    print(f"Original  == JSON-LD (isomorphic): {g.isomorphic(g_json)}")
    print(f"Original  == RDF/XML (isomorphic): {g.isomorphic(g_xml)}")
    print(f"JSON-LD   == RDF/XML (isomorphic): {g_json.isomorphic(g_xml)}")

    print(f"\nByte size  JSON-LD : {len(jsonld)}")
    print(f"Byte size  RDF/XML : {len(rdfxml)}")
    print("Same information, different syntax: JSON-LD is JSON-native and")
    print("web/JavaScript friendly; RDF/XML is the original verbose W3C")
    print("XML format. Both encode exactly the same set of triples.")


def sketch(g: Graph) -> None:
    """Draw a node-link sketch of the graph with networkx + matplotlib."""
    print("\n" + "=" * 60)
    print("SKETCH")
    print("=" * 60)
    import networkx as nx
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    def short(term):
        s = str(term)
        for sep in ("#", "/"):
            if sep in s:
                s = s.rsplit(sep, 1)[-1]
        return s

    nx_g = nx.DiGraph()
    edge_labels = {}
    for s, p, o in g:
        s_l = short(s)
        p_l = short(p)
        if isinstance(o, Literal):
            # attach literals as a short annotation on the node instead of
            # exploding the diagram with dozens of leaf nodes
            continue
        o_l = short(o)
        nx_g.add_edge(s_l, o_l)
        edge_labels[(s_l, o_l)] = p_l

    plt.figure(figsize=(13, 9))
    pos = nx.spring_layout(nx_g, k=1.3, seed=42)
    nx.draw_networkx_nodes(nx_g, pos, node_color="#8ecae6",
                           node_size=2600, edgecolors="#023047")
    nx.draw_networkx_labels(nx_g, pos, font_size=9, font_weight="bold")
    nx.draw_networkx_edges(nx_g, pos, edge_color="#219ebc",
                           arrows=True, arrowsize=18,
                           connectionstyle="arc3,rad=0.08")
    nx.draw_networkx_edge_labels(nx_g, pos, edge_labels=edge_labels,
                                 font_size=7, font_color="#d00000",
                                 label_pos=0.5)
    plt.title("Football clubs RDF graph (resource-to-resource links)",
              fontsize=13)
    plt.axis("off")
    plt.tight_layout()
    out = os.path.join(HERE, "graph_sketch.png")
    plt.savefig(out, dpi=150, bbox_inches="tight")
    print(f"Wrote {os.path.basename(out)}  "
          f"({nx_g.number_of_nodes()} nodes, {nx_g.number_of_edges()} edges)")


def main():
    print(f"rdflib version: {rdflib.__version__}\n")
    g = parse_graph()
    report(g)
    serialize(g)
    sketch(g)
    print("\nDone.")


if __name__ == "__main__":
    main()
