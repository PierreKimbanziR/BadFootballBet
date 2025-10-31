from head_to_head_cache import save_h2h, load_h2h, h2h_is_fresh
from datetime import datetime, timezone


def test_h2h_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setattr("head_to_head_cache.H2H_ROOT", tmp_path, raising=True)
    save_h2h("arsenal", "chelsea", {"scraped_at": datetime.now(timezone.utc).isoformat(), "impact": 7.5})
    loaded = load_h2h("arsenal", "chelsea")
    assert loaded and loaded["impact"] == 7.5
    assert h2h_is_fresh(loaded, max_age_days=7)


