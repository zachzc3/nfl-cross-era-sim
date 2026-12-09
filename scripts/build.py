"""Build games.json, seasons.json, champions.json and meta.json from the two raw game files.

python -I scripts/build.py raw .

raw/nfl_elo.csv  FiveThirtyEight, CC BY 4.0 (Internet Archive copy of projects.fivethirtyeight.com/nfl-api/nfl_elo.csv)
raw/games.csv    nflverse-data "schedules" release, CC BY 4.0

Only dates, teams, scores, neutral-site and playoff flags are read. 538's own Elo columns and
nflverse's betting columns are ignored: Elo is computed here.
"""
import csv
import json
import math
import os
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from franchises import AAFC, AFL, FRANCHISES, NFLVERSE, STANDINGS_CHAMPS, league, name  # noqa: E402

LAST_538 = 2022
K = 20.0
HFA = 48.0          # Elo points of home field
REGRESS = 1 / 3     # share of the gap to the mean closed each offseason
MEAN = 1505.0
NEW_TEAM = 1300.0
PO_NAMES = {'w': 'Wild card', 'd': 'Divisional', 'c': 'Championship', 's': 'Super Bowl'}


def load(raw):
    games = []
    for g in csv.DictReader(open(os.path.join(raw, 'nfl_elo.csv'), encoding='utf8')):
        s = int(g['season'])
        if s > LAST_538 or g['score1'] == '':
            continue
        games.append(dict(season=s, date=g['date'], home=g['team1'], away=g['team2'], hs=int(g['score1']),
                          as_=int(g['score2']), neutral=int(g['neutral'] or 0), po=g['playoff'] or ''))
    check = defaultdict(list)
    pmap = {'REG': '', 'WC': 'w', 'DIV': 'd', 'CON': 'c', 'SB': 's'}
    for g in csv.DictReader(open(os.path.join(raw, 'games.csv'), encoding='utf8')):
        s = int(g['season'])
        if g['home_score'] == '' or g['away_score'] == '':
            continue
        row = dict(season=s, date=g['gameday'], home=NFLVERSE.get(g['home_team'], g['home_team']),
                   away=NFLVERSE.get(g['away_team'], g['away_team']), hs=int(g['home_score']),
                   as_=int(g['away_score']), neutral=int(g['location'] == 'Neutral'), po=pmap[g['game_type']])
        if s > LAST_538:
            games.append(row)
        else:
            check[s].append(row)
    # overlap check: every nflverse game 1999-2022 should be in 538 with the same score
    have = {(g['date'], frozenset((g['home'], g['away']))): g for g in games}
    miss = bad = 0
    for s, rows in check.items():
        for r in rows:
            g = have.get((r['date'], frozenset((r['home'], r['away']))))
            if not g:
                miss += 1
            elif {(g['home'], g['hs']), (g['away'], g['as_'])} != {(r['home'], r['hs']), (r['away'], r['as_'])}:
                bad += 1
    print(f'overlap 1999-{LAST_538}: {sum(map(len, check.values()))} nflverse games, {miss} not in 538, {bad} with other scores')
    games.sort(key=lambda g: (g['date'], g['home']))
    return games


def start_elo(fid, season, elo):
    if fid == 'BAL' and 'CLE' in elo:          # the Ravens took the Browns' roster in 1996
        return elo['CLE']
    if season == 1920 or (season == 1946 and fid in AAFC) or (season == 1960 and fid in AFL):
        return 1500.0
    return NEW_TEAM


def run_elo(games):
    elo, last_season = {}, {}
    for g in games:
        s = g['season']
        for t in (g['home'], g['away']):
            if t == 'CLE' and s == 1999 and last_season.get('CLE') == 1995:
                elo['CLE'] = NEW_TEAM  # Browns return as an expansion team
            if t not in elo:
                elo[t] = start_elo(t, s, elo)
            elif last_season[t] != s:
                elo[t] = elo[t] + (MEAN - elo[t]) * REGRESS * min(3, s - last_season[t])
            last_season[t] = s
        h, a = elo[g['home']], elo[g['away']]
        hfa = 0 if g['neutral'] else HFA
        p = 1 / (1 + 10 ** (-(h - a + hfa) / 400))
        m = g['hs'] - g['as_']
        res = 1.0 if m > 0 else 0.0 if m < 0 else 0.5
        if m == 0:
            mult = 1.0
        else:
            wdiff = (h + hfa - a) if m > 0 else (a - h - hfa)
            mult = math.log(abs(m) + 1) * 2.2 / (wdiff * 0.001 + 2.2)
        d = K * mult * (res - p)
        g.update(hpre=h, apre=a, prob=p, hpost=h + d, apost=a - d)
        elo[g['home']], elo[g['away']] = h + d, a - d


