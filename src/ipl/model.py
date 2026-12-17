"""Predict a winner using each team's last ten results."""

import pandas as pd
from sklearn.linear_model import LogisticRegression


def win_rate(results):
    recent = results[-10:]
    if not recent:
        return 0.5
    return sum(recent) / len(recent)


def train_model(matches):
    games = matches.dropna(subset=["winner"]).sort_values(["date", "id"]).copy()
    history = {}
    differences = []

    # Calculate the feature before adding this match's outcome.
    for game in games.itertuples():
        a, b = game.a, game.b
        if a not in history:
            history[a] = []
        if b not in history:
            history[b] = []

        difference = win_rate(history[a]) - win_rate(history[b])
        differences.append(difference)
        history[a].append(int(game.winner == a))
        history[b].append(int(game.winner == b))

    games["form_difference"] = differences
    games["a_won"] = (games["winner"] == games["a"]).astype(int)

    # Learn from older matches and measure accuracy on newer matches.
    training = games[games["year"] <= 2022]
    results = games[games["year"] >= 2023].copy()

    # With no intercept, equal win rates give both teams a 50% chance.
    model = LogisticRegression(fit_intercept=False)
    model.fit(training[["form_difference"]], training["a_won"])

    probabilities = model.predict_proba(results[["form_difference"]])
    results["prob_a"] = probabilities[:, 1]
    results["pick"] = results["a"]
    results.loc[results["prob_a"] < 0.5, "pick"] = results["b"]
    results["correct"] = results["pick"] == results["winner"]
    return results, model, history


def forecast(model, history, a, b):
    difference = win_rate(history[a]) - win_rate(history[b])
    match = pd.DataFrame({"form_difference": [difference]})
    return model.predict_proba(match)[0, 1]
