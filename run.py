# python
from scrapData import Scraper, Get_Last_X_Games_Result, print_file_info
S = Scraper()
team = "chelsea"
allTeamTxt = print_file_info("allteam.txt").lower().split("\n")
pos = allTeamTxt.index(team)
res = Get_Last_X_Games_Result(S, team, pos, 5, False, force_refresh=True)  # first time: scrapes and saves cache
print(res)