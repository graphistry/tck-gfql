"""Optional edge projections stay scoped to the matched relationship (#2445)."""

from tests.cypher_tck.models import Expected, GraphFixture, Scenario


FEATURE_PATH = "first_party/features/clauses/optional-match/EdgeProperties1.feature"

NODES = [
    {"id": "source", "labels": ["Node"], "name": "source-only", "unrelated_node": "node-secret"},
    {"id": "target", "labels": ["Node"], "name": "target-only", "unrelated_node": "node-secret"},
    {"id": "isolated", "labels": ["Node"], "name": "isolated-only", "unrelated_node": "node-secret"},
]
EDGE_PROPERTIES = {
    "src": "source",
    "dst": "target",
    "type": "LINK",
    "weight": 7,
    "note": "connected",
    "unrelated_edge": "edge-secret",
}

GRAPH_WITHOUT_EDGE_ID = GraphFixture(
    nodes=NODES,
    edges=[EDGE_PROPERTIES],
    node_columns=("id", "labels", "name", "unrelated_node"),
    edge_columns=("src", "dst", "type", "weight", "note", "unrelated_edge"),
    edge_id=None,
)
GRAPH_WITH_EDGE_ID = GraphFixture(
    nodes=NODES,
    edges=[{"edge_id": "edge-1", **EDGE_PROPERTIES}],
    node_columns=("id", "labels", "name", "unrelated_node"),
    edge_columns=("src", "dst", "edge_id", "type", "weight", "note", "unrelated_edge"),
)

EXPECTED_ROWS = [
    {
        "n.id": "source",
        "properties(e)": "{weight: 7, note: 'connected', unrelated_edge: 'edge-secret'}",
        "keys(e)": ["weight", "note", "unrelated_edge"],
        "size(keys(e))": 3.0,
    },
    {
        "n.id": "target",
        "properties(e)": None,
        "keys(e)": None,
        "size(keys(e))": None,
    },
    {
        "n.id": "isolated",
        "properties(e)": None,
        "keys(e)": None,
        "size(keys(e))": None,
    },
]
QUERY = (
    "MATCH (n) OPTIONAL MATCH (n)-[e]->(m) "
    "RETURN n.id, properties(e), keys(e), size(keys(e))"
)
TAGS = ("first-party", "cypher-string", "optional-match", "edge-properties", "keys", "pygraphistry-2445")

SCENARIOS = [
    Scenario(
        key="firstparty-clauses-optionalmatch-edgeproperties1-1",
        feature_path=FEATURE_PATH,
        scenario="[1] Optional edge properties and keys are scoped without an edge ID column",
        cypher=QUERY,
        graph=GRAPH_WITHOUT_EDGE_ID,
        expected=Expected(rows=EXPECTED_ROWS, ordered=False),
        gfql=None,
        tags=TAGS + ("without-edge-id",),
    ),
    Scenario(
        key="firstparty-clauses-optionalmatch-edgeproperties1-2",
        feature_path=FEATURE_PATH,
        scenario="[2] Optional edge properties and keys are scoped with an edge ID column",
        cypher=QUERY,
        graph=GRAPH_WITH_EDGE_ID,
        expected=Expected(rows=EXPECTED_ROWS, ordered=False),
        gfql=None,
        tags=TAGS + ("with-edge-id",),
    ),
]
