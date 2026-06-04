from __future__ import annotations

import csv
import io
import re
from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup

try:
    from pypdf import PdfReader
except ModuleNotFoundError:
    PdfReader = None

BASE_DIR = Path("/Users/thatrylankid/Documents/New project 5")
OUTPUT_PATH = BASE_DIR / "all_conferences_final_evaluation_scraped.csv"

HEADERS = {"User-Agent": "Mozilla/5.0"}

OUTPUT_FIELDS = [
    "Conference",
    "Team",
    "Player",
    "FG%",
    "TO",
    "PTS",
    "Attendance",
    "NIL_Budget",
    "Travel_Miles",
    "Travel_Stress",
    "Efficiency_Score",
    "Conference_Rank",
    "Offensive_Efficiency",
    "Defensive_Efficiency",
    "Strength_Of_Schedule",
    "Avg_Home_Attendance",
    "Attendance_Pct_Capacity",
    "Home_Win_Pct",
    "Away_Win_Pct",
    "Avg_Road_Time_Zones_Crossed",
]

TEAM_DATA = [
    {
        "conference": "Big 12",
        "team": "Arizona",
        "rank": 1,
        "espn": "https://www.espn.com/mens-college-basketball/team/stats/_/id/12/arizona-wildcats",
        "tr_name": "Arizona",
        "tr_slug": "arizona-wildcats",
        "on3": "https://www.on3.com/college/arizona-wildcats/basketball/2025/roster/",
        "capacity": 14545,
        "attendance_type": "wiki",
        "attendance_url": "https://en.wikipedia.org/wiki/2025%E2%80%9326_Big_12_Conference_men%27s_basketball_season",
        "attendance_fallback": 14297.0,
        "nil_fallback": 5217612,
        "travel_miles": 950,
        "travel_stress": "High",
        "time_zone": "Mountain",
    },
    {
        "conference": "Big 12",
        "team": "Houston",
        "rank": 2,
        "espn": "https://www.espn.com/mens-college-basketball/team/stats/_/id/248/houston-cougars",
        "tr_name": "Houston",
        "tr_slug": "houston-cougars",
        "on3": "https://www.on3.com/college/houston-cougars/basketball/2025/roster/",
        "capacity": 7035,
        "attendance_type": "wiki",
        "attendance_url": "https://en.wikipedia.org/wiki/2025%E2%80%9326_Big_12_Conference_men%27s_basketball_season",
        "attendance_fallback": 7088.0,
        "nil_fallback": 3322709,
        "travel_miles": 750,
        "travel_stress": "Moderate",
        "time_zone": "Central",
    },
    {
        "conference": "Big 12",
        "team": "Kansas",
        "rank": 3,
        "espn": "https://www.espn.com/mens-college-basketball/team/stats/_/id/2305/kansas-jayhawks",
        "tr_name": "Kansas",
        "tr_slug": "kansas-jayhawks",
        "on3": "https://www.on3.com/college/kansas-jayhawks/basketball/2025/roster/",
        "capacity": 15300,
        "attendance_type": "wiki",
        "attendance_url": "https://en.wikipedia.org/wiki/2025%E2%80%9326_Big_12_Conference_men%27s_basketball_season",
        "attendance_fallback": 15300.0,
        "nil_fallback": 2450651,
        "travel_miles": 650,
        "travel_stress": "Moderate",
        "time_zone": "Central",
    },
    {
        "conference": "Big Ten",
        "team": "Michigan",
        "rank": 1,
        "espn": "https://www.espn.com/mens-college-basketball/team/stats/_/id/130",
        "tr_name": "Michigan",
        "tr_slug": "michigan-wolverines",
        "on3": "https://www.on3.com/college/michigan-wolverines/basketball/2025/roster/",
        "capacity": 12707,
        "attendance_type": "michigan_pdf",
        "attendance_url": "https://msuspartans.com/documents/download/2026/3/6/2026-03-08-bkm-notes-msu.pdf",
        "attendance_fallback": 12534.0,
        "nil_fallback": 5300000,
        "travel_miles": 700,
        "travel_stress": "Moderate",
        "time_zone": "Eastern",
    },
    {
        "conference": "Big Ten",
        "team": "Nebraska",
        "rank": 2,
        "espn": "https://www.espn.com/mens-college-basketball/team/stats/_/id/158",
        "tr_name": "Nebraska",
        "tr_slug": "nebraska-cornhuskers",
        "on3": "https://www.on3.com/college/nebraska-cornhuskers/basketball/2025/roster/",
        "capacity": 15391,
        "attendance_type": "nebraska_api",
        "attendance_url": "https://api.wmt.games/api/statistics/teams/609686/games",
        "attendance_fallback": 14581.38,
        "nil_fallback": 638000,
        "travel_miles": 800,
        "travel_stress": "Moderate",
        "time_zone": "Central",
    },
    {
        "conference": "Big Ten",
        "team": "Michigan State",
        "rank": 3,
        "espn": "https://www.espn.com/mens-college-basketball/team/stats/_/id/127",
        "tr_name": "Michigan St",
        "tr_slug": "michigan-st-spartans",
        "on3": "https://www.on3.com/college/michigan-state-spartans/basketball/2025/roster/",
        "capacity": 14759,
        "attendance_type": "fallback",
        "attendance_url": "https://msuspartans.com/documents/download/2026/3/6/2026-03-08-bkm-notes-msu.pdf",
        "attendance_fallback": 14797.0,
        "nil_fallback": 1500000,
        "travel_miles": 700,
        "travel_stress": "Moderate",
        "time_zone": "Eastern",
    },
    {
        "conference": "SEC",
        "team": "Florida",
        "rank": 1,
        "espn": "https://www.espn.com/mens-college-basketball/team/stats/_/id/57/florida-gators",
        "tr_name": "Florida",
        "tr_slug": "florida-gators",
        "on3": "https://www.on3.com/college/florida-gators/basketball/2025/roster/",
        "capacity": 10151,
        "attendance_type": "wiki",
        "attendance_url": "https://en.wikipedia.org/wiki/2025%E2%80%9326_Southeastern_Conference_men%27s_basketball_season",
        "attendance_fallback": 10250.0,
        "nil_fallback": 2519563,
        "travel_miles": 600,
        "travel_stress": "Moderate",
        "time_zone": "Eastern",
    },
    {
        "conference": "SEC",
        "team": "Alabama",
        "rank": 2,
        "espn": "https://www.espn.com/mens-college-basketball/team/stats/_/id/333/alabama-crimson-tide",
        "tr_name": "Alabama",
        "tr_slug": "alabama-crimson-tide",
        "on3": "https://www.on3.com/college/alabama-crimson-tide/basketball/2025/roster/",
        "capacity": 15383,
        "attendance_type": "wiki",
        "attendance_url": "https://en.wikipedia.org/wiki/2025%E2%80%9326_Southeastern_Conference_men%27s_basketball_season",
        "attendance_fallback": 13091.0,
        "nil_fallback": 2000000,
        "travel_miles": 550,
        "travel_stress": "Low",
        "time_zone": "Central",
    },
    {
        "conference": "SEC",
        "team": "Arkansas",
        "rank": 3,
        "espn": "https://www.espn.com/mens-college-basketball/team/stats/_/id/8/arkansas-razorbacks",
        "tr_name": "Arkansas",
        "tr_slug": "arkansas-razorbacks",
        "on3": "https://www.on3.com/college/arkansas-razorbacks/basketball/2025/roster/",
        "capacity": 19368,
        "attendance_type": "wiki",
        "attendance_url": "https://en.wikipedia.org/wiki/2025%E2%80%9326_Southeastern_Conference_men%27s_basketball_season",
        "attendance_fallback": 19200.0,
        "nil_fallback": 1800000,
        "travel_miles": 650,
        "travel_stress": "Moderate",
        "time_zone": "Central",
    },
    {
        "conference": "ACC",
        "team": "Duke",
        "rank": 1,
        "espn": "https://www.espn.com/mens-college-basketball/team/stats/_/id/150/duke-blue-devils",
        "tr_name": "Duke",
        "tr_slug": "duke-blue-devils",
        "on3": "https://www.on3.com/college/duke-blue-devils/basketball/2025/roster/",
        "capacity": 9314,
        "attendance_type": "wiki",
        "attendance_url": "https://en.wikipedia.org/wiki/2025%E2%80%9326_Atlantic_Coast_Conference_men%27s_basketball_season",
        "attendance_fallback": 9314.0,
        "nil_fallback": 3067631,
        "travel_miles": 600,
        "travel_stress": "Moderate",
        "time_zone": "Eastern",
    },
    {
        "conference": "ACC",
        "team": "Virginia",
        "rank": 2,
        "espn": "https://www.espn.com/mens-college-basketball/team/stats/_/id/258/virginia-cavaliers",
        "tr_name": "Virginia",
        "tr_slug": "virginia-cavaliers",
        "on3": "https://www.on3.com/college/virginia-cavaliers/basketball/2025/roster/",
        "capacity": 14593,
        "attendance_type": "wiki",
        "attendance_url": "https://en.wikipedia.org/wiki/2025%E2%80%9326_Atlantic_Coast_Conference_men%27s_basketball_season",
        "attendance_fallback": 13973.0,
        "nil_fallback": 1170000,
        "travel_miles": 500,
        "travel_stress": "Low",
        "time_zone": "Eastern",
    },
    {
        "conference": "ACC",
        "team": "Miami",
        "rank": 3,
        "espn": "https://www.espn.com/mens-college-basketball/team/stats/_/id/2390/miami-hurricanes",
        "tr_name": "Miami",
        "tr_slug": "miami-hurricanes",
        "on3": "https://www.on3.com/college/miami-hurricanes/basketball/2025/roster/",
        "capacity": 7972,
        "attendance_type": "wiki",
        "attendance_url": "https://en.wikipedia.org/wiki/2025%E2%80%9326_Atlantic_Coast_Conference_men%27s_basketball_season",
        "attendance_fallback": 7312.0,
        "nil_fallback": 951000,
        "travel_miles": 750,
        "travel_stress": "Moderate",
        "time_zone": "Eastern",
    },
    {
        "conference": "Big East",
        "team": "St. John's",
        "rank": 1,
        "espn": "https://www.espn.com/mens-college-basketball/team/stats/_/id/2599/st-johns-red-storm",
        "tr_name": "St John's",
        "tr_slug": "st-johns-red-storm",
        "on3": "https://www.on3.com/college/st-johns-red-storm/basketball/2025/roster/",
        "capacity": 5602,
        "attendance_type": "stjohns_pdf",
        "attendance_url": "https://s3.us-east-2.amazonaws.com/sidearm.nextgen.sites/redstormsports.com/stats/mbball/2025/pdf/cume.pdf",
        "attendance_fallback": 13098.0,
        "nil_fallback": 798965,
        "travel_miles": 450,
        "travel_stress": "Low",
        "time_zone": "Eastern",
    },
    {
        "conference": "Big East",
        "team": "UConn",
        "rank": 2,
        "espn": "https://www.espn.com/mens-college-basketball/team/stats/_/id/41/uconn-huskies",
        "tr_name": "UConn",
        "tr_slug": "connecticut-huskies",
        "on3": "https://www.on3.com/college/connecticut-huskies/basketball/2025/roster/",
        "capacity": 10027,
        "attendance_type": "uconn_pdf",
        "attendance_url": "https://uconnhuskies.com/documents/download/2026/3/21/25_26_Combined__5_.pdf",
        "attendance_fallback": 12718.0,
        "nil_fallback": 2800000,
        "travel_miles": 350,
        "travel_stress": "Low",
        "time_zone": "Eastern",
    },
    {
        "conference": "Big East",
        "team": "Villanova",
        "rank": 3,
        "espn": "https://www.espn.com/mens-college-basketball/team/stats/_/id/222/villanova-wildcats",
        "tr_name": "Villanova",
        "tr_slug": "villanova-wildcats",
        "on3": "https://www.on3.com/college/villanova-wildcats/basketball/2025/roster/",
        "capacity": 6501,
        "attendance_type": "villanova_html",
        "attendance_url": "https://villanova.com/sports/mens-basketball/stats/2025-26",
        "attendance_fallback": 7886.0,
        "nil_fallback": 1000000,
        "travel_miles": 300,
        "travel_stress": "Low",
        "time_zone": "Eastern",
    },
]

