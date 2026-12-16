# European Football Draws and Home Advantage, 2020–24

Compare full-time results across 7,230 matches in the Premier League, Bundesliga, La Liga, Ligue 1 and Serie A over four complete seasons, from 2020–21 through 2023–24.

- `matches.csv` has one row per match, with the source date, home and away team names, full-time goals and the derived result (`home_win`, `draw` or `away_win`).
- `league_season_summary.csv` has one row per league and season, with team and match counts, outcome counts, outcome rates and a link to the exact source file. `home_minus_away_win_pp` is the home win percentage minus the away win percentage, in percentage points.

Each rate divides the number of matches with that outcome by all matches in the same league and season. Each league season has been checked for a complete double round robin and valid full-time scores. The coverage ends in 2023–24 because the later seasons examined had missing scores in at least one league in the source snapshot. The rates describe observed results. They do not isolate the effect of venue, attendance or team strength.

For example, Premier League teams won 144 of 380 fixtures at home and 153 away in 2020–21, a difference of −2.37 percentage points. Compare those counts with the other league seasons to see how much the gap varies.

Data source: [OpenFootball football.json, CC0 1.0](https://github.com/openfootball/football.json/tree/e6744429ee395bc86f247348c6184bb08d4eb361). This compilation is published under CC0 1.0.

For a worked explanation of how home wins, draws and away wins map to the three outcomes, see [BetBase’s guide to 1X2 results](https://betbase.site/en/guides/betting-markets/1x2-moneyline-betting).

## Reproduce the CSVs

Use Python 3 and Git. From this repository, clone the upstream OpenFootball project at the pinned revision and run the builder:

```sh
git clone https://github.com/openfootball/football.json.git
git -C football.json checkout e6744429ee395bc86f247348c6184bb08d4eb361
python build-kaggle-football.py football.json reproduced
```

Run the notebook with Python, pandas and Matplotlib to recreate the chart from the included match results. The [BetBase methodology](https://betbase.site/en/guides/football/european-football-home-advantage-methodology) provides the formula, worked examples and limitations. See also the [interactive chart](https://www.datawrapper.de/_/UDSbD/) and [Kaggle dataset](https://www.kaggle.com/datasets/betbasesite/european-football-draws-and-home-advantage-202024).

## Test a Poisson model on this data

[`poisson-model-football.ipynb`](poisson-model-football.ipynb) builds the basic Poisson goals model and forecasts 5,171 of these matches, using only earlier results from the same season. Home teams it rated at 70% or more averaged 79.3% in the model and won 67.8% of their matches. The gap had the same sign in all five leagues and all four seasons.

![Model forecasts and real home win rates in seven groups of matches](poisson-calibration.png)

The notebook needs pandas, NumPy and Matplotlib. The data has no odds, so it does not test betting profit. For a worked example with two teams, see [how the Poisson model works](https://betbase.site/en/guides/football/poisson-model-football). The notebook code is MIT licensed.

## Explore examples from this dataset

- [Football Return Fixtures](https://football-return-fixtures.ambercarnation1.chatgpt.site/) compares how the same clubs fared when they swapped venues.
- [Football Outcome Explorer](https://betbase.site/en/tools/football-outcome-explorer) lets you filter home, draw and away rates by league and season. A [copy on Hugging Face](https://gimlak-football-outcome-explorer.static.hf.space/) runs the same app.
- [Zenodo archive](https://zenodo.org/records/24287364) is the citable release, and the [Hugging Face dataset viewer](https://huggingface.co/datasets/gimlak/european-football-draws-home-advantage-2020-24) lets you inspect the rows and aggregates without cloning the repository.