def points_ratings(games):
    """Per season: points = mu + home + off(team) - def(opp), ridge-fitted; margins capped at 35."""
    by = defaultdict(list)
    for g in games:
        by[g['season']].append(g)
    out = {}
    for s, gs in by.items():
        teams = sorted({t for g in gs for t in (g['home'], g['away'])})
        ix = {t: i for i, t in enumerate(teams)}
        n = len(teams)
        rows, y = [], []
        for g in gs:
            m = g['hs'] - g['as_']
            tot = g['hs'] + g['as_']
            if abs(m) > 35:  # cap the margin, keep the total
                m = math.copysign(35, m)
            hs, as_ = (tot + m) / 2, (tot - m) / 2
            hf = 0 if g['neutral'] else 1
            for pts, o, dteam, home in ((hs, g['home'], g['away'], hf), (as_, g['away'], g['home'], 0)):
                r = np.zeros(2 * n + 2)
                r[0] = 1
                r[1] = home
                r[2 + ix[o]] = 1
                r[2 + n + ix[dteam]] = -1
                rows.append(r)
                y.append(pts)
        X, y = np.array(rows), np.array(y)
        lam = 3.0
        R = np.zeros((2 * n, 2 * n + 2))
        for i in range(2 * n):
            R[i, 2 + i] = math.sqrt(lam)
        beta, *_ = np.linalg.lstsq(np.vstack([X, R]), np.concatenate([y, np.zeros(2 * n)]), rcond=None)
        out[s] = dict(mu=float(beta[0]), hfa=float(beta[1]),
                      off={t: float(beta[2 + ix[t]]) for t in teams},
                      deff={t: float(beta[2 + n + ix[t]]) for t in teams})
    return out


