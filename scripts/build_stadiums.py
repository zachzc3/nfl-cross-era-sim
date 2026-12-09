"""Build stadiums.json from the team-seasons' stadiums and the stadium articles.

python -I scripts/build_stadiums.py . raw

Reads raw/stadium_seasons.json (stadium_seasons.py), raw/wiki_stadiums/pages.jsonl, raw/stadium_coords.json,
raw/city_coords.json (coordinates of the stadium's town, for stadiums whose article has none) and raw/games.csv
(nflverse's roof of each game from 1999).

Output: {"s": [[article, name, city, lat, lon, opened, closed, capacity, surface, roof], ...],
         "ts": {"TEAM|YEAR": [[stadium index, name that season], ...]}}  (the main stadium first)
"""
import csv
import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from franchises import DEFUNCT, FRANCHISES, NFLVERSE  # noqa: E402

TEAM_NAMES = set(DEFUNCT.values()) | {n for _, _, h in FRANCHISES.values() for _, _, n in h}


RETRACTABLE = {'NRG Stadium', 'Reliant Stadium', 'Lucas Oil Stadium', 'State Farm Stadium', 'AT&T Stadium', 'Mercedes-Benz Stadium'}
NOT_A_VENUE = re.compile(r'Infobox (?:NFL team|American football team|settlement|football club|U\.S\. county|city)', re.I)


def plain(v):
    v = re.sub(r'<ref[^>]*/>|<ref.*?(</ref>|$)|<!--.*?-->', '', v, flags=re.S)
    v = re.sub(r'\{\{(?:start date(?: and age)?|end date|dts)\|([^{}]*)\}\}', lambda m: '|'.join(x for x in m.group(1).split('|') if '=' not in x), v, flags=re.I)
    v = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', v)
    v = re.sub(r'\{\{\s*(?:plainlist|plain list|ubl|unbulleted list|flatlist|collapsible list)\s*\|', '', v, flags=re.I)
    v = re.sub(r'\{\{[^{}]*\}\}', '', v)
    v = re.sub(r'(?:^|\n)\s*\*\s*', '; ', v).strip('; \n').replace('}}', '')
    v = re.sub(r'<[^>]+>', ' ', v).replace('&nbsp;', ' ')
    return re.sub(r'\s+', ' ', v).strip()


def field(text, *names):
    for n in names:
        m = re.search(r'\n\s*\|\s*' + n + r'\s*=([^\n]*(?:\n(?!\s*\||\s*\}\}\s*\n)[^\n]*)*)', text)  # with continuation lines
        if m and plain(m.group(1)):
            return m.group(1)
    return ''


def year(v):
    m = re.search(r'\b(1[89]\d\d|20\d\d)\b', plain(v))
    return int(m.group(1)) if m else None


def location_link(text):
    m = re.search(r'\n\s*\|\s*location\s*=\s*[^\n]*?\[\[([^\]|#]+)', text)
    return m.group(1).strip() if m else ''


def main(site, raw):
    ss = json.load(open(os.path.join(raw, 'stadium_seasons.json'), encoding='utf8'))
    coords = json.load(open(os.path.join(raw, 'stadium_coords.json'), encoding='utf8'))
    cpath = os.path.join(raw, 'city_coords.json')
    city_coords = json.load(open(cpath, encoding='utf8')) if os.path.exists(cpath) else {}
    pages = {}
    for line in open(os.path.join(raw, 'wiki_stadiums', 'pages.jsonl'), encoding='utf8'):
        p = json.loads(line)
        pages[p['q']] = p
    # nflverse roof by team-season, 1999 on (home games at the team's own stadium)
    roofs = defaultdict(Counter)
    for g in csv.DictReader(open(os.path.join(raw, 'games.csv'), encoding='utf8')):
        if g['location'] == 'Home' and g['roof']:
            roofs[f"{NFLVERSE.get(g['home_team'], g['home_team'])}|{g['season']}"][g['roof']] += 1
    idx, st, ts, need_city = {}, [], {}, set()
    for key in sorted(ss, key=lambda k: (int(k.split('|')[1]), k)):
        row = []
        for t, shown in ss[key]:
            if not t:
                continue
            p = pages.get(t) or {}
            art = p.get('title') or t
            if t in TEAM_NAMES or art in TEAM_NAMES or NOT_A_VENUE.search((p.get('text') or '')[:3000]):
                continue  # a link to the team or the town, not to a stadium
            if art not in idx:
                text = p.get('text') or ''
                name = plain(field(text, 'name', 'stadium_name')) or re.sub(r' \(.*\)$', '', art)
                ll = coords.get(t) or coords.get(art)
                loc = location_link(text)
                if not ll and loc:
                    need_city.add(loc)
                    ll = city_coords.get(loc)
                cap = re.search(r'\d{1,3}(?:,\d{3})+|\d{4,6}', plain(field(text, 'capacity', 'seating_capacity')))
                surf = plain(field(text, 'surface'))
                now = re.search(r'([A-Za-z][^()]*?)\s*\([^()]*present\)', surf)
                surf = (now.group(1) if now else re.split(r'\s*\(|,|;| \d{4}', surf)[0]).strip(' :')[:40] if surf else ''
                city = re.sub(r',?\s*(U\.S\.|United States|USA)\.?$', '', plain(field(text, 'location', 'address', 'city')))[:60]
                idx[art] = len(st)
                st.append([art, name, city, *(ll or [None, None]), year(field(text, 'opened', 'built')),
                           year(field(text, 'demolished', 'closed')), int(cap.group(0).replace(',', '')) if cap else None, surf, ''])
            i = idx[art]
            if not any(x[0] == i for x in row):
                row.append([i, shown])
        if row:
            ts[key] = row
            r = roofs.get(key)
            if r and len(row) == 1:
                roof = r.most_common(1)[0][0]
                st[row[0][0]][9] = {'outdoors': 'Open', 'open': 'Retractable', 'closed': 'Retractable', 'dome': 'Dome'}.get(roof, roof)
    last = defaultdict(int)
    for k, row in ts.items():
        for i, _ in row:
            last[i] = max(last[i], int(k.split('|')[1]))
    top = max(last.values())
    for i, s in enumerate(st):
        if last[i] >= top:
            s[6] = None  # still in use: a "closed" date is a renovation
    for s in st:  # before nflverse's roof data: domes by name, otherwise open air
        if not s[9]:
            s[9] = 'Dome' if re.search(r'dome\b', s[0] + ' ' + s[1], re.I) else 'Open'
    # retractable roofs show "closed" or "open"; a stadium that is only ever "closed" may still be retractable
    for s in st:
        if s[9] in ('Retractable', 'Dome'):
            s[9] = 'Retractable' if s[0] in RETRACTABLE else 'Dome'
    json.dump(dict(s=st, ts=ts), open(os.path.join(site, 'stadiums.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    open(os.path.join(raw, 'city_titles.txt'), 'w', encoding='utf8').write('\n'.join(sorted(need_city)) + '\n')
    print(f'{len(st)} stadiums, {sum(1 for s in st if s[3] is not None)} placed, {len(ts)} team-seasons; '
          f'{len(need_city)} towns to locate (raw/city_titles.txt)', file=sys.stderr)
    print('not placed:', [s[0] for s in st if s[3] is None], file=sys.stderr)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