CONFERENCE_ORDER = ["Big 12", "Big Ten", "SEC", "ACC", "Big East"]

CONFERENCE_TIME_ZONES = {
    "Big 12": {
        "Arizona": "Mountain",
        "Arizona State": "Mountain",
        "Baylor": "Central",
        "BYU": "Mountain",
        "Cincinnati": "Eastern",
        "Colorado": "Mountain",
        "Houston": "Central",
        "Iowa State": "Central",
        "Kansas": "Central",
        "Kansas State": "Central",
        "Oklahoma State": "Central",
        "TCU": "Central",
        "Texas Tech": "Central",
        "UCF": "Eastern",
        "Utah": "Mountain",
        "West Virginia": "Eastern",
    },
    "Big Ten": {
        "Illinois": "Central",
        "Indiana": "Eastern",
        "Iowa": "Central",
        "Maryland": "Eastern",
        "Michigan": "Eastern",
        "Michigan State": "Eastern",
        "Minnesota": "Central",
        "Nebraska": "Central",
        "Northwestern": "Central",
        "Ohio State": "Eastern",
        "Oregon": "Pacific",
        "Penn State": "Eastern",
        "Purdue": "Eastern",
        "Rutgers": "Eastern",
        "UCLA": "Pacific",
        "USC": "Pacific",
        "Washington": "Pacific",
        "Wisconsin": "Central",
    },
    "SEC": {
        "Alabama": "Central",
        "Arkansas": "Central",
        "Auburn": "Central",
        "Florida": "Eastern",
        "Georgia": "Eastern",
        "Kentucky": "Eastern",
        "LSU": "Central",
        "Mississippi State": "Central",
        "Missouri": "Central",
        "Oklahoma": "Central",
        "Ole Miss": "Central",
        "South Carolina": "Eastern",
        "Tennessee": "Eastern",
        "Texas": "Central",
        "Texas A&M": "Central",
        "Vanderbilt": "Central",
    },
    "ACC": {
        "Boston College": "Eastern",
        "California": "Pacific",
        "Clemson": "Eastern",
        "Duke": "Eastern",
        "Florida State": "Eastern",
        "Georgia Tech": "Eastern",
        "Louisville": "Eastern",
        "Miami": "Eastern",
        "NC State": "Eastern",
        "North Carolina": "Eastern",
        "Notre Dame": "Eastern",
        "Pittsburgh": "Eastern",
        "SMU": "Central",
        "Stanford": "Pacific",
        "Syracuse": "Eastern",
        "Virginia": "Eastern",
        "Virginia Tech": "Eastern",
        "Wake Forest": "Eastern",
    },
    "Big East": {
        "Butler": "Eastern",
        "Creighton": "Central",
        "DePaul": "Central",
        "Georgetown": "Eastern",
        "Marquette": "Central",
        "Providence": "Eastern",
        "Seton Hall": "Eastern",
        "St. John's": "Eastern",
        "UConn": "Eastern",
        "Villanova": "Eastern",
        "Xavier": "Eastern",
    },
}