def main(raw, out):
    games = load(raw)
    run_elo(games)
    pr = points_ratings(games)

    # Elo gap -> points, and the spread of results around it, from games since 1950
    xs, ys = [], []
    for g in games:
        if g['season'] >= 1950:
            xs.append(g['hpre'] - g['apre'] + (0 if g['neutral'] else HFA))
            ys.append(g['hs'] - g['as_'])
    xs, ys = np.array(xs), np.array(ys)
    per = float((xs @ ys) / (xs @ xs))  # points per Elo point, through the origin
    sd = float(np.std(ys - per * xs))
    print(f'points per Elo point {per:.4f} (1 point = {1 / per:.1f} Elo), residual sd {sd:.2f}')

    # team-seasons
    ts = {}
    for g in games:
        for side, opp in (('home', 'away'), ('away', 'home')):
            t, s = g[side], g['season']
            key = (t, s)
            if key not in ts:
                ts[key] = dict(id=t, s=s, w=0, l=0, t=0, pw=0, pl=0, pf=0, pa=0, g=0, eloStart=g['hpre' if side == 'home' else 'apre'], peak=-1, low=9999, po=[])
            r = ts[key]
            mine, theirs = (g['hs'], g['as_']) if side == 'home' else (g['as_'], g['hs'])
            post = g['hpost'] if side == 'home' else g['apost']
            r['pf'] += mine
            r['pa'] += theirs
            r['g'] += 1
            if g['po']:
                r['po'].append((g['po'], mine > theirs, g[opp]))
                if mine > theirs:
                    r['pw'] += 1
                else:
                    r['pl'] += 1
            else:
                r['w' if mine > theirs else 'l' if mine < theirs else 't'] += 1
            r['eloEnd'] = post
            r['peak'] = max(r['peak'], post)
            r['low'] = min(r['low'], post)

    # champions
    champs = []
    by_season = defaultdict(list)
    for g in games:
        if g['po'] in ('c', 's'):
            by_season[g['season']].append(g)
    for s in sorted(set(g['season'] for g in games)):
        if s in STANDINGS_CHAMPS or s == 1932:
            champs.append(dict(s=s, lg='NFL', w='CHI' if s == 1932 else STANDINGS_CHAMPS[s], how='standings' if s != 1932 else 'playoff'))
            continue
        for g in by_season.get(s, []):
            w, l = (g['home'], g['away']) if g['hs'] > g['as_'] else (g['away'], g['home'])
            ws, ls = max(g['hs'], g['as_']), min(g['hs'], g['as_'])
            if g['po'] == 's':
                champs.append(dict(s=s, lg='SB', w=w, l=l, sc=f'{ws}–{ls}', n=s - 1965, date=g['date']))
            elif s < 1970:
                champs.append(dict(s=s, lg=league(w, s), w=w, l=l, sc=f'{ws}–{ls}', date=g['date']))
    top = {}
    for c in champs:
        if c['lg'] == 'SB' or c['s'] < 1966:
            top[c['s'], c['w']] = c['lg'] if c['lg'] != 'SB' else 'SB'
        else:
            top.setdefault(('lg', c['s'], c['w']), c['lg'])

    seasons = []
    for (t, s), r in sorted(ts.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        p = pr[s]
        po = r.pop('po')
        if not po:
            res = ''
        else:
            last = po[-1]
            if (s, t) in top:
                res = 'Won Super Bowl' if top[(s, t)] == 'SB' else f'Won {top[(s, t)]} title'
            elif ('lg', s, t) in top:
                res = f"Won {top[('lg', s, t)]} title, lost Super Bowl"
            elif last[1]:
                res = 'Won playoff'
            else:
                res = {'s': 'Lost Super Bowl', 'c': 'Lost title game' if s < 1966 else 'Lost conference final' if s >= 1970 else 'Lost league title game',
                       'd': 'Lost divisional round' if s >= 1970 else 'Lost playoff', 'w': 'Lost wild card round'}.get(last[0], 'Lost playoff')
        if (s, t) in top and not po:
            res = f'Won {top[(s, t)]} title'
        r.update(nm=name(t, s), lg=league(t, s), off=round(p['off'][t], 2), def_=round(p['deff'][t], 2),
                 mu=round(p['mu'], 2), res=res, champ=int((s, t) in top),
                 eloStart=round(r['eloStart'], 1), eloEnd=round(r['eloEnd'], 1), peak=round(r['peak'], 1), low=round(r['low'], 1))
        r['def'] = r.pop('def_')
        seasons.append(r)

    gout = [[g['season'], g['date'], g['home'], g['away'], g['hs'], g['as_'], g['neutral'], g['po'],
             round(g['hpre'], 1), round(g['apre'], 1), round(g['hpost'], 1), round(g['apost'], 1), round(g['prob'], 4)] for g in games]
    teams = {}
    for (t, s) in ts:
        e = teams.setdefault(t, dict(id=t, first=s, last=s))
        e['first'], e['last'] = min(e['first'], s), max(e['last'], s)
    for t, e in teams.items():
        e['nm'] = name(t, e['last'])
        e['active'] = t in FRANCHISES
        e['c1'], e['c2'] = (FRANCHISES[t][0], FRANCHISES[t][1]) if t in FRANCHISES else ('#555b63', '#999999')
        e['names'] = [[a, min(b, e['last']), n] for a, b, n in FRANCHISES[t][2]] if t in FRANCHISES else [[e['first'], e['last'], name(t, e['first'])]]
    meta = dict(K=K, HFA=HFA, regress=REGRESS, mean=MEAN, perElo=round(per, 5), sd=round(sd, 2),
                lastDate=max(g['date'] for g in games), games=len(games), firstSeason=games[0]['season'],
                lastSeason=games[-1]['season'])
    w = lambda f, o: json.dump(o, open(os.path.join(out, f), 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False)
    w('games.json', gout)
    w('seasons.json', seasons)
    w('champions.json', champs)
    w('teams.json', sorted(teams.values(), key=lambda e: (not e['active'], e['nm'])))
    w('meta.json', meta)
    print(f"{len(gout)} games, {len(seasons)} team-seasons, {len(champs)} title games, through {meta['lastDate']}")


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
