import os
from datetime import datetime, timedelta, timezone

from cache_utils import (
    sanitize_team_name,
    save_last_matches,
    load_last_matches,
    cache_is_fresh,
    legacy_strings_from_cache,
    get_last_matches,
)
from parsing_utils import parse_last_matches_from_lines


def test_sanitize_team_name_accents_and_spaces():
    assert sanitize_team_name("Atlético Madrid") == "atletico-madrid"
    assert sanitize_team_name("Paris Saint-Germain") == "paris-saint-germain"


def test_cache_save_load_and_freshness(tmp_path, monkeypatch):
    # redirect cache root to tmp during test
    from cache_utils import CACHE_ROOT
    monkeypatch.setattr("cache_utils.CACHE_ROOT", tmp_path, raising=True)

    payload = {
        "team": "arsenal",
        "national": False,
        "source_url": "http://example",
        "scraped_at": datetime.now(timezone.utc).isoformat(),
        "matches": [
            {"period": "octobre 2025", "home": "Arsenal", "away": "Chelsea", "score": {"home": 2, "away": 1}},
            {"period": "octobre 2025", "home": "Brighton", "away": "Arsenal", "score": {"home": 0, "away": 3}},
        ],
    }

    save_last_matches("Arsenal", False, payload)
    loaded = load_last_matches("Arsenal", False)
    assert loaded is not None
    assert cache_is_fresh(loaded, max_age_hours=12, min_matches=2)
    assert not cache_is_fresh(loaded, max_age_hours=0, min_matches=3)

    legacy = legacy_strings_from_cache(loaded)
    assert legacy[0] == "arsenal 2 chelsea 1"
    assert legacy[1] == "brighton 0 arsenal 3"


def test_parser_roundtrip():
    lines = [
        "Octobre 2025",
        "Arsenal",
        "2",
        "Chelsea",
        "1",
        "Terminé",
        "Brighton",
        "0",
        "Arsenal",
        "3",
    ]
    structured, legacy = parse_last_matches_from_lines(lines, team="arsenal", nb_to_analyze=2)
    assert len(structured) == 2
    assert legacy == ["arsenal 2 chelsea 1", "brighton 0 arsenal 3"]


