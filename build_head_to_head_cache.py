import argparse
import sys
import time

from scrapData import Scraper, get_head_to_head_result_of_two_teams, print_file_info
from teamData import teamData


def build_h2h_for_country(country_index: int, max_pairs: int | None = None) -> None:
    data = teamData()
    if country_index < 1 or country_index > len(data.country_of_the_team):
        raise SystemExit(f"country_index must be between 1 and {len(data.country_of_the_team)}")

    print(f"Building H2H cache for country: {data.country_of_the_team[country_index-1]} (index {country_index})")

    S = Scraper()
    all_teams = [t.strip().lower() for t in print_file_info("allteam.txt").split("\n")]

    # Build simple intra-league pairs for that country
    league_teams = data.allTeam_[country_index - 1]
    league_teams = [t.strip().lower().replace(" ", "-") for t in league_teams if t and len(t.strip()) > 1]
    pairs = []
    for i in range(len(league_teams)):
        for j in range(i + 1, len(league_teams)):
            pairs.append((league_teams[i], league_teams[j]))
    if max_pairs:
        pairs = pairs[:max_pairs]

    successes = 0
    failures = 0
    for a, b in pairs:
        try:
            pos = all_teams.index(a)
        except ValueError:
            continue
        try:
            print(f"[FETCH] H2H impact {a} vs {b} ...")
            _ = get_head_to_head_result_of_two_teams(S, pos, a, b)
            successes += 1
        except Exception as e:
            print(f"[ERR] {a} vs {b}: {e}")
            failures += 1
        time.sleep(0.5)

    print(f"Done. Successes: {successes}, Failures: {failures}")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Build H2H cache for league pairs in a country")
    parser.add_argument("country_index", type=int, help="1-based index into teamData.country_of_the_team")
    parser.add_argument("--max-pairs", type=int, default=None, help="Limit number of pairs to fetch")
    args = parser.parse_args(argv)
    build_h2h_for_country(args.country_index, args.max_pairs)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))


