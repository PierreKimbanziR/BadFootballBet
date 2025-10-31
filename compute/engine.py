from __future__ import annotations

from typing import Dict, Any, List, Tuple

from bfb_io.readers import read_last_matches, read_profile, read_h2h, read_odds_for_date
from teamData import teamData


def _result_from_legacy(match_str: str, team: str) -> Tuple[str, int, int]:
    parts = match_str.split()
    home, hs, away, as_ = parts[0], int(parts[1]), parts[2], int(parts[3])
    # Enforce exact team identity to avoid substring false positives
    t_norm = team.strip().lower().replace(" ", "-")
    if t_norm == home:
        if hs > as_:
            return ("W", hs, as_)
        if hs == as_:
            return ("D", hs, as_)
        return ("L", hs, as_)
    if t_norm == away:
        if as_ > hs:
            return ("W", as_, hs)
        if as_ == hs:
            return ("D", as_, hs)
        return ("L", as_, hs)
    # Fallback: if exact match failed but substring uniquely identifies side
    in_home = t_norm in home and t_norm not in away
    in_away = t_norm in away and t_norm not in home
    if in_home:
        if hs > as_:
            return ("W", hs, as_)
        if hs == as_:
            return ("D", hs, as_)
        return ("L", hs, as_)
    if in_away:
        if as_ > hs:
            return ("W", as_, hs)
        if as_ == hs:
            return ("D", as_, hs)
        return ("L", as_, hs)
    # As a last resort, assume neutral perspective (draw) to avoid bias
    return ("D", hs, as_)


def compute_team_score_offline(team: str, *, count: int = 20, national: bool = False, exclude_n_recent: int = 0) -> int:
    td = teamData()
    team_l = team.lower()
    last = read_last_matches(team_l, count, national=national, exclude_n_recent=exclude_n_recent)
    prof = read_profile(team_l, national=national) or {}

    # Baseline from league strength using teamData (no selenium)
    def _pos_league_team(t: str) -> int:
        for i, league_list in enumerate(td.allTeam_):
            for name in league_list:
                if t.strip().replace(" ", "-") == name.strip().lower().replace(" ", "-"):
                    return i
        return -1

    pos_league = _pos_league_team(team_l)
    if pos_league == -1:
        baseline = 100
    else:
        try:
            league_size = prof.get("league", {}).get("teams_count") or td.nb_of_team_on_all_league[pos_league]
        except Exception:
            league_size = td.nb_of_team_on_all_league[pos_league]
        try:
            position = prof.get("league", {}).get("position", league_size // 2)
        except Exception:
            position = league_size // 2
        base_power = td.default_score_based_on_the_league[pos_league]
        baseline = int(base_power * (30 + int(((league_size - position - 1) * 100) / max(1, league_size))) / 100)
        baseline = max(baseline, 100)

    # Recent form contribution
    score = baseline
    for i, m in enumerate(last):
        res, gf, ga = _result_from_legacy(m, team_l)
        weight = 2.5 if i < 5 else 1.0
        if res == "W":
            score += int(weight * (10 + (gf - ga) * 2))
        elif res == "D":
            score += int(weight * 2)
        else:
            score -= int(weight * (10 + (ga - gf) * 2))

    # Stats contribution if present
    stats = (prof.get("stats") or {})
    if stats:
        try:
            score = int((score + (stats.get("goals_for", 0) * 5)) / 2)
        except Exception:
            pass
    return score


def compute_match_prediction_offline(home: str, away: str, *, count: int = 20, national: bool = False, date_yyyymmdd: str | None = None, exclude_n_recent: int = 0) -> Dict[str, Any]:
    home_l, away_l = home.lower(), away.lower()
    s_home = compute_team_score_offline(home_l, count=count, national=national, exclude_n_recent=exclude_n_recent)
    s_away = compute_team_score_offline(away_l, count=count, national=national, exclude_n_recent=exclude_n_recent)

    # H2H impact (cached)
    h2h = read_h2h(home_l, away_l) or read_h2h(away_l, home_l)
    impact = 0
    if h2h and isinstance(h2h.get("impact"), (int, float)):
        impact = float(h2h["impact"])
        if impact < 0:
            s_away += int(abs(impact))
        else:
            s_home += int(abs(impact))

    outcome = "D"
    if s_home > s_away * 1.05:
        outcome = "H"
    elif s_away > s_home * 1.05:
        outcome = "A"

    odds = None
    if date_yyyymmdd:
        odds = read_odds_for_date(home_l, away_l, date_yyyymmdd)

    return {
        "home": home_l,
        "away": away_l,
        "score_home": s_home,
        "score_away": s_away,
        "outcome": outcome,
        "h2h_impact": impact,
        "odds": odds,
    }


