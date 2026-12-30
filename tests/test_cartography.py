"""The guide's synthetic map has two ways to record the same dependency."""
import pytest

from deepsigma_cartography import Atlas, Edge, Node, dependencies, impact, trace
from deepsigma_cartography.sample import AS_OF


@pytest.mark.parametrize("source, relation, target", [
    ("label", "depends_on", "report"),
    ("report", "supports", "label"),
])
def test_evidence_direction_and_search_bounds(source, relation, target):
    nodes = (
        Node("label", "Exhibition label", "decision"),
        Node("report", "Catalog report", "claim"),
        Node("photo", "Object photograph", "evidence"),
        Node("ticket", "Visitor ticket", "concept"),
    )
    links = (
        Edge("first", source, relation, target),
        Edge("second", "report", "depends_on", "photo"),
    )
    view = Atlas("museum", "Museum", nodes, links).view(as_of=AS_OF)
    assert dependencies(view, "label").node_ids == ("photo", "report")
    assert impact(view, "report").node_ids == ("label",)
    assert impact(view, "label").node_ids == ()

    def route(destination, limit):
        return trace(view, "label", destination, direction="dependencies", max_depth=limit)

    # One branch is still open, but a target already reached takes priority.
    first = route("report", 1)
    assert first.status == "RECORDED_ROUTE"
    step, = first.steps
    assert (step.stored_source, step.stored_target) == (source, target)
    assert route("photo", 1).status == "SEARCH_BOUND_REACHED"
    assert route("photo", 2).status == "RECORDED_ROUTE"
    assert route("ticket", 2).status == "NO_RECORDED_ROUTE"
