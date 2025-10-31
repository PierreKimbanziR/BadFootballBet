import argparse
import sys
import time

from scrapData import Scraper, get_team_of_a_league, print_file_info, score_of_team_based_on_stat, get_starting_xi_of_a_team, get_unavaible_player_of_a_team
from teamData import teamData
from team_profile_cache import load_team_profile, save_team_profile, profile_is_fresh, merge_profile


def build_profiles_for_country(country_index: int, force_refresh: bool, max_age_hours: int) -> None:
    data = teamData()
    if country_index < 1 or country_index > len(data.country_of_the_team):
        raise SystemExit(f"country_index must be between 1 and {len(data.country_of_the_team)}")

    print(f"Building team profiles for country: {data.country_of_the_team[country_index-1]} (index {country_index})")

    S = Scraper()
    teams = get_team_of_a_league(S, country_index - 1)
    if not teams:
        print("No teams found from league table; aborting.")
        return

    all_teams = [t.strip().lower() for t in print_file_info("allteam.txt").split("\n")]
    team_urls = [u.strip() for u in print_file_info("teamUrl.txt").split("\n")]

    successes = 0
    failures = 0
    for team in teams:
        team_l = team.strip().lower()
        if not team_l:
            continue
        try:
            pos = all_teams.index(team_l)
            team_url = team_urls[pos]
        except ValueError:
            print(f"[SKIP] {team_l} not found in allteam.txt index")
            continue

        prof = load_team_profile(team_l, national=False)
        if prof and profile_is_fresh(prof, max_age_hours) and prof.get("stats") and prof.get("squad"):
            print(f"[HIT] {team_l}: fresh profile present; skipping scrape")
            successes += 1
            continue

        try:
            print(f"[FETCH] {team_l} profile (stats + squad) ...")
            # stats
            _ = score_of_team_based_on_stat(S, team_url, team_l)
            # squad
            starting = get_starting_xi_of_a_team(S, team_url, national=False)
            unavailable = get_unavaible_player_of_a_team(S, team_url, national=False)
            # merge into profile
            prof = load_team_profile(team_l, national=False)
            payload = merge_profile(prof, {
                "team": team_l,
                "national": False,
                "squad": {"starting_xi": starting, "unavailable": unavailable}
            }) if prof else {
                "team": team_l,
                "national": False,
                "squad": {"starting_xi": starting, "unavailable": unavailable}
            }
            save_team_profile(team_l, False, payload)
            print(f"[OK] {team_l}: profile cached")
            successes += 1
        except Exception as e:
            print(f"[ERR] {team_l}: {e}")
            failures += 1
        time.sleep(1.0)

    print(f"Done. Successes: {successes}, Failures/Skips: {failures}")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Build team profile cache (stats + squad) for all league teams in a country")
    parser.add_argument("country_index", type=int, help="1-based index into teamData.country_of_the_team")
    parser.add_argument("--force-refresh", action="store_true", help="Always scrape even if profile cache is fresh")
    parser.add_argument("--max-cache-age-hours", type=int, default=24, help="Profile freshness window in hours (default: 24)")

    args = parser.parse_args(argv)
    build_profiles_for_country(args.country_index, args.force_refresh, args.max_cache_age_hours)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
