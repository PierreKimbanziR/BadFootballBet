import argparse
import sys
import time

from scrapData import Scraper, Get_Last_X_Games_Result, get_team_of_a_league, print_file_info
from teamData import teamData
from cache_utils import load_last_matches, cache_is_fresh


def build_cache_for_country(country_index: int, games: int, force_refresh: bool, max_cache_age_hours: int) -> None:
    """
    Build/refresh the cache for all league teams in the specified country.
    country_index is 1-based and corresponds to teamData().country_of_the_team.
    """
    data = teamData()
    if country_index < 1 or country_index > len(data.country_of_the_team):
        raise SystemExit(f"country_index must be between 1 and {len(data.country_of_the_team)}")

    print(f"Building cache for country: {data.country_of_the_team[country_index-1]} (index {country_index})")

    S = Scraper()

    # Gather teams from the league table page
    teams = get_team_of_a_league(S, country_index - 1)
    if not teams:
        print("No teams found from league table; aborting.")
        return

    all_teams = [t.strip().lower() for t in print_file_info("allteam.txt").split("\n")]

    successes = 0
    failures = 0
    for team in teams:
        if not team or len(team.strip()) <= 1:
            continue
        team_l = team.strip().lower()
        try:
            pos = all_teams.index(team_l)
        except ValueError:
            print(f"[SKIP] {team_l} not found in allteam.txt index")
            continue

        # Skip if cache is already fresh and sufficient
        if not force_refresh:
            payload = load_last_matches(team_l, national=False)
            if payload and cache_is_fresh(payload, max_cache_age_hours=max_cache_age_hours, min_matches=games):
                print(f"[HIT] {team_l}: fresh cache present; skipping scrape")
                successes += 1
                continue

        try:
            print(f"[FETCH] {team_l} (pos={pos}) last {games} matches ...")
            res = Get_Last_X_Games_Result(
                S,
                team_l,
                pos,
                nbOfGameToAnalyze=games,
                National=False,
                use_cache=True,
                force_refresh=True if force_refresh else False,
                max_cache_age_hours=max_cache_age_hours,
                ensure_count=True,
                scroll_attempts=20,
                scroll_pause_s=0.8,
                include_prev_season=True,
            )
            if res:
                print(f"[OK] {team_l}: {len(res)} matches cached")
                successes += 1
            else:
                print(f"[WARN] {team_l}: no matches returned")
                failures += 1
        except Exception as e:
            print(f"[ERR] {team_l}: {e}")
            failures += 1
        # be gentle with the site
        time.sleep(1.0)

    print(f"Done. Successes: {successes}, Failures/Skips: {failures}")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Build last-matches cache for all league teams in a country")
    parser.add_argument("country_index", type=int, help="1-based index into teamData.country_of_the_team")
    parser.add_argument("--games", type=int, default=20, help="Number of last matches to cache (default: 20)")
    parser.add_argument("--force-refresh", action="store_true", help="Always scrape even if cache is fresh")
    parser.add_argument("--max-cache-age-hours", type=int, default=12, help="Cache freshness window in hours (default: 12)")

    args = parser.parse_args(argv)
    build_cache_for_country(args.country_index, args.games, args.force_refresh, args.max_cache_age_hours)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))


