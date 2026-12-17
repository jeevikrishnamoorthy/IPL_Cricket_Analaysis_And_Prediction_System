"""Normalize the pinned Cricsheet snapshot into match and player facts."""

import json
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from zipfile import ZipFile

import pandas as pd

SOURCE = Path(__file__).resolve().parents[2] / "data/ipl.zip"
RENAMES = {
    "Kings XI Punjab": "Punjab Kings",
    "Delhi Daredevils": "Delhi Capitals",
    "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
    "Rising Pune Supergiants": "Rising Pune Supergiant",
}
CREDIT = {"bowled", "caught", "caught and bowled", "lbw", "stumped", "hit wicket"}
FIELDS = ["runs", "faced", "fours", "sixes", "balls", "conceded", "wickets"]


def team(name):
    return RENAMES.get(name, name)


def score_ball(ball, stats):
    """Update batting and bowling counters and return team runs."""
    extras = ball.get("extras", {})
    runs = ball["runs"]
    bat = stats[ball["batter"]]
    bowl = stats[ball["bowler"]]
    bat["runs"] += runs["batter"]
    bat["faced"] += int("wides" not in extras)
    for value, key in [(4, "fours"), (6, "sixes")]:
        bat[key] += int(runs["batter"] == value and not runs.get("non_boundary"))
    bowl["balls"] += int("wides" not in extras and "noballs" not in extras)
    bowl["conceded"] += runs["batter"] + extras.get("wides", 0) + extras.get("noballs", 0)
    bowl["wickets"] += sum(w["kind"] in CREDIT for w in ball.get("wickets", []))
    return runs["total"]


def parse_match(mid, doc):
    info = doc["info"]
    day = date.fromisoformat(info["dates"][0])
    outcome = info["outcome"]
    winner = team(outcome.get("winner") or outcome.get("eliminator"))
    a, b = sorted(map(team, info["teams"]))
    if (
        a == b
        or winner not in (a, b, None)
        or (not winner and outcome.get("result") != "no result")
    ):
        raise ValueError(f"Invalid participants or outcome in {mid}")
    stats = defaultdict(Counter)
    regular, extra = [], []
    for innings in doc["innings"]:
        penalty = innings.get("penalty_runs", {})
        total = penalty.get("pre", 0) + penalty.get("post", 0)
        super_over = innings.get("super_over", False)
        for over in innings["overs"]:
            for ball in over["deliveries"]:
                if super_over:
                    total += ball["runs"]["total"]
                else:
                    total += score_ball(ball, stats)
        score = (team(innings["team"]), total)
        if super_over:
            extra.append(score)
        else:
            regular.append(score)
    if not 1 <= len(regular) <= 2 or any(t not in (a, b) for t, _ in regular):
        raise ValueError(f"Invalid innings in {mid}")
    first, score1 = regular[0]
    second, score2 = regular[1] if len(regular) == 2 else (None, None)
    match = {
        "id": mid,
        "date": day.isoformat(),
        "year": day.year,
        "a": a,
        "b": b,
        "winner": winner,
        "final": info["event"].get("stage") == "Final",
        "venue": info.get("venue", "Unknown"),
        "umpires": info.get("officials", {}).get("umpires", []),
        "first": first,
        "second": second,
        "score1": score1,
        "score2": score2,
        "adjusted": bool(outcome.get("method")),
        "tie": outcome.get("result") == "tie",
        "tiebreak": " · ".join(f"{t} {s}" for t, s in extra),
    }
    # Use registry IDs because different players can share a name.
    people = info["registry"]["people"]
    players = [
        (mid, day.year, people[name], name, *(values[k] for k in FIELDS))
        for name, values in stats.items()
    ]
    return match, players


def load(path=SOURCE):
    """Read the JSON files and create match and player tables."""
    matches, players = [], []
    with ZipFile(path) as archive:
        for name in sorted(archive.namelist()):
            if name.endswith(".json"):
                match, rows = parse_match(Path(name).stem, json.loads(archive.read(name)))
                matches.append(match)
                players.extend(rows)
    m = pd.DataFrame(matches).sort_values(["date", "id"]).reset_index(drop=True)
    m["score2"] = m.score2.astype("Int64")
    p = pd.DataFrame(players, columns=["id", "year", "pid", "name", *FIELDS])
    names = p.drop_duplicates("pid").set_index("pid").name
    labels = names.where(~names.duplicated(False), names + " (" + names.index + ")")
    p["player"] = p.pid.map(labels)
    if m.id.duplicated().any() or p.duplicated(["id", "pid"]).any():
        raise ValueError("Duplicate match or player records")
    return m, p