TIME_ZONE_NUMBER = {"Eastern": 0, "Central": 1, "Mountain": 2, "Pacific": 3}

HTML_CACHE: dict[str, str] = {}
TABLE_CACHE: dict[str, list[pd.DataFrame]] = {}
PDF_CACHE: dict[str, str] = {}


def get_html(url: str) -> str:
    if url not in HTML_CACHE:
        response = requests.get(url, headers=HEADERS, timeout=30)
        response.raise_for_status()
        HTML_CACHE[url] = response.text
    return HTML_CACHE[url]


def get_tables(url: str) -> list[pd.DataFrame]:
    if url not in TABLE_CACHE:
        TABLE_CACHE[url] = pd.read_html(io.StringIO(get_html(url)))
    return TABLE_CACHE[url]


def get_pdf_text(url: str) -> str:
    if PdfReader is None:
        raise ModuleNotFoundError("pypdf is not installed")
    if url not in PDF_CACHE:
        content = requests.get(url, headers=HEADERS, timeout=30).content
        reader = PdfReader(io.BytesIO(content))
        PDF_CACHE[url] = "\n".join(page.extract_text() or "" for page in reader.pages)
    return PDF_CACHE[url]


def clean_player_name(name: str) -> str:
    name = re.sub(r"^\d+\s+", "", str(name).strip())
    name = re.sub(r"\s+[A-Z](?:/[A-Z])?$", "", name)
    return name.strip()


