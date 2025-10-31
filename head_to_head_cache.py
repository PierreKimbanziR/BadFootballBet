import json
import os
import tempfile
from pathlib import Path
from datetime import datetime, timedelta, timezone

from cache_utils import sanitize_team_name


H2H_ROOT = Path("data_cache/head_to_head")
H2H_ROOT.mkdir(parents=True, exist_ok=True)


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _h2h_path(team_a: str, team_b: str) -> Path:
    # keep order to reflect direction-specific impact values
    a = sanitize_team_name(team_a)
    b = sanitize_team_name(team_b)
    return H2H_ROOT / f"{a}__vs__{b}.json"


def load_h2h(team_a: str, team_b: str) -> dict | None:
    p = _h2h_path(team_a, team_b)
    if not p.exists():
        return None
    try:
        with p.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def save_h2h(team_a: str, team_b: str, payload: dict) -> None:
    p = _h2h_path(team_a, team_b)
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


def h2h_is_fresh(payload: dict, max_age_days: int = 7) -> bool:
    try:
        ts = payload.get("scraped_at")
        if not ts:
            return False
        dt = datetime.fromisoformat(ts)
        return datetime.now(dt.tzinfo) - dt <= timedelta(days=max_age_days)
    except Exception:
        return False


