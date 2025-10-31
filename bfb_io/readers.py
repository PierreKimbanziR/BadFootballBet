from __future__ import annotations

from typing import Optional, Dict, Any, List

from cache_utils import load_last_matches, legacy_strings_from_cache
from team_profile_cache import load_team_profile
from head_to_head_cache import load_h2h
from odds_cache import load_odds


def read_last_matches(team: str, count: int, *, national: bool = False, exclude_n_recent: int = 0) -> List[str]:
    payload = load_last_matches(team, national)
    if not payload:
        return []
    legacy = legacy_strings_from_cache(payload)
    # Skip the N most recent matches (matches are ordered most-recent-first in cache)
    if exclude_n_recent > 0 and len(legacy) > exclude_n_recent:
        legacy = legacy[exclude_n_recent:]
    return legacy[:count]


def read_profile(team: str, *, national: bool = False) -> Optional[Dict[str, Any]]:
    return load_team_profile(team, national)


def read_h2h(team_a: str, team_b: str) -> Optional[Dict[str, Any]]:
    return load_h2h(team_a, team_b)


def read_odds_for_date(team_a: str, team_b: str, date_yyyymmdd: str) -> Optional[Dict[str, Any]]:
    return load_odds(team_a, team_b, date_yyyymmdd)