def normalize_team_name(name: str) -> str:
    name = re.sub(r"\s*\(\d+-\d+\)\s*$", "", str(name).strip())
    name = name.replace(".", "").replace("'", "").replace("&", "and")
    name = re.sub(r"\s+", " ", name)
    return name.lower()


def flatten_column(column) -> str:
    if isinstance(column, tuple):
        parts = []
        for part in column:
            part = str(part).strip()
            if not part or "Unnamed:" in part:
                continue
            parts.append(part)
        return " ".join(parts)
    return str(column).strip()


def parse_money(text: str) -> int:
    text = text.strip().replace("$", "").replace(",", "")
    if text.endswith("M"):
        return int(float(text[:-1]) * 1_000_000)
    if text.endswith("K"):
        return int(float(text[:-1]) * 1_000)
    return int(float(text))


def get_top_players(espn_url: str) -> list[dict[str, float | str]]:
    tables = get_tables(espn_url)
    names = tables[0]["Name"].astype(str).tolist()
    stats = tables[1].copy()
    stats["Player"] = [clean_player_name(name) for name in names[: len(stats)]]
    stats = stats[stats["Player"].str.lower() != "total"].copy()
    stats["PTS"] = stats["PTS"].astype(float)
    stats["TO"] = stats["TO"].astype(float)
    stats["FG%"] = stats["FG%"].astype(float)
    stats = stats.sort_values("PTS", ascending=False).head(3)

    players = []
    for _, row in stats.iterrows():
        players.append(
            {
                "Player": row["Player"],
                "FG%": float(row["FG%"]),
                "TO": float(row["TO"]),
                "PTS": float(row["PTS"]),
            }
        )
    return players


