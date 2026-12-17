"""Save the tables used in the project report as CSV files."""

from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from ipl import analytics
from ipl.data import load
from ipl.model import train_model

matches, players = load()
results, model, history = train_model(matches)

print("Matches evaluated:", len(results))
print("Correct predictions:", results.correct.sum())
print(f"Accuracy: {results.correct.mean():.2%}")
print(results[results.final][["year", "a", "b", "prob_a", "winner"]].to_string(index=False))

seasons = analytics.seasons(matches).merge(analytics.scoring_rates(players), on="year")
accuracy = results.groupby("year")["correct"].mean()
seasons["accuracy"] = seasons["year"].map(accuracy)

tables = {
    "seasons": seasons,
    "caps": analytics.caps(players),
    "players": analytics.leaderboard(players),
    "player_seasons": analytics.leaderboard(players, True),
    "chases": analytics.chases(matches),
    "umpires": analytics.umpires(matches),
    "head_to_head": analytics.head_to_head(matches).reset_index(),
    "matches": matches.drop(columns="umpires"),
    "forecasts": results[["id", "year", "date", "final", "a", "b", "form_difference",
                          "prob_a", "pick", "winner", "correct"]],
}

Path("reports").mkdir(exist_ok=True)
with ZipFile("reports/analysis.zip", "w", ZIP_DEFLATED) as archive:
    for name, table in tables.items():
        archive.writestr(name + ".csv", table.to_csv(index=False))
