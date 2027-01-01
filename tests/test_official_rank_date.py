"""Le classement officiel affiché doit toujours porter sa date.

Un joueur blessé garde son dernier rang connu : sans date, il passe pour son
rang actuel et deux joueurs semblent n°1 en même temps.
"""

from __future__ import annotations

import sys
from pathlib import Path

import duckdb
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from components.queries import elo_ranking
from components.widgets import format_official_rank

_ranking = elo_ranking.__wrapped__


@pytest.fixture()
def conn(monkeypatch: pytest.MonkeyPatch) -> duckdb.DuckDBPyConnection:
    """1 : n°1 ancien (absent depuis juillet) ; 2 : n°1 récent ; 3 : jamais classé."""
    connection = duckdb.connect(":memory:")
    connection.execute("""
        CREATE VIEW v_players AS SELECT * FROM (VALUES
            (1, 'Ancien', 'Premier', 'ITA', 'ATP'), (2, 'Nouveau', 'Premier', 'GER', 'ATP'),
            (3, 'Non', 'Classe', 'FRA', 'ATP')
        ) AS t(player_id, name_first, name_last, ioc, circuit);
        CREATE VIEW v_matches AS SELECT * FROM (VALUES
            (1, 3, 20260629, 20260706, 'F', 'ATP'), (2, 3, 20261116, 20261122, 'F', 'ATP')
        ) AS t(winner_id, loser_id, tourney_date, match_date, round, circuit);
        CREATE VIEW v_elo_latest AS SELECT * FROM (VALUES
            (1, 2100.0, 2000.0, 1800.0, 1600.0, 20260706),
            (2, 1900.0, 1850.0, 1800.0, 1600.0, 20261122),
            (3, 1700.0, 1650.0, 1600.0, 1550.0, 20261122)
        ) AS t(player_id, elo_global, elo_hard, elo_clay, elo_grass, last_match_date);
        CREATE VIEW v_rankings AS SELECT * FROM (VALUES
            (1, 2, 20260525, 'ATP'), (1, 1, 20260706, 'ATP'),
            (2, 3, 20260706, 'ATP'), (2, 1, 20261116, 'ATP')
        ) AS t(player, rank, ranking_date, circuit);
        """)
    monkeypatch.setattr("components.queries._shared_connection", lambda _key: connection)
    return connection


def test_ranking_keeps_old_official_rank_with_its_date(conn: duckdb.DuckDBPyConnection) -> None:
    frame = _ranking("cle", "ATP").set_index("player_id")
    assert frame.loc[1, ["rang_officiel", "date_officiel"]].tolist() == [1, 20260706]
    assert frame.loc[2, ["rang_officiel", "date_officiel"]].tolist() == [1, 20261116]
    assert pd.isna(frame.loc[3, "rang_officiel"]) and pd.isna(frame.loc[3, "date_officiel"])


def test_format_official_rank() -> None:
    assert format_official_rank(1.0, 20260706) == "n°1 (06/07/2026)"
    assert format_official_rank(None, None) == "—"
    assert format_official_rank(float("nan"), float("nan")) == "—"
