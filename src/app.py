"""Interactive IPL dashboard. Run with streamlit run src/app.py."""

import plotly.express as px
import streamlit as st

from ipl import analytics as stats
from ipl.data import load
from ipl.model import train_model, forecast

st.set_page_config(page_title="IPL | Matchbook", layout="wide")
TEAL = "#007B72"
BLUE = "#3258A0"


@st.cache_data(show_spinner="Scoring the IPL archive…")
def archive():
    return load()


def chart(fig):
    fig.update_layout(margin={"l": 8, "r": 8, "t": 12, "b": 8}, height=345)
    st.plotly_chart(fig, width="stretch", config={"displaylogo": False})


def table(frame):
    st.dataframe(frame, hide_index=True, width="stretch")


def summary(m, p):
    records = stats.seasons(m)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Matches", len(m))
    c2.metric("Chase wins", records.chase_wins.sum())
    c3.metric("200+ matches", records.high.sum())
    c4.metric("Super Over matches", records.super_overs.sum())
    left, right = st.columns(2)
    with left:
        st.subheader("First innings average")
        fig = px.line(
            records,
            x="year",
            y="mean_first",
            markers=True,
            color_discrete_sequence=[TEAL],
            labels={"year": "Season", "mean_first": "Runs"},
        )
        fig.update_xaxes(type="category")
        chart(fig)
        st.caption("Decided matches without an adjusted result.")
    with right:
        st.subheader("Matches with a 200+ innings")
        fig = px.bar(
            records,
            x="year",
            y="high",
            color_discrete_sequence=[BLUE],
            labels={"year": "Season", "high": "Matches"},
        )
        fig.update_xaxes(type="category")
        chart(fig)
    st.subheader("Season records")
    table(records)
    st.caption("Chase wins exclude regulation ties. Decided includes tie-break winners.")
    st.subheader("Batting and bowling trends")
    rates = stats.scoring_rates(p)
    metric = st.radio(
        "Season metric", ["strike_rate", "economy", "balls_per_wicket"], horizontal=True
    )
    fig = px.line(rates, x="year", y=metric, markers=True, color_discrete_sequence=[TEAL])
    fig.update_xaxes(type="category")
    chart(fig)
    st.caption(
        "Pooled across regular innings, including partial games. Economy measures runs charged per six legal deliveries."
    )
    st.subheader("Orange & Purple Caps")
    table(stats.caps(p))
    st.caption("Regular innings including playoffs. Equal leaders are listed together.")


def teams(m):
    st.subheader("Head-to-head wins")
    matrix = stats.head_to_head(m)
    names = {t: "".join(word[0] for word in t.split()) for t in matrix}
    names.update(
        {
            "Sunrisers Hyderabad": "SRH",
            "Punjab Kings": "PBKS",
            "Deccan Chargers": "DCH",
            "Rising Pune Supergiant": "RPS",
        }
    )
    fig = px.imshow(
        matrix.rename(columns=names),
        text_auto=True,
        color_continuous_scale="Teal",
        labels={"x": "Opponent", "y": "Winner", "color": "Wins"},
        aspect="auto",
    )
    fig.update_layout(height=530, margin={"t": 20, "b": 10})
    st.plotly_chart(fig, width="stretch")
    st.caption(
        "Read across each row for wins against the column team. Includes tie-break decisions."
    )
    st.subheader("Chasing targets of 200 or more")
    st.caption(
        "Excludes adjusted results, regulation ties and unfinished games. Compare attempts alongside win rates."
    )
    table(stats.chases(m))


def players(p):
    board = stats.leaderboard(p)
    key = st.radio("Rank by", ["runs", "wickets"], horizontal=True)
    top = board.nlargest(12, key)
    chart(
        px.bar(
            top.sort_values(key),
            x=key,
            y="player",
            orientation="h",
            color_discrete_sequence=[TEAL],
            labels={"player": "", "runs": "Runs", "wickets": "Wickets"},
        )
    )
    chosen = st.multiselect(
        "Compare players",
        board.player.tolist(),
        default=top.player.head(2).tolist(),
        max_selections=6,
    )
    table(board[board.player.isin(chosen)])
    st.caption(
        "Strike rate is runs per 100 balls faced. Economy is runs conceded per six legal balls. Blank rates have no denominator."
    )
    if chosen:
        trend = stats.leaderboard(p[p.player.isin(chosen)], True)
        fig = px.line(trend, x="year", y=key, color="player", markers=True)
        fig.update_xaxes(dtick=1)
        chart(fig)
    with st.expander("All player records"):
        table(board.sort_values(key, ascending=False))


