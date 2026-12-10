# Cross-Era NFL Simulator

Pick any two NFL team-seasons from 1920 to 2026 (say, the 1985 Bears vs the 2007 Patriots) and simulate the game 10,000 times. A companion to the [Cross-Era College Football Simulator](https://zachzc3.github.io/cfb-cross-era-sim/), with the same look.

Live: https://zachzc3.github.io/nfl-cross-era-sim/

## Tabs

- **Head to head** (`#sim/KC-2023/SF-1989/n`): scoreboard, win odds, projected spread and total, a histogram of the 10,000 margins, a tale of the tape and the best team-seasons by Elo. Site (neutral or either team at home) and model (Elo, points rating or a blend) can be switched. Every matchup has its own link.
- **Elo by team** (`#elo/KC,NE,SF/1920-2026`): up to three franchises game by game, with each one's best (★) and worst (▼) Elo and its titles (◆) in the seasons shown; hover for each game.
- **Team history** (`#team/GB`): all-time and playoff records, titles, Super Bowls and every season with its record, points, offense and defense ratings, Elo and finish.
- **Season** (`#season/MIA/1972`): every game with the pregame Elo win chance and the Elo change, plus that season's whole league ranked by Elo.
- **Coaches** (`#coach/Bill_Belichick`): every head coach since 1920 with his regular-season and playoff records, titles, Super Bowls and his teams' average Elo going into his games; every season he coached, who he coached under and which later head coaches worked for him. A sortable table of every head coach.
- **Coaching tree** (`#tree/Sean_McVay`): one zoomable family tree of 541 head coaches, each under his main mentor (the head coach he spent the most seasons with before his first head job, assistant years counting ten times playing years), placed at the year of his first head job with the logo of the team he coached longest. A year slider (with Play) lights up that season's head coaches; tapping a coach traces his line back and lists his protégés. A table ranks the biggest trees.
- **Draft** (`#draft/GB`): all 27,253 picks of every NFL draft since 1936 and the AFL drafts of 1960–66, on a map of the colleges they came from (one circle per college, sized by picks, gold rings for Hall of Famers; tap one to list its players). Filters for team, years, round, position group (QB, RB, WR, TE, OL, DL, LB, DB, K/P) and a toggle for everyone, Pro Bowlers only or Hall of Famers only. Picks can be sorted by position, by draft and pick or by college; tables count picks by position and college and rank the best draft classes.
- **Stadiums** (`#stadiums/Lambeau_Field`, or `#stadiums/GB` for a team): every home stadium since 1920 on one map (156 stadiums, coloured by the team that played there longest, sized by home games, faded once gone), with filters for team, years, roof and regular season or playoffs. A table of stadiums with tenants, opening year, capacity, roof, surface, home record and home edge; home edge by team, by roof and by decade; and a chart of home-field advantage season by season. Tapping a stadium shows its tenants, the names it went by and its best and worst home seasons.
- **Rivalries** (`#rivalries/CHI-GB`, or `#rivalries/GB` for one team's rivals): the 61 NFL rivalries in the Know Rivalry fan surveys, ranked by the rivalry points both fan bases give each other, or every series ranked by games played or by how even it is. Each series shows both fan bases' points, the record, points, playoff record, longest and current streaks, a chart of the series lead game by game, records by decade, the biggest upsets and blowouts, and every meeting with its pregame Elo odds.
- **Schedules** (`#schedules/2023/KC`): strength of schedule for every team-season, measured as the record a league-average team (Elo 1505) would expect against the same opponents at the same sites, beside the classic opponents' combined record. A season's teams ranked and plotted against their win share; one team's schedule game by game with each opponent's pregame Elo, an average team's chance and the team's own chance; the hardest and easiest schedules since 1920; and the toughest roads to a title, by the average Elo of the playoff teams each champion beat. Regular season, or with playoffs.
- **Fanbase** (`#fanbase/1985/PIT`): a model of every team's fans in every U.S. county, for any season since 1920: each county's favourite team on a map (or one team's share, shaded), tap a county for its split; teams ranked by modelled fans, counties and states led; each state's favourite and runner-up; and each team's share of the country's fans season by season. A model built from where teams play and how they have done, not a survey (see below).
- **TV ratings** (`#ratings`): every Super Bowl's audience, household rating and 30-second ad price (I in 1967 to LX in 2026) on one chart, with its matchup; the Super Bowl, AFC title game, Kickoff Game and *Sunday Night Football* season average since 2002; which teams' Super Bowls drew more than their era (each game's viewers against a straight-line trend of the Super Bowls four years either side, averaged per team); the most-watched *Monday Night Football*-package games; the top 20 U.S. broadcasts of all time; and, since 2022, the audience of every game Sports Media Watch's weekly reports give (about 345 games: national windows, prime time, holidays and playoffs), filterable by season and team, with which teams draw the most in the regular season against the typical game of each season.
- **Playoffs & Super Bowl** (`#playoffs`): every champion since 1920 (NFL by standings through 1931, title games after, AAFC 1946–49, AFL 1960–69, Super Bowls from the 1966 season), sortable by the champion's Elo, and each franchise's titles, Super Bowls and playoff record.
- **Upsets** (`#upsets`): the 100 biggest upsets by the winner's pregame Elo chance, by team, span or playoffs only, and the share of games won by the Elo underdog each season.

## Data

| Source | Used for | License |
| --- | --- | --- |
| FiveThirtyEight, [`nfl_elo.csv`](https://github.com/fivethirtyeight/data/tree/master/nfl-elo) (the Internet Archive's copy of March 2025, since the original link now redirects) | Game dates, teams, scores, neutral-site and playoff flags, 1920–2022 | CC BY 4.0 |
| [nflverse-data](https://github.com/nflverse/nflverse-data) `schedules` release, `games.csv` | The same fields for 2023 on (and a check of 1999–2022: all 6,421 games match 538's scores); each stadium's roof from 1999 | CC BY 4.0 |
| Wikipedia | Franchise names by season; head coaches of each team-season (the infobox of every "1985 Chicago Bears season" article); coaching careers (each head coach's infobox) | CC BY-SA |
| Wikipedia | TV audiences: "Super Bowl television ratings" (viewers, household rating and share, 18–49, halftime, ad price for every Super Bowl), "NBC Sunday Night Football" (season averages), "NFL Kickoff Game", "AFC Championship Game", "Monday Night Football" (most-watched games) and "List of most watched television broadcasts in the United States": Nielsen figures as those articles quote them, with their sources there. The NFC title game article lists only one year, so it is left out | `ratings.json`, the TV ratings tab | CC BY-SA 4.0 |
| [Sports Media Watch](https://www.sportsmediawatch.com/category/ratings/) | Game-by-game Nielsen audiences since the 2022 season, read from the site's weekly ratings articles (fetched one at a time through its public WordPress API) | `smw.json`, the TV ratings tab | © Sports Media Watch; not openly licensed. Published, at this project's choice, as individual figures (facts), each credited and linked to its article; the articles themselves are not republished, and `raw/smw` is not committed |
| Wikipedia | Every draft pick (the yearly "1985 NFL draft" articles, with their Pro Bowl marks); Hall of Famers ("List of Pro Football Hall of Fame inductees"); each college's location (the university article's coordinates); each team-season's home stadium (the season article's infobox) and each stadium's location, opening and closing years, capacity and surface (the stadium article) | CC BY-SA |
| [Know Rivalry](https://knowrivalry.com/league/nfl/) (Tyler & Cobbs, fan surveys) | Rivalry points each team's fans give their rivals (the NFL team pages) | CC BY-SA |
| [us-atlas](https://github.com/topojson/us-atlas) `states-10m` (`states.json`) | State outlines on the draft map, from the U.S. Census Bureau | ISC (Census data: public domain) |
| [us-atlas](https://github.com/topojson/us-atlas) `counties-10m` (`counties.json`) | County outlines on the fanbase map (U.S. Census Bureau cartographic boundaries) | ISC (Census data: public domain) |
| U.S. Census Bureau, [county population estimates, vintage 2020](https://www2.census.gov/programs-surveys/popest/datasets/2010-2020/counties/totals/) (`co-est2020-alldata.csv`) | Each county's population (2020), in `fanbase.json` | Public domain (U.S. government work) |
| County population at every census 1920–2020 plus 2024, race and Hispanic origin by county 2000–2024, and residents of each state by state of birth 1920–2024 (`history.json`, `demog.json`, `births.json` from the site owner's [state-migration](https://github.com/zachzc3/state-migration) repo, also used by the [politics](https://zachzc3.github.io/politics/) site) | Fanbase: each season's county population, Hispanic share and transplants, in `fanbase.json` | U.S. Census Bureau tables and ACS microdata, public domain; birthplace 1920–2000 from IPUMS USA census samples (Steven Ruggles, Sarah Flood, Matthew Sobek et al., *IPUMS USA*, Minneapolis, MN: IPUMS, 2026; https://usa.ipums.org), state-level counts only |
| [Wikimedia pageviews](https://wikitech.wikimedia.org/wiki/Analytics/AQS/Pageviews) | Monthly English Wikipedia views of each team's article, 2023–25, in `fanbase.json` | CC0 |
| ESPN's public logo CDN | Team logos (`logos/`, 96px PNGs of today's 32 franchises, as on the college site) | Trademarks of the teams, shown for identification only |

538's own Elo columns and nflverse's betting-line columns are not read: Elo is computed here. Raw downloads live in `raw/` (git-ignored). Pro-Football-Reference is used only to check numbers, never as data.

```
mkdir raw
curl -L -o raw/nfl_elo.csv "https://web.archive.org/web/20250306125358id_/https://projects.fivethirtyeight.com/nfl-api/nfl_elo.csv"
curl -L -o raw/games.csv "https://github.com/nflverse/nflverse-data/releases/download/schedules/games.csv"
python -I scripts/build.py raw .
python -I scripts/fetch_wiki.py seasons seasons.json raw/wiki_seasons     # every team-season article
python -I scripts/coach_seasons.py alt . > raw/alt_titles.txt             # "(NFL) season" titles where the plain one is another sport's
python -I scripts/fetch_wiki.py titles raw/alt_titles.txt raw/wiki_seasons
python -I scripts/coach_seasons.py . raw                                  # head coaches per team-season
python -I scripts/fetch_wiki.py titles raw/coach_titles.txt raw/wiki_coaches
python -I scripts/build_coaches.py . raw                                  # coaches.json
# draft: list "1936 NFL draft" … "2026 NFL draft" and "1960 AFL draft" … "1966 AFL draft" in raw/draft_titles.txt, then
python -I scripts/fetch_wiki.py titles raw/draft_titles.txt raw/wiki_draft
echo "List of Pro Football Hall of Fame inductees" > raw/hof_title.txt
python -I scripts/fetch_wiki.py titles raw/hof_title.txt raw/wiki_hof
python -I scripts/parse_draft.py raw                                      # raw/draft_rows.json and raw/college_titles.txt
python -I scripts/fetch_wiki.py coords raw/college_titles.txt raw/college_coords.json
python -I scripts/build_draft.py . raw                                    # draft.json
python -I scripts/stadium_seasons.py . raw                                # raw/stadium_seasons.json and raw/stadium_titles.txt
python -I scripts/fetch_wiki.py titles raw/stadium_titles.txt raw/wiki_stadiums
python -I scripts/fetch_wiki.py coords raw/stadium_titles.txt raw/stadium_coords.json
python -I scripts/build_stadiums.py . raw                                 # stadiums.json, and raw/city_titles.txt for stadiums with no coordinates
python -I scripts/fetch_wiki.py coords raw/city_titles.txt raw/city_coords.json
python -I scripts/build_stadiums.py . raw                                 # again, placing those at their town
# rivalries: save knowrivalry.com/league/nfl/ and each NFL team page it links (32 pages, one at a time) in raw/knowrivalry/
python -I scripts/parse_rivalry.py raw/knowrivalry > raw/rivalry_points.json
python -I scripts/build_rivalry.py . raw                                  # rivalries.json
# fanbase: county shapes and population into raw/census/, then
curl -L -o raw/census/counties-10m.json https://cdn.jsdelivr.net/npm/us-atlas@3/counties-10m.json
curl -L -o raw/census/co-est2020.csv https://www2.census.gov/programs-surveys/popest/datasets/2010-2020/counties/totals/co-est2020-alldata.csv
python -I scripts/fetch_pageviews.py                                        # raw/pageviews.json (Wikimedia REST API)
# copy history.json, demog.json and births.json from the state-migration repo into raw/demog/
python -I scripts/build_fanbase.py                                          # counties.json, fanbase.json (needs stadiums.json)
python -I scripts/fetch_wiki.py titles raw/wiki_ratings/titles.txt raw/wiki_ratings   # the TV-ratings articles
python -I scripts/build_ratings.py                                          # ratings.json (needs teams.json)
python -I scripts/fetch_smw.py 2022 2026                                    # Sports Media Watch ratings articles -> raw/smw
python -I scripts/build_smw.py                                              # smw.json (needs teams.json, games.json)
```

**Fanbase.** No open dataset measures where NFL fans live: the well-known fan maps (Facebook likes, Twitter followers, ticket sales, the crowd-sourced survey at nfl-fan-map.vercel.app), TV ratings and the media-market maps of which games air where are proprietary, so they are used only as checks. The model, for each season:

- Each team's local pull is A = exp(1.0 · ln(1 + seasons in its current home market) + 0.2 · P). P is a popularity term: the residual of log Wikipedia page views of the team's article (2023–25) regressed on success (below), recent Elo and the population within 75 miles of its stadium, capped at ±0.6 and phased in from 1960 to 2000. Success and recent form were tried in the local pull too and tuned to zero weight: they made no check county better.
- Local reach is A · (miles to the stadium + 25)^−3, times 3 inside the NFL's 75-mile home territory and times 3 anywhere in the team's home state. A team that moved keeps a pull at each former home as strong as the seasons it spent there, times 0.97 per year since it left (scaled down if it stayed under 15 seasons), with the home-state boost of that state, so 2010's Los Angeles still leans Raiders. A team that returns to a market (the Rams to Los Angeles in 2016, the Browns to Cleveland in 1999) has its old seasons there faded by 0.97 per year away; before this the Rams counted all 59 Los Angeles seasons and took 39% of Los Angeles County.
- Latino fans: among each county's Hispanic residents the Cowboys and Raiders pull 2 times harder, the 49ers 2^0.5 ≈ 1.4 times and the Rams 2^0.25 ≈ 1.2 times, phased in from 1970 to 1990. It was 12 times until December 2026, which made the Raiders the third-biggest fanbase (5.2%) while leading 10 counties; their TV audiences are the league's weakest for their slots (see below), and every well-scoring setting of the search cut it to 1.5–4. Which teams comes from the site owner's notes on Latino rooting habits (an NPR piece on Latino NFL fans, https://www.npr.org/2024/12/21/g-s1-38443/latinos-growing-fanbase-nfl, is background only); the strength was tuned to the check counties. County Hispanic share is the Census figure for 2000, 2010, 2020 and 2024; before 2000, the 2000 share scaled by the national share (4.7% in 1970, 6.4% in 1980, 9.0% in 1990, 12.5% in 2000).
- Transplants: after the first pass, residents born in another state keep part of the fanbase of the state they were born in (that state's population-weighted shares): a county's shares become (1 − 0.6·o)·own + 0.6·Σ(share born in state s · state s's shares), where o is the share of the state's residents born in another state. Their children count too: the birthplace mix 25 years earlier is added at 2 times its weight (the parents' generation and their kids, born in the new state), with o capped at 0.85. Birthplace is by state of residence, every census 1920–2000 and every ACS year 2005–2024, straight-line between.
- County population is each census from 1920 to 2020 plus 2024, straight-line between them, so early maps and fan counts use that era's people.
- 30% of each county splits by local reach; 70% is not tied to geography and splits among all teams in proportion to (1 + national success)^1.2, times exp(0.2 · P). National success uses the same seasons as below but fades only 0.2% a year (fans won in the 1970s mostly stayed and passed the team on) and counts a season before 1950 at 0.6, ramping to full by 1965 (titles before national TV built less following outside the home region). An earlier version split it by exp(0.4 · success), which made the Patriots' 2001–19 run worth more than twice any other fanbase (14% of the country); a later one faded national success at 3% a year, which left the Packers and Steelers 13th and 14th. Now the biggest fanbase is about 2.5 times the median team (social-media followings show 2.8). Success sums each season's title (1), playoff wins (0.25 each) and winning record (0.3 × (wins − losses) / games; a losing season counts 0), each season at 0.97 per year of age. An earlier version let losing seasons subtract and faded at 0.98, which left the Browns' 1946–55 dynasty as the country's biggest fanbase in 1980 and the 1970s Steelers out of the top ten.

The settings were tuned by random search against 131 check places (`raw/fan_checks.json`, not published): counties read from the 2024 Twitter-follower map, the 2026 fan-survey map and local knowledge, plus the team(s) commenters put first for their area in three Reddit threads (2023, 2025, 2026) the site owner exported. The model matches 122. It misses Anchorage (49ers; should be Seahawks or Raiders), Riverside and San Bernardino (Chargers and Rams, should be Raiders), Harrisburg (Eagles, should be Steelers), York, Pennsylvania and Annapolis (Commanders, should be Eagles and Ravens), Valdosta, Georgia (Jaguars, should be Falcons) and Tucson (Cardinals; commenters say Raiders and Seahawks). Fanbase size is checked against subreddit members (Dec 2026, from the site owner's screenshot; rank correlation 0.70), social-media followers (bolavip.com, Nov 2026; 0.64), each team's share of visits to official team websites (hypersetgroup.com, Dec 2026; 0.74), each team's TV draw (0.56: from the 345 Sports Media Watch game audiences of 2022–26, log viewers fitted on season, slot (Sunday night, Monday, Thursday, Thanksgiving, Christmas, window average, each playoff round), platform (broadcast, cable, streaming) and the two teams, so a team is credited only for drawing more than its slots would; Chiefs +34%, Cowboys +29%, Lions and 49ers +21%, Bears +19%, Packers +15% … Raiders −18%, last), and two more Reddit threads (2026) on which teams have the biggest national following, whose consensus is the Cowboys first, then the Packers, Steelers, 49ers and Raiders. The search also had to keep the Cowboys first in 2025 and 1995, the Steelers first in 1980 and the 1950s Browns out of 1980's top four. 2025 comes out Cowboys 6.1%, Packers 5.8%, 49ers 5.4%, Patriots 5.3%, Giants 5.1%, Bears 4.8%, Steelers 4.6%, Chiefs 4.3%; the Raiders are 12th (3.7%). Those counts and threads are checks only and are not in the published data. With the TV check added, the Wikipedia page-view term (P) tuned back to a small weight (0.2). A term for each franchise's age was tried in the national split and dropped: it lifted the old franchises but dropped the 1995 Cowboys to sixth. The biggest remaining gap: the model counts every resident, so the largest markets (New York, Los Angeles) rank higher than their online followings.

**Head coaches.** A season with a coaching change is split by the record or game span the article gives ("(4–5)", "(First 15 games)"); from 1999 nflverse's per-game coaches set the split. Where an article names several coaches with no split (common in the 1920s–40s, when teams had co-coaches), each is credited with the whole season. 47 team-seasons have no coach found, nearly all 1920 non-league opponents. Logos show only for seasons played under today's nickname (no Titans logo on the Houston Oilers).

**Draft.** Newer draft articles use the `NFLDraft-row` template (team, round, pick, position, college and Pro Bowl and Hall of Fame marks); older ones are plain tables, read by their headers and colour legend. Positions are grouped: ends and flankers of the two-way era count as receivers, backs, halfbacks and fullbacks as running backs. Hall of Famers are matched to the inductee list by article title, and every Hall of Famer counts as a Pro Bowler. Each college sits at its university's Wikipedia coordinates; 853 picks (mostly small or defunct schools) have no college placed.

**Stadiums and home field.** Each team-season's stadium is the one its Wikipedia article names; where an article names several (a team that split its home games, like the Packers between Green Bay and Milwaukee), every home game that season is credited to the first. Home edge is the average of (home score − away score) − (home Elo − away Elo) × 0.044 over non-neutral games, that is how many points better the home team did than the two teams' ratings predicted on a neutral field. Roofs come from nflverse from 1999; before that a stadium counts as a dome if its name says so. Eight early grounds whose articles are missing or have no coordinates are in the table but not on the map.

**Coaching tree.** Each head coach's Wikipedia infobox lists his career (`coach_yearsN`/`coach_teamN`, or the `past_coaching` and `past_teams` lists). Every season he spent with an NFL, AFL or AAFC team before his own first head job here, as an assistant or a player, links him to that team's head coach that season. Scouting, front-office and analyst jobs are left out. College jobs don't count.

`scripts/build.py` writes `games.json` (every game: season, date, home, away, scores, neutral, playoff round, both teams' Elo before and after, home win chance), `seasons.json` (every team-season), `champions.json`, `teams.json` and `meta.json`. `scripts/franchises.py` holds franchise names by season, colours and leagues. After changing any `.json` file, bump `DATA_V` near the top of `index.html`.

## How the ratings are built

- **Elo**: every team starts at 1500 in 1920 (AAFC teams in 1946 and AFL teams in 1960 at 1500 in their own leagues); later expansion teams start at 1300. K = 20 with 538's margin-of-victory multiplier, 48 Elo of home field, and a third of the way back to 1505 each offseason. The Ravens start from the 1995 Browns' rating; the 1999 Browns start fresh.
- **Points rating**: per season, a ridge fit of every team's points scored and allowed, adjusted for opponent and home field, margins capped at 35. Offense and defense are points per game better than an average team that season.
- **Simulation**: the Elo spread is the Elo gap × 0.044 points (1 point ≈ 22.6 Elo), fitted to all games since 1950; the blend averages it with the points-rating spread. Margins are drawn from a normal curve with the residual spread of real results since 1950 (13.9 points).

**Caveat:** every rating measures a team against its own league that season, so comparing eras assumes the average team stayed equally good. 2026 data runs through games of December 7, 2026.

## Next steps

Features of the college site still to build for the NFL:

1. **Team twins**: the most similar team-seasons from other eras, as on the college site.
2. Retro playoffs and what-ifs (for example, a 14-team field in every season).
3. College head coaches in the tree (the college site's coach data could link the two trees).
4. Stadiums: game-by-game venues for split seasons and neutral and international games (nflverse names each game's stadium from 1999), altitude and weather effects.
5. Rivalries: Know Rivalry's other survey measures (the rivalry's ingredients, fans' prejudice and discrimination) from each rivalry's page.
6. Schedules: rest and travel (nflverse has each team's days of rest from 1999), and the remaining schedule of the current season.
7. Draft: career value of each pick (games started, Pro Bowls, All-Pro) from openly licensed data, and draft-day trades.
8. Fanbase: an openly licensed fan survey to calibrate against, if one appears; county Hispanic share before 2000 (NHGIS has 1970–1990).

Not affiliated with the NFL.
