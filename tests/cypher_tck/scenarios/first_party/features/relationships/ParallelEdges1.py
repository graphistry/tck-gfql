from __future__ import annotations

from tests.cypher_tck.models import Expected, GraphFixture, Scenario


FEATURE_PATH = "first_party/features/relationships/ParallelEdges1.feature"

NODES = [
    {"id": 0, "labels": ["Node"]},
    {"id": 1, "labels": ["Node"]},
    {"id": 2, "labels": ["Node"]},
    {"id": 3, "labels": ["Node"]},
]
NODE_COLUMNS = ("id", "labels")

POSITIVE_EDGES = [
    {"src": 0, "dst": 1, "edge_id": 100, "type": "LINK", "t": 1},
    {"src": 0, "dst": 1, "edge_id": 101, "type": "LINK", "t": 2},
    {"src": 1, "dst": 2, "edge_id": 102, "type": "LINK", "t": 1},
    {"src": 1, "dst": 3, "edge_id": 103, "type": "LINK", "t": 1},
]
POSITIVE_REVERSE_EDGES = [
    {"src": 0, "dst": 1, "edge_id": 100, "type": "LINK", "t": 1},
    {"src": 0, "dst": 1, "edge_id": 101, "type": "LINK", "t": 2},
    {"src": 2, "dst": 1, "edge_id": 102, "type": "LINK", "t": 1},
    {"src": 3, "dst": 1, "edge_id": 103, "type": "LINK", "t": 1},
]
NEGATIVE_EDGES = [
    {"src": 0, "dst": 1, "edge_id": 100, "type": "LINK", "t": 1},
    {"src": 0, "dst": 1, "edge_id": 101, "type": "LINK", "t": 2},
    {"src": 1, "dst": 2, "edge_id": 102, "type": "LINK", "t": 3},
    {"src": 1, "dst": 3, "edge_id": 103, "type": "LINK", "t": 3},
]
EDGE_COLUMNS = ("src", "dst", "edge_id", "type", "t")

POSITIVE_BOUND = GraphFixture(
    nodes=NODES,
    edges=POSITIVE_EDGES,
    node_columns=NODE_COLUMNS,
    edge_columns=EDGE_COLUMNS,
)
NEGATIVE_BOUND = GraphFixture(
    nodes=NODES,
    edges=NEGATIVE_EDGES,
    node_columns=NODE_COLUMNS,
    edge_columns=EDGE_COLUMNS,
)
POSITIVE_UNBOUND = GraphFixture(
    nodes=NODES,
    edges=[{key: value for key, value in edge.items() if key != "edge_id"} for edge in POSITIVE_EDGES],
    node_columns=NODE_COLUMNS,
    edge_columns=("src", "dst", "type", "t"),
    edge_id=None,
)
POSITIVE_REVERSE_BOUND = GraphFixture(
    nodes=NODES,
    edges=POSITIVE_REVERSE_EDGES,
    node_columns=NODE_COLUMNS,
    edge_columns=EDGE_COLUMNS,
)
POSITIVE_REVERSE_UNBOUND = GraphFixture(
    nodes=NODES,
    edges=[{key: value for key, value in edge.items() if key != "edge_id"} for edge in POSITIVE_REVERSE_EDGES],
    node_columns=NODE_COLUMNS,
    edge_columns=("src", "dst", "type", "t"),
    edge_id=None,
)
NEGATIVE_UNBOUND = GraphFixture(
    nodes=NODES,
    edges=[{key: value for key, value in edge.items() if key != "edge_id"} for edge in NEGATIVE_EDGES],
    node_columns=NODE_COLUMNS,
    edge_columns=("src", "dst", "type", "t"),
    edge_id=None,
)

TAGS = (
    "first-party",
    "relationship",
    "parallel-edges",
    "cross-edge-equality",
    "cypher-string",
    "cypher-string-pure",
    "pygraphistry-2720",
    "pygraphistry-2728",
)


def _scenario(
    *,
    key: str,
    scenario: str,
    cypher: str,
    expected: Expected,
    graph: GraphFixture,
    tags: tuple[str, ...],
) -> Scenario:
    return Scenario(
        key=key,
        feature_path=FEATURE_PATH,
        scenario=scenario,
        cypher=cypher,
        graph=graph,
        expected=expected,
        gfql=None,
        status="supported",
        tags=TAGS + tags,
    )


