
# BadFootballBet

All the info used for this project come from this websites: https://www.footmercato.net/ https://www.winamax.fr/

## Requirements
To make the code work you will need to have Python and Pip installed in your computer

Link to download python: https://www.python.org/downloads/

Link to download pip: https://pip.pypa.io/en/stable/installation/

Link to download google chrome: https://www.google.com/intl/fr_fr/chrome/ 

For Auto Mode Only 

How to do a discord webhook? https://www.svix.com/resources/guides/how-to-make-webhook-discord/

Download all the modules required for the bot to work using this command:

```bash
    pip install -r requirements.txt
```

To start the bot just do

```bash
    python foot.py
## Caching of last matches (new)

- Location: `data_cache/last_matches/` with files named `<sanitized-team>__club.json` or `<sanitized-team>__national.json`.
- Schema example:

```
{
  "team": "arsenal",
  "national": false,
  "source_url": "https://.../calendrier/#tabPlayed",
  "scraped_at": "2025-10-30T12:00:00Z",
  "matches": [
    { "period": "octobre 2025", "home": "Arsenal", "away": "Brighton", "score": {"home": 2, "away": 0} }
  ]
}
```

- Freshness: caches are considered fresh for 12 hours by default and must contain at least the requested number of matches.
- Backward-compatibility: existing code continues to receive the legacy list format like `"arsenal 2 brighton 0"`.
- Force refresh: pass `force_refresh=True` to `Get_Last_X_Games_Result` to ignore cache.

## Prediction data cache (profiles, H2H, odds)

- Team profiles: `data_cache/team_profiles/<team>__club|national.json`
  - league: `{ name?, country?, position, teams_count }`
  - stats: `{ goals_for, goals_against, target_shots, dribbles, possession, passing_accuracy, center_accuracy, tackles, duels_won }`
  - squad: `{ starting_xi: [...], unavailable: [...] }`
  - Freshness default: 24h
  - Builder: `python build_team_profiles_cache.py <country_index>`

- Head-to-head: `data_cache/head_to_head/<teamA>__vs__<teamB>.json`
  - impact: cached numeric adjustment used by `get_head_to_head_result_of_two_teams`
  - Freshness default: 7 days
  - Builder: `python build_head_to_head_cache.py <country_index> [--max-pairs N]`

- Odds: `data_cache/odds/<teamA>__vs__<teamB>__YYYYMMDD.json`
  - by_result: `{ W: "x.xx", D: "x.xx", L: "x.xx" }` for the given match date
  - Freshness default: 3 hours

All existing functions now read cache first and fall back to Selenium when stale/missing.

## Ensuring up to 20 last matches
- The scraper now attempts to load older results by clicking "show more" and scrolling the results tab.
- If still short, it falls back to scrolling the full calendar page and appends more matches (deduplicated) until the requested count or no more content.
- If a team truly has fewer than the requested number of matches in the available timeframe, fewer entries will be returned.

## Offline Prediction Commands

### Building a Dataset

To build a dataset for offline predictions (cache all necessary data for a league):

```bash
python foot.py dataset:build --country-index 1 --games 20
```

Options:
- `--country-index`: Index of the country/league (1-43)
- `--games`: Number of matches to cache per team (default: 20)
- `--include-h2h`: Also build head-to-head cache

### Predicting a Match (Offline)

To run a prediction using only cached data:

```bash
python foot.py predict:match --home "man-united" --away "brighton" --date 20251030
```

Options:
- `--home`: Home team name
- `--away`: Away team name
- `--date`: Match date in YYYYMMDD format (optional, for odds lookup)

### Backtesting Predictions

To backtest a prediction by excluding the most recent match (to see how well the model would have predicted it):

```bash
python foot.py backtest:match --home "man-united" --away "brighton" --count 19
```

Options:
- `--home`: Home team name
- `--away`: Away team name
- `--count`: Number of matches to use for prediction (default: 19, excluding the most recent)

The backtest command will:
1. Predict the match using all matches EXCEPT the most recent one
2. Compare the prediction with the actual result from the cache
3. Show whether the prediction was correct

You can also access backtesting from the interactive menu:
- Choose option 2 (League team)
- Choose option 5 (Backtest prediction)
- Select teams and number of matches to use

```

## What this bot do ?

