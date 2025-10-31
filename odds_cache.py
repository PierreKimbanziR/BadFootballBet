import json
import os
import tempfile
from pathlib import Path
from datetime import datetime, timedelta, timezone

from cache_utils import sanitize_team_name


ODDS_ROOT = Path("data_cache/odds")
ODDS_ROOT.mkdir(parents=True, exist_ok=True)


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _odds_path(team_a: str, team_b: str, yyyymmdd: str) -> Path:
    a = sanitize_team_name(team_a)
    b = sanitize_team_name(team_b)
    return ODDS_ROOT / f"{a}__vs__{b}__{yyyymmdd}.json"


def load_odds(team_a: str, team_b: str, yyyymmdd: str) -> dict | None:
    p = _odds_path(team_a, team_b, yyyymmdd)
    if not p.exists():
        return None
    try:
        with p.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def save_odds(team_a: str, team_b: str, yyyymmdd: str, payload: dict) -> None:
    p = _odds_path(team_a, team_b, yyyymmdd)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp_fd, tmp_path = tempfile.mkstemp(dir=str(p.parent), suffix=".tmp")
    try:
        with os.fdopen(tmp_fd, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        os.replace(tmp_path, p)
    finally:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except Exception:
                pass


def odds_is_fresh(payload: dict, max_age_hours: int = 3) -> bool:
    try:
        ts = payload.get("scraped_at")
        if not ts:
            return False
        dt = datetime.fromisoformat(ts)
        return datetime.now(dt.tzinfo) - dt <= timedelta(hours=max_age_hours)
    except Exception:
        return False


