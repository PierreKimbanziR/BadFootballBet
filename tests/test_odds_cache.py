from odds_cache import save_odds, load_odds, odds_is_fresh
from datetime import datetime, timezone


def test_odds_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setattr("odds_cache.ODDS_ROOT", tmp_path, raising=True)
    payload = {
        "team_a": "arsenal",
        "team_b": "chelsea",
        "date": "2025-10-30",
        "scraped_at": datetime.now(timezone.utc).isoformat(),
        "by_result": {"W": "1.90", "D": "3.40", "L": "4.00"}
    }
    save_odds("arsenal", "chelsea", "20251030", payload)
    loaded = load_odds("arsenal", "chelsea", "20251030")
    assert loaded and loaded["by_result"]["D"] == "3.40"
    assert odds_is_fresh(loaded, max_age_hours=3)


