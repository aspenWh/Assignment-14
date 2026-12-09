import requests
from bs4 import BeautifulSoup
import pandas as pd

class TeamSeason:
    team_seasons = []

    def __init__(self, name, year, wins, losses, ot_losses,
                 win_pct, goals_for, goals_against):
        self.name = name
        self.year = year
        self.wins = wins
        self.losses = losses
        self.ot_losses = ot_losses
        self.win_pct = win_pct
        self.goals_for = goals_for
        self.goals_against = goals_against

    def goal_differential(self):
        return self.goals_for - self.goals_against
    
    def winning_record(self):
        return self.wins > self.losses
    
    def to_dict(self):
        return {
            "Team": self.name,
            "Year": self.year,
            "Wins": self.wins,
            "Losses": self.losses,
            "OT Losses": self.ot_losses,
            "Win %": self.win_pct,
            "Goals For": self.goals_for,
            "Goals Against": self.goals_against,
            "Goal Differential": self.goal_differential(),
            "Winning Record": self.winning_record()
        }

url = "https://www.scrapethissite.com/pages/forms/"

response = requests.get(url)

soup = BeautifulSoup(response.text, "html.parser")

table = soup.find("table", class_="table")
rows = table.find_all("tr", class_="team")

def scrape_page(page_num):

    page_teams = []

    for row in rows:
        name = row.find("td", class_="name").text.strip()
        year = int(row.find("td", class_="year").text.strip())
        wins = int(row.find("td", class_="wins").text.strip())
        losses = int(row.find("td", class_="losses").text.strip())

        ot_text = row.find("td", class_="ot-losses").text.strip()
        ot_losses = int(ot_text) if ot_text else 0

        win_pct = float(row.find("td", class_="pct").text.strip())
        goals_for = int(row.find("td", class_="gf").text.strip())
        goals_against = int(row.find("td", class_="ga").text.strip())

        team = TeamSeason(
            name, year, wins, losses, ot_losses,
            win_pct, goals_for, goals_against
        )

        page_teams.append(team)

    return page_teams

team_seasons = []

for page_num in range(1, 25):
    page_teams = scrape_page(page_num)
    team_seasons.extend(page_teams)

team_data = []

for team in team_seasons:
    team_data.append(team.to_dict())

df = pd.DataFrame(team_data)
    
print(df.head())

df.to_csv("hockey_team_statistics.csv", index=False)

print("CSV file saved successfully!")

winning_teams = sum(
    1 for team in team_seasons if team.winning_record()
)

most_wins = max(team_seasons, key=lambda team: team.wins)

highest_pct = max(team_seasons, key=lambda team: team.win_pct)

best_goal_diff = max(
    team_seasons,
    key=lambda team: team.goal_differential()
)

print("\nHOCKEY STATISTICS SUMMARY")
print("-------------------------")

print("Total records:", len(team_seasons))
print("Winning records:", winning_teams)

print("Most wins:", most_wins.name, most_wins.year, most_wins.wins)

print("Highest win percentage:",
      highest_pct.name, highest_pct.year, highest_pct.win_pct)

print("Greatest goal differential:",
      best_goal_diff.name, best_goal_diff.year,
      best_goal_diff.goal_differential())