def get_nil_budget(on3_url: str, fallback: int) -> int:
    soup = BeautifulSoup(get_html(on3_url), "html.parser")
    for dt in soup.find_all("dt"):
        if dt.get_text(" ", strip=True) == "Total NIL":
            dd = dt.find_next_sibling("dd")
            if dd:
                return parse_money(dd.get_text(" ", strip=True))
    return fallback


def get_teamrankings_value(url: str, team_name: str) -> float:
    table = get_tables(url)[0]

    year_columns = [column for column in table.columns if re.fullmatch(r"\d{4}", str(column))]
    if year_columns:
        value_column = year_columns[0]
    elif "Rating" in table.columns:
        value_column = "Rating"
    elif "Value" in table.columns:
        value_column = "Value"
    else:
        raise ValueError(f"Could not find value column on {url}")

    target = normalize_team_name(team_name)
    team_series = table["Team"].astype(str).map(normalize_team_name)
    match = table[team_series == target]

    if match.empty:
        match = table[team_series.str.startswith(target)]

    if match.empty:
        raise ValueError(f"Could not find {team_name} on {url}")

    return float(match.iloc[0][value_column])


def get_home_away_win_pct(team_slug: str) -> tuple[float, float]:
    url = f"https://www.teamrankings.com/ncaa-basketball/team/{team_slug}"
    tables = get_tables(url)
    schedule = None

    for table in tables:
        columns = [str(column) for column in table.columns]
        if "Location" in columns and "Result" in columns:
            schedule = table
            break

    if schedule is None:
        raise ValueError(f"Could not find schedule table for {team_slug}")

    home_games = schedule[schedule["Location"].astype(str) == "Home"]
    away_games = schedule[schedule["Location"].astype(str) == "Away"]

    home_wins = home_games["Result"].astype(str).str.startswith("W").sum()
    away_wins = away_games["Result"].astype(str).str.startswith("W").sum()

    home_pct = round(home_wins / len(home_games), 3) if len(home_games) else 0.0
    away_pct = round(away_wins / len(away_games), 3) if len(away_games) else 0.0
    return home_pct, away_pct


