"""Build coaches.json: every head coach's record, Elo and titles, and who coached under (or played for) whom.

python -I scripts/build_coaches.py . raw

Reads raw/coach_seasons.json (from coach_seasons.py), raw/wiki_coaches/pages.jsonl (each coach's Wikipedia article,
from fetch_wiki.py), games.json, seasons.json and champions.json.

Head coaches of a season come in segments; a segment's game count comes from the article (or nflverse from 1999). When
no segment of a season gives one, the coaches named are taken as co-coaches for the whole season; when some do, the rest
share the remaining games in order.

Careers come from each coach's infobox: coach_yearsN / coach_teamN (and player_yearsN / player_teamN), or the bullet
lists past_coaching / pastcoaching (with nested role lines) and past_teams / pastteams. For every season a coach spent
at an NFL (or AFL/AAFC) team before his first head-coaching season here, as an assistant or a player, that team's head
coach that season is a mentor. Scouting, front-office and analyst jobs are left out.

Output: {"c": [[name, wiki title, first, last, w, l, t, pw, pl, titles, super bowls, avg Elo, [[team, from, to], ...]]],
         "ts": {"TEAM|YEAR": [[[coach index, ...], games], ...]},
         "e": [[mentor, protege, kind "a"|"p", team, from, to, role]],
         "m": [main mentor index or -1, per coach]}
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from franchises import DEFUNCT, FRANCHISES, OVERRIDE  # noqa: E402

SKIP_ROLE = re.compile(r'scout|personnel|general manager|\bGM\b|president|owner|executive|director|consultant|analyst|intern|broadcast|front office|advisor', re.I)


def nm_of(title):
    return re.sub(r' \([^)]*\)$', '', title)


def main(site, raw):
    G = json.load(open(os.path.join(site, 'games.json'), encoding='utf8'))
    S = json.load(open(os.path.join(site, 'seasons.json'), encoding='utf8'))
    C = json.load(open(os.path.join(site, 'champions.json'), encoding='utf8'))
    CS = json.load(open(os.path.join(raw, 'coach_seasons.json'), encoding='utf8'))
    pages = {}
    for line in open(os.path.join(raw, 'wiki_coaches', 'pages.jsonl'), encoding='utf8'):
        p = json.loads(line)
        pages[p['q']] = p
    canon = lambda t: (pages.get(t) or {}).get('title') or t

    # coach ids
    names = sorted({canon(n) for segs in CS.values() for s in segs for n in s[0]})
    ix = {n: i for i, n in enumerate(names)}

    # games per team-season in order
    tg = defaultdict(list)
    for i, g in enumerate(G):
        tg[(g[2], g[0])].append(i)
        tg[(g[3], g[0])].append(i)
    game_coach = {}
    ts_out = {}
    for key, segs in CS.items():
        t, y = key.split('|')
        y = int(y)
        games = sorted(tg.get((t, y), []), key=lambda i: G[i][1])
        if not games:
            continue
        segs = [[[ix[canon(n)] for n in s[0]], s[1]] for s in segs]
        if len(segs) > 1 and all(s[1] is None for s in segs):
            segs = [[sorted({c for s in segs for c in s[0]}), len(games)]]
        known = sum(s[1] for s in segs if s[1] is not None)
        unk = [s for s in segs if s[1] is None]
        if unk:
            rest = max(0, len(games) - known)
            for k, s in enumerate(unk):
                s[1] = rest // len(unk) + (1 if k < rest % len(unk) else 0)
        # the last segment takes any games the counts leave over (playoffs often are)
        tot = sum(s[1] for s in segs)
        if tot != len(games):
            segs[-1][1] = max(0, segs[-1][1] + len(games) - tot)
        pos = 0
        for s in segs:
            for gi in games[pos:pos + s[1]]:
                game_coach[(gi, t)] = s[0]
            pos += s[1]
        ts_out[key] = [[s[0], s[1]] for s in segs if s[1] > 0]

    champs = {(c['s'], c['w']) for c in C if c['lg'] == 'SB' or c['s'] < 1966 or c['lg'] in ('AFL', 'AAFC')}
    sbw = {(c['s'], c['w']) for c in C if c['lg'] == 'SB'}
    st = [dict(w=0, l=0, t=0, pw=0, pl=0, ti=0, sb=0, elo=0.0, n=0, yrs=set(), stints=[]) for _ in names]
    head = defaultdict(set)   # (team, year) -> coach indexes
    last_game = {}
    for (gi, t), cs in game_coach.items():
        g = G[gi]
        home = g[2] == t
        my, th = (g[4], g[5]) if home else (g[5], g[4])
        pre = g[8] if home else g[9]
        head[(t, g[0])].update(cs)
        if (t, g[0]) not in last_game or G[last_game[(t, g[0])]][1] <= g[1]:
            last_game[(t, g[0])] = gi
        for c in cs:
            s = st[c]
            if g[7]:
                s['pw' if my > th else 'pl'] += 1
            else:
                s['w' if my > th else 'l' if my < th else 't'] += 1
            s['elo'] += pre
            s['n'] += 1
            s['yrs'].add((g[0], t))
    for (t, y), gi in last_game.items():
        for c in game_coach[(gi, t)]:
            if (y, t) in champs:
                st[c]['ti'] += 1
            if (y, t) in sbw:
                st[c]['sb'] += 1
    for i, s in enumerate(st):
        runs = []
        for y, t in sorted(s['yrs']):
            if runs and runs[-1][0] == t and y - runs[-1][2] <= 1:
                runs[-1][2] = y
            else:
                runs.append([t, y, y])
        s['stints'] = runs
    first_head = {i: min(y for y, _ in s['yrs']) for i, s in enumerate(st) if s['yrs']}

    # team names -> franchise ids, by year
    by_name = defaultdict(list)
    for fid, (_, _, hist) in FRANCHISES.items():
        for a, b, n in hist:
            by_name[n.lower()].append((fid, a, b))
    for fid, n in DEFUNCT.items():
        by_name[n.lower()].append((fid, 1900, 1960))
    for (fid, y), n in OVERRIDE.items():
        by_name[n.lower()].append((fid, y, y))
    years_of = {}
    for r in S:
        years_of.setdefault(r['id'], set()).add(r['s'])

    def team_at(text, y):
        text = re.sub(r'\s*\((?:NFL|AFL|AAFC)\)$', '', text.strip()).lower()
        cands = by_name.get(text, [])
        for fid, a, b in cands:
            if a <= y <= b and y in years_of.get(fid, ()):
                return fid
        for fid, a, b in cands:
            if y in years_of.get(fid, ()):
                return fid
        return None

    def years(s):
        s = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', s)  # [[1968 AFL season|1968]] -> 1968
        s = re.sub(r'\{\{\s*(?:nfly|NFL Year|nfl year|AFL Year|afly|AAFC Year)\s*\|\s*(\d{4})\s*\|\s*(\d{4})[^}]*\}\}', r'\1–\2', s, flags=re.I)
        s = re.sub(r'\{\{\s*(?:nfly|NFL Year|nfl year|AFL Year|afly|AAFC Year|NFL season)\s*\|\s*(\d{4})[^}]*\}\}', r'\1', s, flags=re.I)
        s = s.replace('—', '–').replace('-', '–').replace('&ndash;', '–').replace('−', '–')
        m = re.search(r'(\d{4})\s*–\s*(\d{4}|\d{2}|present)', s)
        if m:
            a, b = int(m.group(1)), m.group(2)
            b = 2026 if b == 'present' else int(b) if len(b) == 4 else a // 100 * 100 + int(b)
            return a, max(a, b)
        m = re.search(r'(\d{4})', s)
        return (int(m.group(1)), int(m.group(1))) if m else None

    def stops(text):
        """[(team text, (from, to), role, kind)] from the infobox."""
        text = re.sub(r'<!--.*?-->', '', text, flags=re.S)
        out = []
        for kind, yk, tk in (('a', 'coach_years', 'coach_team'), ('p', 'player_years', 'player_team')):
            for n, yv in re.findall(r'\|\s*' + yk + r'(\d+)\s*=([^\n|]*)', text):
                tm = re.search(r'\|\s*' + tk + n + r'\s*=([^\n]*)', text)
                if not tm:
                    continue
                tv = tm.group(1)
                head_txt = re.split(r'\s\(', tv, 1)[0]
                link = re.search(r'\[\[([^\]|#]+)(?:\|([^\]]*))?\]\]', head_txt)
                team = link.group(1) if link else head_txt.strip()
                role = ' '.join(re.findall(r'\(([^)]*)\)', re.sub(r'\[\[[^\]]*\]\]', '', tv)))
                yy = years(yv)
                if yy:
                    out.append((team, yy, role, kind))
        for kind, fld in (('a', r'past_?coaching'), ('p', r'past_?teams')):
            m = re.search(r'\|\s*' + fld + r'\s*=(.*?)(?=\n\s*\|\s*[a-z_]+\s*=|\n\}\})', text, re.S | re.I)
            if not m:
                continue
            cur = None
            for line in m.group(1).split('\n'):
                line = line.strip()
                if not line:
                    continue
                line2 = re.sub(r'\{\{\s*ubl\s*\|', '', line, flags=re.I)
                depth = len(line2) - len(line2.lstrip('*'))
                body = line2.lstrip('*').strip()
                link = re.search(r'\[\[([^\]|#]+)(?:\|([^\]]*))?\]\]', body)
                yy = years(body)
                role_txt = re.sub(r'.*<br\s*/?>', '', body) if re.search(r'<br', body) else ''
                if depth <= 1 and link and yy:
                    cur = (link.group(1), yy)
                    out.append((cur[0], yy, role_txt, kind))
                elif depth <= 1 and yy and not link:
                    nm = re.sub(r'\(.*', '', body).strip()
                    if nm:
                        cur = (nm, yy)
                        out.append((nm, yy, role_txt, kind))
                elif depth >= 2 and cur and yy:
                    out.append((cur[0], yy, re.sub(r'\(.*', '', body), kind))
                elif cur and not yy and out and out[-1][0] == cur[0] and not out[-1][2]:
                    out[-1] = (out[-1][0], out[-1][1], body, out[-1][3])
        return out

    edges = {}
    for i, n in enumerate(names):
        p = pages.get(n) or next((q for q in pages.values() if q['title'] == n), None)
        if not p or not p.get('text') or i not in first_head:
            continue
        fh = first_head[i]
        for team, (a, b), role, kind in stops(p['text']):
            if kind == 'a' and SKIP_ROLE.search(role or '') and not re.search(r'coach|coordinator', role or '', re.I):
                continue
            for y in range(a, min(b, fh - 1) + 1):
                fid = team_at(team, y)
                if not fid:
                    continue
                for m in head.get((fid, y), ()):
                    if m == i:
                        continue
                    k = (m, i, kind, fid)
                    e = edges.setdefault(k, [y, y, re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', role or '').strip()[:60]])
                    e[0], e[1] = min(e[0], y), max(e[1], y)
    elist = [[m, i, kind, fid, a, b, role] for (m, i, kind, fid), (a, b, role) in sorted(edges.items())]
    score = defaultdict(Counter)
    for m, i, kind, fid, a, b, role in elist:
        score[i][m] += (b - a + 1) * (10 if kind == 'a' else 1) + b / 10000
    main_m = [score[i].most_common(1)[0][0] if score[i] else -1 for i in range(len(names))]

    cout = []
    for i, n in enumerate(names):
        s = st[i]
        if not s['yrs']:
            cout.append([nm_of(n), n, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, []])
            continue
        ys = [y for y, _ in s['yrs']]
        cout.append([nm_of(n), n if (pages.get(n) or {}).get('title') or any(q.get('title') == n for q in ()) else n, min(ys), max(ys),
                     s['w'], s['l'], s['t'], s['pw'], s['pl'], s['ti'], s['sb'], round(s['elo'] / s['n'], 1), s['stints']])
    has_page = {p['title'] for p in pages.values() if p.get('title')}
    for row in cout:
        if row[1] not in has_page:
            row[1] = ''
    json.dump(dict(c=cout, ts=ts_out, e=elist, m=main_m), open(os.path.join(site, 'coaches.json'), 'w', encoding='utf8'),
              ensure_ascii=False, separators=(',', ':'))
    linked = sum(1 for x in main_m if x >= 0)
    print(f'{len(names)} coaches, {len(elist)} mentor links, {linked} coaches with a mentor, {len(ts_out)} team-seasons')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
