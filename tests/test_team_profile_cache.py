from team_profile_cache import save_team_profile, load_team_profile, profile_is_fresh, merge_profile
from datetime import datetime, timezone


def test_profile_merge_and_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setattr("team_profile_cache.TEAM_PROFILE_ROOT", tmp_path, raising=True)

    team = "Paris Saint-Germain"
    base = {
        "team": "paris-saint-germain",
        "national": False,
        "scraped_at": datetime.now(timezone.utc).isoformat(),
        "stats": {"goals_for": 10}
    }
    save_team_profile(team, False, base)
    loaded = load_team_profile(team, False)
    assert loaded and loaded["stats"]["goals_for"] == 10

    upd = merge_profile(loaded, {"league": {"position": 2}})
    save_team_profile(team, False, upd)
    loaded2 = load_team_profile(team, False)
    assert loaded2["league"]["position"] == 2
    assert profile_is_fresh(loaded2, max_age_hours=24)


