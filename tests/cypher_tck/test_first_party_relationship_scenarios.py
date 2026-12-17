from tests.cypher_tck.scenarios import SCENARIOS


KEYS = {f"firstparty-relationships-paralleledges1-{number}" for number in range(1, 8)}


def test_parallel_relationship_first_party_inventory() -> None:
    scenarios = {scenario.key: scenario for scenario in SCENARIOS if scenario.key in KEYS}
    assert set(scenarios) == KEYS
    assert all(scenario.status == "supported" for key, scenario in scenarios.items() if key != "firstparty-relationships-paralleledges1-2")
    assert scenarios["firstparty-relationships-paralleledges1-2"].status == "skip"
    assert "Reverse second-hop serial equality" in scenarios["firstparty-relationships-paralleledges1-2"].reason
    assert all(scenario.feature_path == "first_party/features/relationships/ParallelEdges1.feature" for scenario in scenarios.values())
    assert all("pygraphistry-2720" in scenario.tags for scenario in scenarios.values())


def test_parallel_relationship_expected_values() -> None:
    scenarios = {scenario.key: scenario for scenario in SCENARIOS if scenario.key in KEYS}
    assert scenarios["firstparty-relationships-paralleledges1-1"].expected.rows == [
        {"value": 1}, {"value": 1},
    ]
    assert scenarios["firstparty-relationships-paralleledges1-3"].expected.rows == [
        {"values": 1, "paths": 2},
    ]
    assert scenarios["firstparty-relationships-paralleledges1-4"].expected.rows == []
    assert scenarios["firstparty-relationships-paralleledges1-5"].expected.rows == [
        {"values": 0, "paths": 0},
    ]
