from tests.cypher_tck.models import Expected, GraphFixture, Scenario


FEATURE_PATH = "first_party/features/clauses/DistinctNodes1.feature"

# DISTINCT and grouping over several nodes tell them apart by identity, whether or not they are used again.
PARALLEL = GraphFixture(
    nodes=[{"id": i, "labels": []} for i in (1, 2, 3)],
    edges=[{"src": 1, "dst": 2, "weight": 5}, {"src": 1, "dst": 2, "weight": 6}, {"src": 3, "dst": 2, "weight": 7},
           {"src": 2, "dst": 1, "weight": 8}],
    edge_columns=("src", "dst", "weight"),
    edge_id=None,
)

TAGS = ("first-party", "distinct-whole-nodes", "cypher-string", "cypher-string-pure", "pygraphistry-2977")

# title, graph, cypher, rows, ordered
_CASES = [
    ('DISTINCT keeps a pair whose first node the next MATCH does not use', PARALLEL,
     'MATCH (a)-->(b) WITH DISTINCT a, b MATCH (b)-->(c) RETURN count(*) AS v',
     [{'v': 4}], False),
    ('Grouping keeps a pair whose first node the next MATCH does not use', PARALLEL,
     'MATCH (a)-->(b) WITH a, b, count(*) AS m MATCH (b)-->(c) RETURN count(*) AS v',
     [{'v': 4}], False),
    ('DISTINCT over two nodes ignores the parallel relationships between them', PARALLEL,
     'MATCH (a)-[r]->(b) WITH DISTINCT a, b RETURN count(*) AS v',
     [{'v': 3}], False),
    ('DISTINCT in a WITH after the second MATCH', PARALLEL,
     'MATCH (a)-->(b) WITH a, b MATCH (b)-->(c) WITH DISTINCT a, c RETURN count(*) AS v',
     [{'v': 3}], False),
    ('Without DISTINCT every match stays', PARALLEL,
     'MATCH (a)-->(b) WITH a, b MATCH (b)-->(c) RETURN count(*) AS v',
     [{'v': 5}], False),
]

SCENARIOS = [
    Scenario(
        key=f"firstparty-clauses-distinctnodes1-{number}",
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
