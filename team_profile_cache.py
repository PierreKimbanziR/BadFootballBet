import json
import os
import tempfile
from pathlib import Path
from datetime import datetime, timedelta, timezone

from cache_utils import sanitize_team_name


TEAM_PROFILE_ROOT = Path("data_cache/team_profiles")
TEAM_PROFILE_ROOT.mkdir(parents=True, exist_ok=True)


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _profile_path(team: str, national: bool) -> Path:
    flag = "national" if national else "club"
    return TEAM_PROFILE_ROOT / f"{sanitize_team_name(team)}__{flag}.json"


def load_team_profile(team: str, national: bool) -> dict | None:
    p = _profile_path(team, national)
    if not p.exists():
        return None
    try:
        with p.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def save_team_profile(team: str, national: bool, payload: dict) -> None:
    p = _profile_path(team, national)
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


def profile_is_fresh(payload: dict, max_age_hours: int = 24) -> bool:
    try:
        ts = payload.get("scraped_at")
        if not ts:
            return False
        dt = datetime.fromisoformat(ts)
        return datetime.now(dt.tzinfo) - dt <= timedelta(hours=max_age_hours)
    except Exception:
        return False


def merge_profile(existing: dict | None, update: dict) -> dict:
    base = existing.copy() if existing else {}
    for k, v in update.items():
        if isinstance(v, dict):
            bv = base.get(k, {}) if isinstance(base.get(k), dict) else {}
            bv.update(v)
            base[k] = bv
        else:
            base[k] = v
    return base


