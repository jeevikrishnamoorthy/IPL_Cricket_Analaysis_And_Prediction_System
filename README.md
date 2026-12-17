<<<<<<< HEAD
# IPL Cricket Analysis and Prediction

This beginner data science project explores IPL team and player performance from 2008 to 2026. It asks whether recent results help predict the next winner.

## Run the application

Install Python 3.13. Extract the ZIP and open PowerShell in the folder containing this README.

**Step 1.** Create a Python environment and install the four libraries. Skip this step if the environment is already set up.

~~~powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
~~~

**Step 2.** Start the dashboard.

~~~powershell
.\.venv\Scripts\python.exe -m streamlit run src/app.py
~~~

**Step 3.** Open the address printed in PowerShell, usually [localhost:8501](http://localhost:8501). Use the sidebar to choose a page and season. Press Ctrl+C to stop the app.

To recreate the nine CSV tables in reports/analysis.zip, run this optional command.

~~~powershell
.\.venv\Scripts\python.exe src/report.py
~~~

## Project report

### 1. Prepare the data

The [Cricsheet IPL archive](https://cricsheet.org/downloads/) in data/ipl.zip contains 1,243 JSON files with match details and ball-by-ball records. The script src/ipl/data.py creates two Pandas tables. One contains match results and the other contains player totals for each game.

- Use the match date to identify the season. Combine renamed teams such as Kings XI Punjab and Punjab Kings.
- Use player IDs to distinguish people with the same name.
- Keep missing second innings scores blank. Leave nine matches without a winner out of prediction, but keep their recorded player statistics.
- Use the recorded tie-break winner for tied matches. Keep Super Over runs and wickets separate from regular player totals.

### 2. Explore the data

The functions in src/ipl/analytics.py group the data by season, team and player. The Streamlit dashboard in src/app.py displays Plotly charts and tables.

- **Season overview** compares average scores and matches reaching 200 using line and bar charts. Orange and Purple Cap tables show each season's highest run scorer and leading wicket taker, including playoffs.
- **Teams** shows head-to-head wins in a heatmap. For large chases, a first innings score of 199 sets a target of 200. The comparison excludes adjusted results, ties and unfinished matches.
- **Players** compares runs, wickets, strike rate and economy. Strike rate means runs per 100 balls faced. Economy means runs charged to a bowler per six legal deliveries. Run-outs do not count as bowler wickets.
- **Match records** covers Super Overs, games with at least one innings of 200 or more and umpire appointments. Appointment frequency measures workload. Fan preferences are unavailable.

### 3. Predict the winner

The **Predictions** page uses scikit-learn logistic regression in src/ipl/model.py. It estimates the probability that Team A wins.

1. Sort matches by date. Calculate each team's win rate from its last ten decided matches. Use fewer games when necessary and start new teams at 50%.
2. Subtract Team B's win rate from Team A's. Seven wins versus four wins in ten games gives 0.70 minus 0.40, or 0.30. This difference is the model's input.
3. Add the current result to team history only after calculating the input. This keeps the answer out of the prediction.
4. Train on 2008–2022 and evaluate on 2023–2026. The model stays fixed while team histories update after each game. Equal win rates give each side a 50% chance. For accuracy calculations an exact tie picks the alphabetically first team.

**Accuracy was 50.69%** (146 correct predictions out of 288). In the 2024 final, the model gave Kolkata Knight Riders a 50.94% chance and they won. In the 2026 final, it gave Gujarat Titans the same chance, but Royal Challengers Bengaluru won.

The result is close to random guessing. Recent form alone gives little guidance. A future project could add venue and squad information to see whether accuracy improves.

## Findings

| Measure | 2008 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|
| Recorded matches | 58 | 71 | 74 | 74 |
| At least one 200+ innings | 7 | 27 | 34 | 39 |
| Mean first innings runs, decided and unadjusted | 161.9 | 189.6 | 190.9 | 195.1 |
| Batting strike rate | 128.98 | 150.59 | 152.55 | 156.34 |
| Bowling economy | 8.10 | 9.42 | 9.51 | 9.77 |
| Legal balls per credited wicket | 21.44 | 19.64 | 19.89 | 19.96 |

**Scoring environment.** Across the archive, 224 matches reached 200. The share rose from 7/58 in 2008 to 39/74 in 2026. Bowlers conceded more per over in 2026 while taking wickets more frequently than in 2008. For fantasy shortlists, compare economy against the same season and check wicket frequency separately. These aggregates cannot isolate the effects of rules, grounds or player selection.

**High chases.** Punjab Kings led with 11 successful chases in 29 attempts at targets of at least 200 (37.9%). Rajasthan Royals won 7/23 (30.4%) and Mumbai Indians 8/27 (29.6%). Even Punjab lost most attempts. Check recent seasons before applying a franchise record to a changed squad.

**Individual performance.** V Kohli led with 9,336 runs, followed by RG Sharma with 7,329. Kohli scored 973 in 2016 alone. YS Chahal took 233 credited wickets at 8.05 runs per over. B Kumar took 226 at 7.71. The latter comparison illustrates why wicket totals and economy should be assessed together. Career totals also reflect playing time.

**Close finishes and officials.** Sixteen matches went to Super Overs. Four occurred in 2020, including a repeat Super Over between Punjab and Mumbai. AK Chaudhary and S Ravi shared the most on-field appointments with 131 each.


Data credit goes to [Cricsheet](https://cricsheet.org/) under the [Open Data Commons Attribution License 1.0](https://opendatacommons.org/licenses/by/1-0/). The original license is included in data/ipl.zip.
=======
# IPL_Cricket_Analaysis_And_Prediction_System
IPL_Cricket_Analaysis_And_Prediction_System
>>>>>>> 49b97a53f45b0cddb6570a82a69fb666e9d633cc