def get_wiki_attendance(url: str, team_name: str) -> float:
    target = normalize_team_name(team_name)

    for table in get_tables(url):
        flat_columns = [flatten_column(column).lower() for column in table.columns]

        if "team" in flat_columns and "average" in flat_columns:
            team_column = table.columns[flat_columns.index("team")]
            average_column = table.columns[flat_columns.index("average")]
            names = table[team_column].astype(str).map(normalize_team_name)
            match = table[names == target]
            if not match.empty:
                return float(str(match.iloc[0][average_column]).replace(",", ""))

        for row_index in range(min(3, len(table))):
            header = [str(value).strip().lower() for value in table.iloc[row_index].tolist()]
            if "team" not in header or "average" not in header:
                continue

            team_index = header.index("team")
            average_index = header.index("average")

            for data_index in range(row_index + 1, len(table)):
                row = table.iloc[data_index].tolist()
                team_value = str(row[team_index]).strip()
                average_value = str(row[average_index]).strip()

                if team_value in {"", "nan", "Team"}:
                    continue
                if average_value in {"", "nan", "Average"}:
                    continue

                if normalize_team_name(team_value) == target:
                    return float(average_value.replace(",", ""))

    raise ValueError(f"Could not find attendance for {team_name} on {url}")


def get_michigan_attendance(pdf_url: str) -> float:
    text = get_pdf_text(pdf_url)
    match = re.search(r"Home games-Avg/Game\s+14-([0-9,]+)", text)
    if not match:
        raise ValueError("Could not find Michigan attendance in PDF")
    return float(match.group(1).replace(",", ""))


def get_nebraska_attendance(api_url: str) -> float:
    response = requests.get(api_url, headers=HEADERS, timeout=30)
    response.raise_for_status()
    data = response.json()["data"]
    home_attendance = []

    for game in data:
        if game.get("neutral_site"):
            continue

        attendance = game.get("attendance")
        if not attendance:
            continue

        for competitor in game.get("competitors", []):
            if competitor.get("teamId") == 609686 and competitor.get("homeContest"):
                home_attendance.append(attendance)
                break

    return round(sum(home_attendance) / len(home_attendance), 2)


def get_stjohns_attendance(pdf_url: str) -> float:
    text = get_pdf_text(pdf_url)
    match = re.search(r"Avg Per Date\s+\d+-([0-9,]+)", text)
    if not match:
        raise ValueError("Could not find St. John's attendance in PDF")
    return float(match.group(1).replace(",", ""))


def get_uconn_attendance(pdf_url: str) -> float:
    text = get_pdf_text(pdf_url)
    match = re.search(r"Home games-Avg/Game\s+\d+-([0-9,]+)", text)
    if not match:
        raise ValueError("Could not find UConn attendance in PDF")
    return float(match.group(1).replace(",", ""))


