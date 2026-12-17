"""Descriptive statistics. Rates always use pooled denominators."""

import pandas as pd

from .data import FIELDS


def leaderboard(p, seasonal=False):
    keys = ["year", "player"] if seasonal else ["player"]
    result = p.groupby(keys)[FIELDS].sum().reset_index()
    result["strike_rate"] = 100 * result.runs / result.faced.replace(0, float("nan"))
    result["economy"] = 6 * result.conceded / result.balls.replace(0, float("nan"))
    return result.round(2)


def caps(p):
    board = leaderboard(p, True)

    # Find the highest run and wicket totals in each season.
    rows = []
    for year, group in board.groupby("year"):
        runs = group["runs"].max()
        wickets = group["wickets"].max()
        batters = group.loc[group["runs"] == runs, "player"]
        bowlers = group.loc[group["wickets"] == wickets, "player"]
        rows.append({
            "year": year,
            "Orange": " / ".join(batters),
            "runs": runs,
            "Purple": " / ".join(bowlers),
            "wickets": wickets,
        })
    return pd.DataFrame(rows)


def head_to_head(m):
    decided = m.dropna(subset=["winner"])
    opponent = decided.b.where(decided.a == decided.winner, decided.a)
    teams = sorted(set(m.a) | set(m.b))
    return pd.crosstab(decided.winner, opponent.rename("opponent")).reindex(
        index=teams, columns=teams, fill_value=0
    )


def chases(m):
    # A first innings score of 199 sets a target of 200.
    eligible = m[
        (m.score1 >= 199) & ~m.adjusted & ~m.tie & m.winner.notna() & m.second.notna()
    ].copy()
    eligible["won"] = eligible.winner == eligible.second
    out = (
        eligible.groupby("second")
        .won.agg(attempts="size", wins="sum")
        .rename_axis("team")
        .reset_index()
    )
    out["win_pct"] = (100 * out.wins / out.attempts).round(1)
    return out.sort_values(["win_pct", "attempts"], ascending=False)


def high_scores(m):
    return m[(m.score1 >= 200) | (m.score2 >= 200)]


def umpires(m):
    return m.explode("umpires").groupby(["year", "umpires"]).size().reset_index(name="appointments")


def seasons(m):
    data = m.assign(
        high=m.id.isin(high_scores(m).id),
        chase=(m.second == m.winner) & ~m.tie & m.winner.notna(),
        super_over=m.tiebreak.ne(""),
    )
    out = data.groupby("year").agg(
        matches=("id", "size"),
        high=("high", "sum"),
        chase_wins=("chase", "sum"),
        super_overs=("super_over", "sum"),
        decided=("winner", "count"),
    )
    means = data[data.winner.notna() & ~data.adjusted].groupby("year").score1.mean()
    return out.assign(
        mean_first=means.round(1), champion=data[data.final].set_index("year").winner
    ).reset_index()


def scoring_rates(p):
    """Weight season rates by opportunities, including incomplete matches."""
    totals = p.groupby("year")[FIELDS].sum()
    return (
        pd.DataFrame(
            {
                "strike_rate": 100 * totals.runs / totals.faced,
                "economy": 6 * totals.conceded / totals.balls,
                "balls_per_wicket": totals.balls / totals.wickets,
            }
        )
        .round(2)
        .reset_index()
    )
