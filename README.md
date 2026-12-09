# Cross-Era NFL Simulator

Pick any two NFL team-seasons from 1920 to 2026 (say, the 1985 Bears vs the 2007 Patriots) and simulate the game 10,000 times. A companion to the [Cross-Era College Football Simulator](https://zachzc3.github.io/cfb-cross-era-sim/), with the same look.

Live: https://zachzc3.github.io/nfl-cross-era-sim/

## Tabs

- **Head to head** (`#sim/KC-2023/SF-1989/n`): scoreboard, win odds, projected spread and total, a histogram of the 10,000 margins, a tale of the tape and the best team-seasons by Elo. Site (neutral or either team at home) and model (Elo, points rating or a blend) can be switched. Every matchup has its own link.
- **Elo by team** (`#elo/KC,NE,SF/1920-2026`): up to three franchises game by game, with each one's best (★) and worst (▼) Elo and its titles (◆) in the seasons shown; hover for each game.
- **Team history** (`#team/GB`): all-time and playoff records, titles, Super Bowls and every season with its record, points, offense and defense ratings, Elo and finish.
- **Season** (`#season/MIA/1972`): every game with the pregame Elo win chance and the Elo change, plus that season's whole league ranked by Elo.
- **Playoffs & Super Bowl** (`#playoffs`): every champion since 1920 (NFL by standings through 1931, title games after, AAFC 1946–49, AFL 1960–69, Super Bowls from the 1966 season), sortable by the champion's Elo, and each franchise's titles, Super Bowls and playoff record.
- **Upsets** (`#upsets`): the 100 biggest upsets by the winner's pregame Elo chance, by team, span or playoffs only, and the share of games won by the Elo underdog each season.

## Data

| Source | Used for | License |
| --- | --- | --- |
| FiveThirtyEight, [`nfl_elo.csv`](https://github.com/fivethirtyeight/data/tree/master/nfl-elo) (the Internet Archive's copy of March 2025, since the original link now redirects) | Game dates, teams, scores, neutral-site and playoff flags, 1920–2022 | CC BY 4.0 |
| [nflverse-data](https://github.com/nflverse/nflverse-data) `schedules` release, `games.csv` | The same fields for 2023 on (and a check of 1999–2022: all 6,421 games match 538's scores) | CC BY 4.0 |
| Wikipedia | Franchise names by season | CC BY-SA |

538's own Elo columns and nflverse's betting-line columns are not read: Elo is computed here. Raw downloads live in `raw/` (git-ignored). Pro-Football-Reference is used only to check numbers, never as data.

```
mkdir raw
curl -L -o raw/nfl_elo.csv "https://web.archive.org/web/20250306125358id_/https://projects.fivethirtyeight.com/nfl-api/nfl_elo.csv"
curl -L -o raw/games.csv "https://github.com/nflverse/nflverse-data/releases/download/schedules/games.csv"
python -I scripts/build.py raw .
```

`scripts/build.py` writes `games.json` (every game: season, date, home, away, scores, neutral, playoff round, both teams' Elo before and after, home win chance), `seasons.json` (every team-season), `champions.json`, `teams.json` and `meta.json`. `scripts/franchises.py` holds franchise names by season, colours and leagues. After changing any `.json` file, bump `DATA_V` near the top of `index.html`.

## How the ratings are built

- **Elo**: every team starts at 1500 in 1920 (AAFC teams in 1946 and AFL teams in 1960 at 1500 in their own leagues); later expansion teams start at 1300. K = 20 with 538's margin-of-victory multiplier, 48 Elo of home field, and a third of the way back to 1505 each offseason. The Ravens start from the 1995 Browns' rating; the 1999 Browns start fresh.
- **Points rating**: per season, a ridge fit of every team's points scored and allowed, adjusted for opponent and home field, margins capped at 35. Offense and defense are points per game better than an average team that season.
- **Simulation**: the Elo spread is the Elo gap × 0.044 points (1 point ≈ 22.6 Elo), fitted to all games since 1950; the blend averages it with the points-rating spread. Margins are drawn from a normal curve with the residual spread of real results since 1950 (13.9 points).

**Caveat:** every rating measures a team against its own league that season, so comparing eras assumes the average team stayed equally good. 2026 data runs through games of December 7, 2026.

## Next steps

Features of the college site still to build for the NFL:

1. **Coaches and a coaching family tree**: head coaches by season (nflverse schedules name them from 1999; Wikipedia's team season articles before that), Elo by coach, and mentor trees from coaches' Wikipedia articles.
2. **Draft**: every pick from Wikipedia's yearly NFL Draft articles (not nflverse's draft file, which comes from Pro-Football-Reference).
3. **Stadiums and home-field advantage**: stadiums by season from Wikipedia, home-field Elo by team, stadium and era, a stadium map.
4. **Rivalries**: series records, streaks and upsets for the big rivalries, and division rivalries.
5. **Schedules**: strength of schedule from opponents' Elo.
6. **Fanbase**: Wikipedia page views and openly licensed survey data only.
7. **Team twins**: the most similar team-seasons from other eras, as on the college site.
8. Retro playoffs and what-ifs (for example, a 14-team field in every season).

Not affiliated with the NFL.