This bot have 2 modes: 
- "Stat of team" that will get the recent stats of a team depending on it's 20 last games.
- "Team vs Team" this mode will try to calculate the score of a Team A and a Team B based on it's last X recent games and will at the end tell the result between Team A and Team B Loose,Draw or Win.
- "Random Stat of team" that will get the recent stats of a random team depending on it's 20 last games.
- "Random Team vs Random Team" this mode will try to calculate the score of a random Team A and a random Team B based on it's last X recent games and will at the end tell the result between Team A and Team B Loose,Draw or Win.

  To get the best score possible the bot will give a default score of a team based on the power of it's league (for exemple a Premier League team will get the best score because it's the best league in the world) and it's position on the league then it will look into the last X games of the team and will also look into the last stat of each oppenents and calculate a score based on several factor like: win, loose, home game, away game or if the team beaten was stronger...

Then at the end it will get a final score and will reapeat the process for team B.

After that it will look at head to head if enough games where played between the 2 teams and adjust both score

To end it will look at all the player out on both team and adjust both team score based on that.

Depending on the score of both team it will either display loose draw or win.

It works the same with the national team mode but instead of club league it's taking national team.

## How to use it ?

To use just do python foot.py then it will displayay a menu with 2 choices:
<img width="728" height="143" alt="image" src="https://github.com/user-attachments/assets/0cf8353a-12dd-44de-9b69-78101e395642" />

If you choose 1 it will display game for National team
<img width="729" height="308" alt="image" src="https://github.com/user-attachments/assets/226fe7cf-7f39-46c5-9069-212135458416" />

If you choose 2 it will display game for League team
<img width="719" height="285" alt="image" src="https://github.com/user-attachments/assets/83b7e474-932e-4e99-8b4a-2a68812e4cb1" />

Then if you choose 1 it will display the list of available country then you will need to choose ![image](https://github.com/user-attachments/assets/af4e3b1b-943d-4578-b578-51642d74b24d)
Then depending of your choice it will display all the team of the country ![image](https://github.com/user-attachments/assets/5cb4dac9-296c-4acf-a27b-7631770ab7a3)

If you choose 2 it will do the same as 1 but with random team

And after it will do the same process for team B and then it will start to compare both teams and give you the result at the end.

If you choose 3 it will ask you the same things as choice 1 but for one team only then at the end will give you the stats of the team.

If you choose 4 it will ask you the same things as choice 1 but for one random team only then at the end will give you the stats of the team.

If you choose 5 it will just quit the program

# Auto Mode
Before using it make sure to put your webhook url into discordWebhookUrl.txt file
If you want to analyze all the games available of the next day just run 

```bash
    python autoFoot.py 1
```

```bash
    python autoFoot.py 2
```

```bash
    python autoFoot.py 3
```

```bash
    python autoFoot.py 4
```

```bash
    python autoFoot.py 5
```
Run each command on a different window/terminal prompt
It will analyze automaticaly all the game available of the day and will send all the result (Match,Winner,Percent and Odds) to your discord channel.

You can also analyze all the games available of the next X days by adding the number you want to the dayNb.txt file

For example if you want to analyze the games comming in 4 days put 4 on the dayNb.txt file.

Then If you want all the data on the .txt files just run printData.py and it will store all the data into result.txt,percent.txt,odds.txt and match.txt files.

## Result

Result of Arsenal VS Dortmund using only the last 3 games of each team (Test done the 21 December 2024)

![image](https://github.com/user-attachments/assets/bd4d3f6f-4a6e-434f-89aa-eed276633b05)


## Update

Woring a 2.0 version to get even better result here are the things I want to add:

-A Gui to visualise everything better

-XG ✅

-XG against ✅

-Injuries ✅

-Relative form (last 8 games performances) ✅

-Head to Head between 2 teams ✅

-Big chances & Big chances missed

And more...

To see the 1.0 version go here: https://github.com/steevenakintilo/BadFootballBet/tree/928aed515bde7e2a5168e43851ac31aa74034132

## Disclamer

This program was made for fun therefore the calculus are not 100% right and it will never be, it's impossible to guess the result of all the possible game.
Result are even less reliable on National Team mode since there is less game to analyse
Don't use this program to bet money you could loose money.
Afterall the calculus are made with real time stats to make the result as close as possible.

CR7 IS THE GOAT
