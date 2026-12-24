"""The runner tolerates a Polars decline; these scenarios must be answered (pygraphistry #2977)."""
from __future__ import annotations

import os

import pytest

from tests.cypher_tck.models import Scenario
from tests.cypher_tck.scenarios import SCENARIOS
from tests.cypher_tck.test_tck_runner import _assert_expected_rows, _build_graph, _rows_from_result

CASES = [scenario for scenario in SCENARIOS if scenario.key.startswith("firstparty-clauses-distinctnodes1-")]
ENGINES = ["pandas", pytest.param("polars", marks=pytest.mark.skipif(
    os.environ.get("TEST_POLARS", "0") != "1", reason="Polars lane needs TEST_POLARS=1"))]


def test_inventory() -> None:
    assert len(CASES) == 5


@pytest.mark.parametrize("engine", ENGINES)
@pytest.mark.parametrize("scenario", CASES, ids=lambda scenario: scenario.key)
def test_answered_without_a_decline(scenario: Scenario, engine: str) -> None:
    graph = _build_graph(scenario.graph)
    _assert_expected_rows(scenario, _rows_from_result(graph.gfql(scenario.cypher, engine=engine)))
