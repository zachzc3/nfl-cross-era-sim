"""Weekly refresh of the current season: scores, Elo, ratings and TV audiences. Works from a fresh clone.

python -I scripts/refresh.py            # check, then update the site files
python -I scripts/refresh.py --dry-run  # check and report, change nothing

Everything is built in raw/stage and checked there; the site files are only written if every check passes.

- 1920-2022 scores come from the games.json already in this repo (they are 538's, and never change), so the Internet
  Archive copy of nfl_elo.csv isn't needed. 2023 on comes from nflverse's games.csv, downloaded each run.
- TV audiences: only the current season's Sports Media Watch articles are fetched. Other seasons' rows in smw.json are
  kept as they are, and a current-season figure already published is never dropped.

Exit code 0: updated, or nothing new (the last line says which). Anything else: nothing was changed.
"""
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'raw')
STAGE = os.path.join(RAW, 'stage')
GAMES_URL = 'https://github.com/nflverse/nflverse-data/releases/download/schedules/games.csv'
LAST_538 = 2022
DATA = ['games.json', 'seasons.json', 'champions.json', 'teams.json', 'meta.json']


def load(folder, f):
    return json.load(open(os.path.join(folder, f), encoding='utf8'))


def fail(msg):
    raise SystemExit(f'STOPPED, nothing changed: {msg}')


def download(url, path):
    err = None
    for attempt in range(4):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'sports-history-data-builder/1.0'}), timeout=60).read()
            open(path, 'wb').write(data)
            return
        except Exception as e:
            err = e
            time.sleep(3 * (attempt + 1))
    fail(f'could not download {url}: {err}')


def run(*args):
    r = subprocess.run([sys.executable, '-I', *args], capture_output=True, text=True, encoding='utf8')
    print((r.stdout + r.stderr).strip())
    return r.returncode


