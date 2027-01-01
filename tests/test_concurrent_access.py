"""Plusieurs visiteurs simultanés : chacun doit avoir son propre accès à DuckDB.

Une connexion DuckDB n'est pas utilisable par deux threads à la fois : partagée
entre les sessions Streamlit, elle lève `ResourceInUseException` au hasard.
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import duckdb
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from components import _bootstrap

SQL = "SELECT surface, COUNT(*) AS n, SUM(minutes) AS total FROM v_matches GROUP BY ALL ORDER BY 1"

ACCESS: dict[str, Callable[[], duckdb.DuckDBPyConnection]] = {
    "init_app": lambda: _bootstrap.init_app(__file__)[1],
    "connection_for_key": lambda: _bootstrap.connection_for_key("racine"),
}


@pytest.fixture()
def served_data(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Publication synthétique servie à la place de la Release (hors réseau)."""
    rows = 50_000
    pd.DataFrame(
        {"surface": ["Hard", "Clay"] * (rows // 2), "minutes": [i % 200 for i in range(rows)]}
    ).to_parquet(tmp_path / "matches.parquet")
    monkeypatch.setattr(_bootstrap, "resolve_data_dir", lambda _root: (str(tmp_path), "test"))
    _bootstrap._cached_connection.clear()
    yield
    _bootstrap._cached_connection.clear()


@pytest.mark.parametrize("access", ACCESS.values(), ids=ACCESS.keys())
def test_each_call_gets_its_own_access(served_data: None, access: Callable) -> None:
    first, second = access(), access()
    assert first is not second
    assert first.execute(SQL).df().equals(second.execute(SQL).df())


@pytest.mark.parametrize("access", ACCESS.values(), ids=ACCESS.keys())
def test_simultaneous_visitors_all_get_correct_results(served_data: None, access: Callable) -> None:
    expected = access().execute(SQL).df()

    def visit(_: int) -> bool:
        return access().execute(SQL).df().equals(expected)

    with ThreadPoolExecutor(max_workers=8) as pool:
        assert all(pool.map(visit, range(200)))
