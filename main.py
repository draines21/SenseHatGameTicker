import requests
import json
from config import  HEADERS, Rankings_URL,  Scoreboard_URL, Advanced_Scoreboard_URL, Games_Teams_URL, Games_URL, Season_Stats_URL
from pprint import pprint


# Gets CFP Rankings
try:
    with open("CFP_Rankings.json", encoding="utf-8") as file:
        cfp_rankings = json.load(file)
        print("Rankings Loaded Successfully")
except FileNotFoundError:
    response = requests.get(Rankings_URL,
                headers=HEADERS,
                params={"year":"2026", "seasonType": "regular","poll": "cfp",
                "latest":True})
    response.raise_for_status()
    cfp_rankings = response.json()

with open("CFP_Rankings.json", "w", encoding="utf-8") as file:
    json.dump(cfp_rankings, file, indent=2)
print("Rankings Saved successfully")


#Gets the scoreboard
try:
    with open("scoreboard.json", encoding="utf-8") as new_file:
        scoreboard = json.load(new_file)
        print("Loaded Scoreboard")
except FileNotFoundError:
    response = requests.get(Scoreboard_URL,
                           headers=HEADERS,params={"classification":"fbs"})
    
    response.raise_for_status()
    scoreboard = response.json()

with open("scoreboard.json", "w", encoding="utf-8") as f:
    json.dump(scoreboard, f, indent=2)
print("Scoreboard saved Successfully")






def get_team_and_rank(rankings):
    team_and_rank = []
    for week in rankings:
        for poll in week["polls"]:
            for team in poll["ranks"]:
                team_and_rank.append((team["rank"], team["teamId"], team["school"]))
    return team_and_rank

def get_ranked_team_scores(rankings, scoreboard):
    ranked_scoreboard = []
    team_rank = get_team_and_rank(rankings)

    for rank, team_Id, school in team_rank:
        for game in scoreboard:
            if team_Id == game["homeTeam"]["id"]:
                ranked_scoreboard.append(
                    (rank, school,
                     game["homeTeam"]["name"], game["homeTeam"]["points"],
                     game["awayTeam"]["name"], game["awayTeam"]["points"])
                )
            elif team_Id == game["awayTeam"]["id"]:
                ranked_scoreboard.append(
                    (rank, school,
                     game["awayTeam"]["name"], game["awayTeam"]["points"],
                     game["homeTeam"]["name"], game["homeTeam"]["points"])
                )

    return ranked_scoreboard 



ranked_ids = []

for rank, team_id, school in get_team_and_rank(cfp_rankings):
    ranked_ids.append(team_id)

advanced_box_scores = []

for game in scoreboard:
    home_id = game["homeTeam"]["id"]
    away_id = game["awayTeam"]["id"]

    if home_id in ranked_ids or away_id in ranked_ids:
        response = requests.get(
            Advanced_Scoreboard_URL,
            headers=HEADERS,
            params={"id": game["id"]}
        )

        if response.status_code == 404:
            continue

        response.raise_for_status()
        advanced_box_scores.append(response.json())

with open("advanced_box_scores.json", "w", encoding="utf-8") as file:
    json.dump(advanced_box_scores, file, indent=2)

#Get Ranked Teams Stats from latest game
def get_ranked_team_stats(rankings, scoreboard):
    ranked_teams = get_team_and_rank(rankings)
    ranked_by_id = {}

    for rank, team_id, school in get_team_and_rank(rankings):
        ranked_by_id[team_id] = (rank, school)

    results = []
    seen_game_id = []

    for game in scoreboard:
        home_id= game["homeTeam"]["id"]
        away_id = game["awayTeam"]["id"]

        if home_id not in ranked_by_id and away_id not in ranked_by_id:
            continue

        game_id = game["id"]

        if game_id in seen_game_id:
            continue
        seen_game_id.append(game_id)

        response = requests.get(
            Games_Teams_URL,
            headers = HEADERS,
            params={"id": game_id}
        )

        if response.status_code == 404:
            continue

        response.raise_for_status()

        for game_data in response.json():
            for team in game_data["teams"]:
                stats = {
                    item["category"]: item["stat"]
                    for item in team["stats"]
                }

                rank_info = ranked_by_id.get(team["teamId"])

                if rank_info is None:
                    rank = None
                    school = None
                else:
                    rank, school = rank_info

                results.append({
                    "game_id": game_id,
                    "rank": rank,
                    "school": school,
                    "team": team["team"],
                    "home_away": team["homeAway"],
                    "points": team["points"],
                    "passing_yards": stats.get("netPassingYards"),
                    "rushing_yards": stats.get("rushingYards")
                })

    return results 

ranked_team_stats = get_ranked_team_stats(cfp_rankings, scoreboard)

with open("ranked_team_stats.json", "w", encoding="utf-8") as file:
    json.dump(ranked_team_stats, file, indent=2)

#Get Oregon Schedule
try:
    with open("oregon_schedule.json", encoding="utf-8") as new_file:
        oregon_schedule = json.load(new_file)
        print("Loaded Schedule")
except FileNotFoundError:
    response = requests.get(Games_URL,
                           headers=HEADERS,params={"year":"2026", "team": "Oregon"})
    
    response.raise_for_status()
    oregon_schedule = response.json()

with open("oregon_schedule.json", "w", encoding="utf-8") as f:
    json.dump(oregon_schedule, f, indent=2)
print("Schedule saved Successfully")

try:
    with open("oregon_stats.json", encoding="utf-8") as new_file:
        stats_per_game = json.load(new_file)
        print("Loaded Stats per game")
except FileNotFoundError:
    response = requests.get(Games_Teams_URL,
                           headers=HEADERS,params={"year":"2026", "team": "Oregon"})
    
    response.raise_for_status()
    stats_per_game = response.json()

with open("oregon_stats.json", "w", encoding="utf-8") as f:
    json.dump(stats_per_game, f, indent=2)
print("Stats per game saved Successfully")

try:
    with open("oregon_season_stats.json", encoding="utf-8") as new_file:
        season_stats = json.load(new_file)
        print("Loaded Season Stats")
except FileNotFoundError:
    response = requests.get(Season_Stats_URL,
                           headers=HEADERS,params={"year":"2026", "team": "Oregon"})
    
    response.raise_for_status()
    season_stats = response.json()

with open("oregon_season_stats.json", "w", encoding="utf-8") as f:
    json.dump(season_stats, f, indent=2)
print("Season Stats saved Successfully")

def get_team_schedule(team_name, games):
    filtered_schedule = []

    for game in games:
        if team_name == game["homeTeam"]:
            opponent = game["awayTeam"]
            opponent_score = game["awayPoints"]
            team_score = game["homePoints"]

        elif team_name == game["awayTeam"]:
            opponent = game["homeTeam"]
            opponent_score = game["homePoints"]
            team_score = game["awayPoints"]

        else:
            continue

        filtered_schedule.append(
            (opponent, opponent_score, team_name, team_score)
        )

    return filtered_schedule

oregon_games = get_team_schedule("Oregon", oregon_schedule)
pprint(oregon_games)