def stage_games(old):
    """Build the score files in raw/stage and check them against the published ones."""
    raw = os.path.join(STAGE, 'raw')
    with open(os.path.join(raw, 'nfl_elo.csv'), 'w', encoding='utf8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['season', 'date', 'team1', 'team2', 'score1', 'score2', 'neutral', 'playoff'])
        w.writerows(g[:8] for g in old if g[0] <= LAST_538)
    download(GAMES_URL, os.path.join(raw, 'games.csv'))
    if run(os.path.join(STAGE, 'scripts', 'build.py'), raw, STAGE):
        fail('build.py failed')
    new = load(STAGE, 'games.json')
    cur = max(g[0] for g in old)
    if max(g[0] for g in new) != cur:
        fail(f'nflverse has games after the {cur} season; a new season needs index.html and the README updated by hand')
    key = lambda g: (g[1], g[2], g[3])
    was, now = {key(g): g for g in old}, {key(g): g for g in new}
    gone = [k for k in was if k not in now]
    if gone:
        fail(f'{len(gone)} published games are missing from the new data, e.g. {gone[0]}')
    past = [k for k in now if now[k][0] < cur and now[k] != was.get(k)]
    if past:
        fail(f'{len(past)} games before {cur} changed, e.g. {was.get(past[0])} -> {now[past[0]]}')
    today = date.today().isoformat()
    if any(k[0] > today for k in now):
        fail('a game dated in the future has a score')
    added = [now[k] for k in now if k not in was]
    fixed = [(was[k], now[k]) for k in was if was[k][4:8] != now[k][4:8]]
    # team-seasons: records must agree with the games, and regular seasons must not run past 17 games
    seasons = {(r['id'], r['s']): r for r in load(STAGE, 'seasons.json')}
    for r in seasons.values():
        if r['s'] == cur and (r['w'] + r['l'] + r['t'] > 17 or r['w'] + r['l'] + r['t'] + r['pw'] + r['pl'] != r['g']):
            fail(f'the {cur} record of {r["id"]} does not add up: {r}')
    mine = [r for r in seasons.values() if r['s'] == cur]
    if len(mine) != 32 or sum(r['w'] for r in mine) != sum(r['l'] for r in mine):
        fail(f'{cur}: {len(mine)} teams, wins and losses do not balance')
    return cur, added, fixed


def stage_tv(cur):
    """Merge this season's TV audiences into the published smw.json, in raw/stage. Returns (new, changed) or None."""
    old = load(ROOT, 'smw.json')
    if run(os.path.join(STAGE, 'scripts', 'fetch_smw.py'), str(cur), str(cur)) or \
            run(os.path.join(STAGE, 'scripts', 'build_smw.py')):
        return None
    fresh = load(STAGE, 'smw.json')
    key = lambda o: (o[1], o[2], o[3])
    fig = lambda o, arts: (o[4], o[5], int(o[6]), arts[o[7]][2])
    rows = {key(o): o for o in old['g']}
    arts = [list(a) for a in old['a']]
    at = {a[2]: i for i, a in enumerate(arts)}
    new, changed = [], []
    for o in fresh['g']:
        if o[0] != cur:
            continue
        k = key(o)
        if k in rows and fig(rows[k], old['a']) == fig(o, fresh['a']):
            continue
        a = fresh['a'][o[7]]
        if a[2] not in at:
            at[a[2]] = len(arts)
            arts.append(a)
        (changed if k in rows else new).append((rows.get(k), o[:7]))
        rows[k] = o[:7] + [at[a[2]]]
    # drop articles nothing cites any more, keeping the order
    cited = sorted({o[7] for o in rows.values()})
    pos = {i: n for n, i in enumerate(cited)}
    g = sorted((o[:7] + [pos[o[7]]] for o in rows.values()), key=lambda o: (o[1], o[3]))
    if len(g) < len(old['g']):
        fail('smw.json would lose games')
    json.dump({'g': g, 'a': [arts[i] for i in cited]}, open(os.path.join(STAGE, 'smw.json'), 'w', encoding='utf8'),
              separators=(',', ':'), ensure_ascii=False)
    return new, changed


def sub_once(text, pattern, repl, what):
    text, n = re.subn(pattern, repl, text)
    if n != 1:
        fail(f'expected one {what}, found {n}')
    return text


def next_version(html):
    m = re.search(r"const DATA_V='(\d{8})([a-z])'", html)
    if not m:
        fail('DATA_V not found in index.html')
    today = date.today().strftime('%Y%m%d')
    return today + 'a' if m.group(1) < today else m.group(1) + chr(ord(m.group(2)) + 1)


def main():
    dry = '--dry-run' in sys.argv
    shutil.rmtree(STAGE, ignore_errors=True)
    os.makedirs(os.path.join(STAGE, 'raw', 'smw'))
    shutil.copytree(os.path.join(ROOT, 'scripts'), os.path.join(STAGE, 'scripts'), ignore=shutil.ignore_patterns('__pycache__'))
    old = load(ROOT, 'games.json')
    cur, added, fixed = stage_games(old)
    tv = stage_tv(cur)

    print('\n=== Report ===')
    line = lambda g: f'  {g[1]}  {g[3]} {g[5]} at {g[2]} {g[4]}' + (f'  ({g[7]})' if g[7] else '')
    print(f'New games: {len(added)}')
    print('\n'.join(map(line, added)))
    for a, b in fixed:
        print(f'Corrected:{line(a)}  ->{line(b)}')
    if tv is None:
        print('TV audiences: Sports Media Watch could not be read, so smw.json was left alone')
    else:
        print(f'TV audiences: {len(tv[0])} new, {len(tv[1])} changed')
        for a, b in tv[0] + tv[1]:
            print(f'  {b[1]}  {b[2]} at {b[3]}  {b[4]}M {b[5]}' + (f'  (was {a[4]}M {a[5]})' if a else ''))
    last = load(STAGE, 'meta.json')['lastDate']
    if any(g[0] == cur and g[7] == 's' for g in load(STAGE, 'games.json')):
        print(f'SEASON OVER: the {cur} Super Bowl is in, so the weekly schedule can stop.')
    changed_games, changed_tv = bool(added or fixed), bool(tv and (tv[0] or tv[1]))
    if not (changed_games or changed_tv):
        print(f'NOTHING NEW: data already runs through {last}')
        return

    html = open(os.path.join(ROOT, 'index.html'), encoding='utf8', newline='').read()
    readme = open(os.path.join(ROOT, 'README.md'), encoding='utf8', newline='').read()
    ver = next_version(html)
    html = sub_once(html, r"const DATA_V='[^']*'", f"const DATA_V='{ver}'", 'DATA_V')
    d = date.fromisoformat(last)
    readme = sub_once(readme, r'data runs through games of \w+ \d+, \d{4}', f'data runs through games of {d:%B} {d.day}, {d.year}', '"data runs through" date in the README')
    if dry:
        print(f'DRY RUN: would update through {last}, DATA_V {ver}')
        return
    for f in (DATA if changed_games else []) + (['smw.json'] if changed_tv else []):
        shutil.copyfile(os.path.join(STAGE, f), os.path.join(ROOT, f))
    open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf8', newline='').write(html)
    open(os.path.join(ROOT, 'README.md'), 'w', encoding='utf8', newline='').write(readme)
    print(f'UPDATED: games through {last}, DATA_V {ver}')


if __name__ == '__main__':
    main()
