from tests.cypher_tck.models import Expected, GraphFixture, Scenario


FEATURE_PATH = "first_party/features/clauses/GroupedNode1.feature"

# A node grouped by itself keeps its properties, the id included, with no relationship in the pattern.
PAIR = GraphFixture(
    nodes=[{"id": 1, "labels": [], "p": 1}, {"id": 2, "labels": [], "p": 2}],
    edges=[{"src": 1, "dst": 2}],
    edge_columns=("src", "dst"),
    edge_id=None,
    node_columns=("id", "labels", "p"),
)

TAGS = ("first-party", "grouped-node-properties", "cypher-string", "cypher-string-pure", "pygraphistry-2946")

# title, graph, cypher, rows, ordered
_CASES = [
    ('Read the id of a grouped node', PAIR,
     'MATCH (a) WITH a, count(*) AS c RETURN a.id AS i, c ORDER BY i',
     [{'i': 1, 'c': 1}, {'i': 2, 'c': 1}], True),
    ('Read the id through a new name', PAIR,
     'MATCH (a) WITH a AS x, count(*) AS c RETURN x.id AS i, c ORDER BY i',
     [{'i': 1, 'c': 1}, {'i': 2, 'c': 1}], True),
    ('Filter a grouped node on its id', PAIR,
     'MATCH (a) WITH a, count(*) AS c WHERE a.id > 1 RETURN a.id AS i, c',
     [{'i': 2, 'c': 1}], False),
    ('Read the id beside a sum', PAIR,
     'MATCH (a) WITH a, sum(a.p) AS c RETURN a.id AS i, c ORDER BY i',
     [{'i': 1, 'c': 1}, {'i': 2, 'c': 2}], True),
]

SCENARIOS = [
    Scenario(
        key=f"firstparty-clauses-groupednode1-{number}",
        feature_path=FEATURE_PATH,
        scenario=f"[{number}] {title}",
        cypher=cypher,
        graph=graph,
        expected=Expected(rows=rows, ordered=ordered),
        gfql=None,
        status="supported",
        tags=TAGS,
    )
    for number, (title, graph, cypher, rows, ordered) in enumerate(_CASES, start=1)
]