def get_villanova_attendance(page_url: str) -> float:
    html = get_html(page_url)
    match = re.search(r'headers="team-attendance team-team">(\d+)-([\d,]+)<', html)
    if not match:
        raise ValueError("Could not find Villanova attendance on page")
    return float(match.group(2).replace(",", ""))


def get_attendance(team: dict) -> float:
    try:
        if team["attendance_type"] == "wiki":
            return get_wiki_attendance(team["attendance_url"], team["team"])
        if team["attendance_type"] == "michigan_pdf":
            return get_michigan_attendance(team["attendance_url"])
        if team["attendance_type"] == "nebraska_api":
            return get_nebraska_attendance(team["attendance_url"])
        if team["attendance_type"] == "stjohns_pdf":
            return get_stjohns_attendance(team["attendance_url"])
        if team["attendance_type"] == "uconn_pdf":
            return get_uconn_attendance(team["attendance_url"])
        if team["attendance_type"] == "villanova_html":
            return get_villanova_attendance(team["attendance_url"])
    except Exception:
        pass

    return float(team["attendance_fallback"])


def get_avg_time_zones(conference: str, team_name: str, home_zone: str) -> float:
    numbers = []
    home_number = TIME_ZONE_NUMBER[home_zone]

    for other_team, other_zone in CONFERENCE_TIME_ZONES[conference].items():
        if other_team == team_name:
            continue
        numbers.append(abs(home_number - TIME_ZONE_NUMBER[other_zone]))

    return round(sum(numbers) / len(numbers), 2)


def build_rows() -> list[dict]:
    rows = []
    offensive_url = "https://www.teamrankings.com/ncaa-basketball/stat/offensive-efficiency"
    defensive_url = "https://www.teamrankings.com/ncaa-basketball/stat/defensive-efficiency"
    sos_url = "https://www.teamrankings.com/ncaa-basketball/ranking/schedule-strength-by-other"

    for conference in CONFERENCE_ORDER:
        conference_teams = [team for team in TEAM_DATA if team["conference"] == conference]

        for team in conference_teams:
            players = get_top_players(team["espn"])
            nil_budget = get_nil_budget(team["on3"], team["nil_fallback"])
            offensive_efficiency = get_teamrankings_value(offensive_url, team["tr_name"])
            defensive_efficiency = get_teamrankings_value(defensive_url, team["tr_name"])
            strength_of_schedule = get_teamrankings_value(sos_url, team["tr_name"])
            home_win_pct, away_win_pct = get_home_away_win_pct(team["tr_slug"])
            avg_home_attendance = get_attendance(team)
            attendance_pct = round(avg_home_attendance / team["capacity"] * 100, 2)
            avg_time_zones = get_avg_time_zones(team["conference"], team["team"], team["time_zone"])

            for player in players:
                points = float(player["PTS"])
                turnovers = float(player["TO"])
                rows.append(
                    {
                        "Conference": team["conference"],
                        "Team": team["team"],
                        "Player": player["Player"],
                        "FG%": float(player["FG%"]),
                        "TO": turnovers,
                        "PTS": points,
                        "Attendance": team["capacity"],
                        "NIL_Budget": nil_budget,
                        "Travel_Miles": team["travel_miles"],
                        "Travel_Stress": team["travel_stress"],
                        "Efficiency_Score": points / (turnovers + 1),
                        "Conference_Rank": team["rank"],
                        "Offensive_Efficiency": offensive_efficiency,
                        "Defensive_Efficiency": defensive_efficiency,
                        "Strength_Of_Schedule": strength_of_schedule,
                        "Avg_Home_Attendance": avg_home_attendance,
                        "Attendance_Pct_Capacity": attendance_pct,
                        "Home_Win_Pct": home_win_pct,
                        "Away_Win_Pct": away_win_pct,
                        "Avg_Road_Time_Zones_Crossed": avg_time_zones,
                    }
                )

    return rows


def write_csv(rows: list[dict]) -> None:
    with OUTPUT_PATH.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    rows = build_rows()
    write_csv(rows)
    print(f"Wrote {len(rows)} rows to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
