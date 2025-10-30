import json
import os
import tempfile
from pathlib import Path
from datetime import datetime, timedelta, timezone
import unicodedata


# Root cache directory for last matches
CACHE_ROOT = Path("data_cache/last_matches")
CACHE_ROOT.mkdir(parents=True, exist_ok=True)


def sanitize_team_name(team: str) -> str:
    """
    Produce a safe, deterministic filename component from a team name.
    - Lowercase, replace spaces with hyphens
    - Strip accents and non-filename friendly chars
    """
    normalized = unicodedata.normalize("NFKD", team)
    ascii_only = normalized.encode("ascii", "ignore").decode("ascii")
    safe = ascii_only.lower().strip().replace(" ", "-")
    # remove leftovers that could break paths
    safe = "".join(ch for ch in safe if ch.isalnum() or ch in ["-", "_"])
    # collapse multiple dashes
    while "--" in safe:
        safe = safe.replace("--", "-")
    return safe


def _cache_path_for(team: str, national: bool) -> Path:
    flag = "national" if national else "club"
    name = sanitize_team_name(team)
    return CACHE_ROOT / f"{name}__{flag}.json"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_last_matches(team: str, national: bool) -> dict | None:
    path = _cache_path_for(team, national)
    if not path.exists():
        return None
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        # malformed cache: discard
        return None


def save_last_matches(team: str, national: bool, payload: dict) -> None:
    path = _cache_path_for(team, national)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_fd, tmp_path = tempfile.mkstemp(dir=str(path.parent), suffix=".tmp")
    try:
        with os.fdopen(tmp_fd, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        os.replace(tmp_path, path)
    finally:
        # If os.replace failed, ensure temp is removed
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except Exception:
                pass


def cache_is_fresh(payload: dict, max_age_hours: int, min_matches: int) -> bool:
    try:
        scraped_at = payload.get("scraped_at")
        matches = payload.get("matches", [])
        if scraped_at is None:
            return False
        dt = datetime.fromisoformat(scraped_at)
        age_ok = datetime.now(dt.tzinfo) - dt <= timedelta(hours=max_age_hours)
        count_ok = len(matches) >= min_matches
        return bool(age_ok and count_ok)
    except Exception:
        return False


def legacy_strings_from_cache(payload: dict) -> list[str]:
    """
    Convert structured cache into the legacy list-of-strings format expected by existing code:
    "home score_home away score_away" all lowercased, teams hyphenated.
    Preserves original order.
    """
    legacy: list[str] = []
    for m in payload.get("matches", []):
        home = str(m.get("home", "")).replace(" ", "-").lower()
        away = str(m.get("away", "")).replace(" ", "-").lower()
        try:
            hs = int(m.get("score", {}).get("home", 0))
            as_ = int(m.get("score", {}).get("away", 0))
        except Exception:
            continue
        legacy.append(f"{home} {hs} {away} {as_}")
    return legacy


def get_last_matches(team: str, count: int, *, national: bool = False, use_cache: bool = True) -> list[str]:
    """
    Cache-only accessor suitable for modules that don't have Selenium handy.
    Returns legacy list-of-strings if cache is present and long enough; otherwise [].
    """
    if not use_cache:
        return []
    payload = load_last_matches(team, national)
    if not payload:
        return []
    legacy = legacy_strings_from_cache(payload)
    if len(legacy) >= count:
        return legacy[:count]
    return []


