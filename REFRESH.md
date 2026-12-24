# Refreshing the NFL sim

`scripts/refresh.py` does the work: new scores, Elo, ratings and TV audiences for the current season. It runs from a fresh clone, needs only Python 3 and `numpy`, and takes a few seconds.

Only these files may change: `games.json`, `seasons.json`, `champions.json`, `teams.json`, `meta.json`, `smw.json`, the `DATA_V` line in `index.html` and the "data runs through" date in `README.md`.

## 1. Start clean

`git status --short`, then `git pull --ff-only` on `main`. If tracked files have uncommitted changes, stop and report.

## 2. Run it

```
python3 -I scripts/refresh.py
```

Read the last line:

- **`UPDATED`**: go on to step 3.
- **`NOTHING NEW`**: stop and report that. Make no commit.
- **`STOPPED, nothing changed`**: report the message exactly. Don't edit the data by hand or loosen a check to get past it.
- **`SEASON OVER`** (above the last line): publish any update, then report that the weekly schedule can stop until September.

If the report says Sports Media Watch could not be read, still publish the scores and say the TV figures were skipped.

## 3. Check before committing

- `git diff --stat` lists only the files named above.
- At least three of the new games match another source, such as ESPN's scoreboard (`https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?dates=YYYYMMDD`).
- Any "Corrected" score or changed TV figure in the report is mentioned in yours.
- Serve the folder (`python3 -m http.server`) and open it in a real browser at 375 px and at desktop width. Open the Simulate, Elo by team, Schedules and TV ratings tabs: no console errors and no sideways scrolling. A missing `/projects.js` is expected locally; it belongs to the main site. If no browser is available, say the check was not done.

If a check fails, run `git checkout -- .` and report instead of publishing.

## 4. Publish

Stage the changed files by name, commit as "Weekly data refresh: games through <Month D, YYYY>", and push to `main`. If the push is refused, stop and report the exact error. Never force-push, and don't leave the update on another branch without saying so.

Then fetch https://zachzc3.github.io/nfl-cross-era-sim/meta.json every 15 seconds, for up to 5 minutes, until `lastDate` is the new date.

## 5. Report

A few plain lines: how many games and TV figures were added, the date the data runs through, what was checked, whether anything was pushed, whether the live page was confirmed, and anything skipped.

## Not covered

Done by hand, as before: coaching changes, the draft, stadiums, the fanbase map, the Super Bowl and Wikipedia ratings in `ratings.json`, and starting a new season (the script stops when it sees one).