SCENARIOS = [
    _scenario(
        key="firstparty-relationships-paralleledges1-1",
        scenario="[1] Serial traversal preserves parallel-edge projected multiplicity",
        cypher=(
            "MATCH (a)-[r1]->(n)-[r2]->(c) "
            "WHERE a.id = 0 AND n.id = 1 AND r1.t = r2.t "
            "RETURN r1.t AS value"
        ),
        expected=Expected(rows=[{"value": 1}, {"value": 1}], ordered=False),
        graph=POSITIVE_BOUND,
        tags=("bound-edge-id", "positive", "projected-multiset"),
    ),
    _scenario(
        key="firstparty-relationships-paralleledges1-2",
        scenario="[2] Reversed second-hop cross-edge equality matches both parallel edges",
        cypher=(
            "MATCH (a)-[r1]->(n)<-[r2]-(c) "
            "WHERE a.id = 0 AND n.id = 1 AND r1.t = r2.t "
            "RETURN r1.t AS value"
        ),
        expected=Expected(rows=[{"value": 1}, {"value": 1}], ordered=False),
        graph=POSITIVE_REVERSE_BOUND,
        tags=("bound-edge-id", "positive", "reversed-direction"),
    ),
    _scenario(
        key="firstparty-relationships-paralleledges1-3",
        scenario="[3] Distinct values and total paths remain distinct",
        cypher=(
            "MATCH ()-[r1]->(n)-[r2]->() "
            "WHERE r1.t = r2.t "
            "RETURN count(DISTINCT r1.t) AS values, count(*) AS paths"
        ),
        expected=Expected(rows=[{"values": 1, "paths": 2}]),
        graph=POSITIVE_BOUND,
        tags=("bound-edge-id", "positive", "aggregate"),
    ),
    _scenario(
        key="firstparty-relationships-paralleledges1-4",
        scenario="[4] Equal second-hop t values do not create a false first-hop match",
        cypher=(
            "MATCH ()-[r1]->(n)-[r2]->() "
            "WHERE r1.t = r2.t "
            "RETURN r1.t AS value"
        ),
        expected=Expected(rows=[]),
        graph=NEGATIVE_BOUND,
        tags=("bound-edge-id", "no-match"),
    ),
    _scenario(
        key="firstparty-relationships-paralleledges1-5",
        scenario="[5] Exact equality no-match returns empty count",
        cypher=(
            "MATCH ()-[r1]->(n)-[r2]->() "
            "WHERE r1.t = r2.t "
            "RETURN count(DISTINCT r1.t) AS values, count(*) AS paths"
        ),
        expected=Expected(rows=[{"values": 0, "paths": 0}]),
        graph=NEGATIVE_BOUND,
        tags=("bound-edge-id", "no-match", "aggregate"),
    ),
    _scenario(
        key="firstparty-relationships-paralleledges1-6",
        scenario="[6] Serial traversal works without a bound edge identity",
        cypher=(
            "MATCH (a)-[r1]->(n)-[r2]->(c) "
            "WHERE a.id = 0 AND n.id = 1 AND r1.t = r2.t "
            "RETURN r1.t AS value"
        ),
        expected=Expected(rows=[{"value": 1}, {"value": 1}], ordered=False),
        graph=POSITIVE_UNBOUND,
        tags=("edge-id-none", "positive", "projected-multiset"),
    ),
    _scenario(
        key="firstparty-relationships-paralleledges1-7",
        scenario="[7] Equality no-match works without a bound edge identity",
        cypher=(
            "MATCH ()-[r1]->(n)-[r2]->() "
            "WHERE r1.t = r2.t "
            "RETURN r1.t AS value"
        ),
        expected=Expected(rows=[]),
        graph=NEGATIVE_UNBOUND,
        tags=("edge-id-none", "no-match"),
    ),
    _scenario(
        key="firstparty-relationships-paralleledges1-8",
        scenario="[8] Reversed second-hop equality works without a bound edge identity",
        cypher=(
            "MATCH (a)-[r1]->(n)<-[r2]-(c) "
            "WHERE a.id = 0 AND n.id = 1 AND r1.t = r2.t "
            "RETURN r1.t AS value"
        ),
        expected=Expected(rows=[{"value": 1}, {"value": 1}], ordered=False),
        graph=POSITIVE_REVERSE_UNBOUND,
        tags=("edge-id-none", "positive", "reversed-direction"),
    ),
]
