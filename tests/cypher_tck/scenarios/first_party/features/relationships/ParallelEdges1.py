from __future__ import annotations

from tests.cypher_tck.models import Expected, GraphFixture, Scenario


FEATURE_PATH = "first_party/features/relationships/ParallelEdges1.feature"

PARALLEL_GRAPH = GraphFixture(
    nodes=[
        {"id": "source", "labels": ["Node"]},
        {"id": "middle", "labels": ["Node"]},
        {"id": "target", "labels": ["Node"]},
    ],
    edges=[
        {"src": "source", "dst": "middle", "edge_id": "parallel-1", "type": "LINK", "t": 1},
        {"src": "source", "dst": "middle", "edge_id": "parallel-2", "type": "LINK", "t": 1},
        {"src": "middle", "dst": "target", "edge_id": "tail", "type": "LINK", "t": 2},
    ],
    node_columns=("id", "labels"),
    edge_columns=("src", "dst", "edge_id", "type", "t"),
)

NO_MATCH_GRAPH = GraphFixture(
    nodes=[node for node in PARALLEL_GRAPH.nodes],
    edges=[
        {"src": "source", "dst": "middle", "edge_id": "parallel-1", "type": "LINK", "t": 3},
        {"src": "source", "dst": "middle", "edge_id": "parallel-2", "type": "LINK", "t": 4},
        {"src": "middle", "dst": "target", "edge_id": "tail", "type": "LINK", "t": 5},
    ],
    node_columns=("id", "labels"),
    edge_columns=("src", "dst", "edge_id", "type", "t"),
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
    graph: GraphFixture = PARALLEL_GRAPH,
    ordered: bool = False,
    tags: tuple[str, ...] = (),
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
        scenario="[1] Parallel same-endpoint relationships keep projected multiplicity",
        cypher=(
            "MATCH ()-[r1]->()<-[r2]-() "
            "WHERE r1.t = r2.t "
            "RETURN r1.t AS value"
        ),
        expected=Expected(rows=[{"value": 1}, {"value": 1}], ordered=False),
        tags=("forward", "projected-multiset"),
    ),
    _scenario(
        key="firstparty-relationships-paralleledges1-2",
        scenario="[2] Reversed relationship orientation keeps projected multiplicity",
        cypher=(
            "MATCH ()<-[r1]-()-[r2]->() "
            "WHERE r1.t = r2.t "
            "RETURN r1.t AS value"
        ),
        expected=Expected(rows=[{"value": 1}, {"value": 1}], ordered=False),
        tags=("reverse", "projected-multiset"),
    ),
    _scenario(
        key="firstparty-relationships-paralleledges1-3",
        scenario="[3] Undirected traversal keeps parallel relationship multiplicity",
        cypher=(
            "MATCH ()-[r1]-(middle)-[r2]-() "
            "WHERE r1.t = r2.t "
            "RETURN r1.t AS value"
        ),
        expected=Expected(rows=[{"value": 1}] * 4, ordered=False),
        tags=("undirected", "projected-multiset"),
    ),
    _scenario(
        key="firstparty-relationships-paralleledges1-4",
        scenario="[4] Bound and unbound identity forms agree",
        cypher=(
            "MATCH (a)-[r1]->(middle)<-[r2]-() "
            "WHERE r1.t = r2.t AND middle.id = 'middle' "
            "RETURN count(*) AS paths"
        ),
        expected=Expected(rows=[{"paths": 2}]),
        tags=("bound-identity", "count"),
    ),
    _scenario(
        key="firstparty-relationships-paralleledges1-5",
        scenario="[5] Unbound endpoint identity produces the same path count",
        cypher=(
            "MATCH ()-[r1]->()<-[r2]-() "
            "WHERE r1.t = r2.t "
            "RETURN count(*) AS paths"
        ),
        expected=Expected(rows=[{"paths": 2}]),
        tags=("unbound-identity", "count"),
    ),
    _scenario(
        key="firstparty-relationships-paralleledges1-6",
        scenario="[6] Distinct values and total paths remain distinct",
        cypher=(
            "MATCH ()-[r1]->()<-[r2]-() "
            "WHERE r1.t = r2.t "
            "RETURN count(DISTINCT r1.t) AS values, count(*) AS paths"
        ),
        expected=Expected(rows=[{"values": 1, "paths": 2}]),
        tags=("aggregate", "distinct"),
    ),
    _scenario(
        key="firstparty-relationships-paralleledges1-7",
        scenario="[7] Equal second-hop values do not create a false first-hop match",
        cypher=(
            "MATCH ()-[r1]->()<-[r2]-() "
            "WHERE r1.t = r2.t "
            "RETURN r1.t AS value"
        ),
        expected=Expected(rows=[]),
        graph=NO_MATCH_GRAPH,
        tags=("no-match", "equal-second-hop-values"),
    ),
    _scenario(
        key="firstparty-relationships-paralleledges1-8",
        scenario="[8] Exact equality no-match returns empty count",
        cypher=(
            "MATCH ()-[r1]->()<-[r2]-() "
            "WHERE r1.t = r2.t "
            "RETURN count(DISTINCT r1.t) AS values, count(*) AS paths"
        ),
        expected=Expected(rows=[{"values": 0, "paths": 0}]),
        graph=NO_MATCH_GRAPH,
        tags=("no-match", "aggregate"),
    ),
]
