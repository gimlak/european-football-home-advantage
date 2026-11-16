"""Build the BetBase Kaggle files from an OpenFootball football.json checkout."""

import argparse
import csv
import json
import subprocess
from collections import Counter
from datetime import date
from pathlib import Path


SEASONS = ('2020-21', '2021-22', '2022-23', '2023-24')
LEAGUES = {
    'en.1': 'Premier League',
    'de.1': 'Bundesliga',
    'es.1': 'La Liga',
    'fr.1': 'Ligue 1',
    'it.1': 'Serie A',
}
SOURCE = 'https://github.com/openfootball/football.json'


def read_league_season(source, revision, season, league_id, league):
    source_path = f'{season}/{league_id}.json'
    matches = json.loads((source / source_path).read_text(encoding='utf-8'))['matches']
    teams = {match[key] for match in matches for key in ('team1', 'team2')}
    expected_teams = 18 if league_id == 'de.1' or (league_id == 'fr.1' and season == '2023-24') else 20
    expected_pairs = {(home, away) for home in teams for away in teams if home != away}
    actual_pairs = {(match['team1'], match['team2']) for match in matches}
    if len(teams) != expected_teams or actual_pairs != expected_pairs or len(matches) != len(expected_pairs):
        raise ValueError(f'{source_path} does not contain a complete double round robin')

    records = []
    for match in matches:
        goals = (match.get('score') or {}).get('ft')
        if not goals or len(goals) != 2 or any(type(goal) is not int or goal < 0 for goal in goals):
            raise ValueError(f'Missing or invalid full-time score in {source_path}: {match}')
        home_goals, away_goals = goals
        match_date = date.fromisoformat(match['date'])
        start_year = int(season[:4])
        if not date(start_year, 7, 1) <= match_date < date(start_year + 1, 7, 1):
            raise ValueError(f'Unexpected date in {source_path}: {match_date}')
        if home_goals == away_goals:
            outcome = 'draw'
        elif home_goals > away_goals:
            outcome = 'home_win'
        else:
            outcome = 'away_win'
        records.append({
            'season': season, 'league_id': league_id, 'league': league,
            'match_date': match_date.isoformat(), 'home_team': match['team1'],
            'away_team': match['team2'], 'home_goals': home_goals,
            'away_goals': away_goals, 'outcome': outcome,
        })

    counts = Counter(record['outcome'] for record in records)
    total = len(records)
    summary = {
        'season': season, 'league_id': league_id, 'league': league,
        'teams': len(teams), 'matches': total, 'home_wins': counts['home_win'],
        'draws': counts['draw'], 'away_wins': counts['away_win'],
        'home_win_pct': f"{100 * counts['home_win'] / total:.4f}",
        'draw_pct': f"{100 * counts['draw'] / total:.4f}",
        'away_win_pct': f"{100 * counts['away_win'] / total:.4f}",
        'home_minus_away_win_pp': f"{100 * (counts['home_win'] - counts['away_win']) / total:.4f}",
        'source_url': f'{SOURCE}/blob/{revision}/{source_path}',
    }
    return sorted(records, key=lambda row: (row['match_date'], row['home_team'])), summary


def write_csv(path, rows):
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    revision = subprocess.check_output(
        ['git', '-C', str(args.source), 'rev-parse', 'HEAD'], text=True,
    ).strip()
    detail, summary = [], []
    for season in SEASONS:
        for league_id, league in LEAGUES.items():
            matches, stats = read_league_season(args.source, revision, season, league_id, league)
            detail.extend(matches)
            summary.append(stats)
    args.output.mkdir(parents=True, exist_ok=True)
    write_csv(args.output / 'matches.csv', detail)
    write_csv(args.output / 'league_season_summary.csv', summary)
    print(f'{len(detail):,} matches across {len(summary)} league seasons. Source commit {revision}.')


if __name__ == '__main__':
    main()