def events(m):
    cols = ["date", "first", "score1", "second", "score2", "winner", "venue"]
    st.subheader("Super Overs")
    table(m[m.tiebreak.ne("")][[*cols, "tiebreak"]])
    st.caption("Tie-break innings are shown in order, including repeat Super Overs.")
    st.subheader("High-scoring matches")
    table(stats.high_scores(m)[cols].sort_values("date", ascending=False))
    st.subheader("Most appointed on-field umpires")
    st.caption("Frequency of appointments measures workload. It cannot establish favoritism.")
    counts = stats.umpires(m)
    top = counts.groupby("umpires").appointments.sum().nlargest(8)
    chart(px.bar(top.reset_index(), x="umpires", y="appointments", color_discrete_sequence=[BLUE]))
    trend = counts[counts.umpires.isin(top.index[:4])]
    fig = px.line(trend, x="year", y="appointments", color="umpires", markers=True)
    fig.update_xaxes(dtick=1)
    chart(fig)


def predictions(m):
    results, model, history = train_model(m)
    st.subheader("Pre-toss match forecast")
    st.caption(
        f"Uses results through {m.date.max()}. Choose two teams from the latest season. Assumes a decided match."
    )
    active = m[m.year == m.year.max()]
    options = sorted(set(active.a) | set(active.b))
    left, right = st.columns(2)
    a = left.selectbox("Team A", options)
    b = right.selectbox("Team B", [t for t in options if t != a])
    prob = forecast(model, history, a, b)
    left.metric(a, f"{prob:.1%}")
    right.metric(b, f"{1 - prob:.1%}")
    st.progress(prob)
    st.caption(
        "The bar shows Team A's chance of winning based on the last 10 results for each team."
    )
    st.subheader("Historical forecasts by season")
    st.caption(
        "The model learned from 2008–2022 matches. We compare predictions with actual winners from 2023–2026."
    )
    year = st.selectbox("Evaluation season", ["All", *sorted(results.year.unique(), reverse=True)])
    view = results if year == "All" else results[results.year == year]
    one, two, three = st.columns(3)
    one.metric("Matches", len(view))
    two.metric("Accuracy", f"{view.correct.mean():.1%}")
    three.metric("Correct picks", int(view.correct.sum()))
    st.caption("Accuracy is the percentage of correct predictions. A random guess averages 50%.")
    cols = ["date", "a", "b", "prob_a", "pick", "winner", "correct"]
    st.write("**Finals · predicted and actual champions**")
    table(view[view.final][cols].iloc[::-1])
    st.write("**All evaluated matches**")
    table(view[cols].iloc[::-1])
    st.download_button(
        "Download forecasts", view[cols].to_csv(index=False), "forecasts.csv", "text/csv"
    )


m, p = archive()
st.sidebar.title("Matchbook")
st.sidebar.caption("INDIAN PREMIER LEAGUE")
page = st.sidebar.radio(
    "Explore", ["Season overview", "Teams", "Players", "Match records", "Predictions"]
)
if page != "Predictions":
    start, end = st.sidebar.slider(
        "Seasons", int(m.year.min()), int(m.year.max()), (int(m.year.min()), int(m.year.max()))
    )
    m = m[m.year.between(start, end)]
    p = p[p.year.between(start, end)]
    st.caption(f"IPL   /   {start} – {end}")
st.title(page)
st.sidebar.markdown(
    "Data from [Cricsheet](https://cricsheet.org/downloads/) · [ODC-By 1.0](https://opendatacommons.org/licenses/by/1-0/)"
)
if page == "Season overview":
    summary(m, p)
elif page == "Teams":
    teams(m)
elif page == "Players":
    players(p)
elif page == "Match records":
    events(m)
else:
    predictions(m)
