from tests.cypher_tck.models import Expected, GraphFixture, Scenario


FEATURE_PATH = "first_party/features/clauses/OptionalWhere1.feature"

# A comparison between two aliases removes failing paths around OPTIONAL MATCH; Polars declines these.
TRIANGLE = GraphFixture(
    nodes=[{"id": i, "labels": []} for i in (1, 2, 3)],
    edges=[{"src": 1, "dst": 2, "weight": 1}, {"src": 2, "dst": 3, "weight": 2}, {"src": 3, "dst": 1, "weight": 3}],
    edge_columns=("src", "dst", "weight"),
    edge_id=None,
)

TAGS = ("first-party", "optional-match-cross-alias-where", "cypher-string", "cypher-string-pure", "pygraphistry-2947")

# title, graph, cypher, rows, ordered
_CASES = [
    ('A failing optional path gives a null row', TRIANGLE,
     'MATCH (a) OPTIONAL MATCH (a)-[r]->(b)-[s]->(c) WHERE a.id < b.id RETURN a.id AS a, b.id AS b, c.id AS c ORDER BY a',
     [{'a': 1, 'b': 2, 'c': 3}, {'a': 2, 'b': 3, 'c': 1}, {'a': 3, 'b': 'null', 'c': 'null'}], True),
    ('A failing second hop gives a null row', TRIANGLE,
     'MATCH (a) OPTIONAL MATCH (a)-[r]->(b)-[s]->(c) WHERE b.id < c.id RETURN a.id AS a, b.id AS b, c.id AS c ORDER BY a',
     [{'a': 1, 'b': 2, 'c': 3}, {'a': 2, 'b': 'null', 'c': 'null'}, {'a': 3, 'b': 1, 'c': 2}], True),
    ('A comparison between relationships filters the optional path', TRIANGLE,
     'MATCH (a) OPTIONAL MATCH (a)-[r]->(b)-[s]->(c) WHERE r.weight < s.weight RETURN a.id AS a, b.id AS b, c.id AS c ORDER BY a',
     [{'a': 1, 'b': 2, 'c': 3}, {'a': 2, 'b': 3, 'c': 1}, {'a': 3, 'b': 'null', 'c': 'null'}], True),
    ('A comparison on the MATCH before the OPTIONAL MATCH removes its rows', TRIANGLE,
     'MATCH (a)-[r]->(b)-[s]->(c) WHERE a.id < b.id OPTIONAL MATCH (c)-[t]->(d) RETURN a.id AS a, d.id AS d ORDER BY a',
     [{'a': 1, 'd': 1}, {'a': 2, 'd': 2}], True),
]

SCENARIOS = [
    Scenario(
        key=f"firstparty-clauses-optionalwhere1-{number}",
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
