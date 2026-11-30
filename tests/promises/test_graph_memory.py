"""The promise: a link that names something the notes never say is dropped."""

from agentic_patterns.patterns import p41_graph_memory as graph
from agentic_patterns.testing import fake_model, says


def test_invented_name_is_not_stored():
    real = graph.Link(start="Summer Camp", relation="paid from", end="Youth Fund")
    invented = graph.Link(start="Youth Fund", relation="held by", end="Bartholomew")
    with fake_model(graph, says(data=graph.Links(links=[real, invented]))):
        stored = graph.build_graph(graph.NOTES)
    assert list(stored.values()) == ["Youth Fund"]
