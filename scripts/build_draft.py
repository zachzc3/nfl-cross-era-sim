"""Build draft.json from the parsed draft picks.

python -I scripts/build_draft.py . raw

Reads raw/draft_rows.json (parse_draft.py), raw/college_coords.json (fetch_wiki.py coords) and
raw/wiki_hof/pages.jsonl ("List of Pro Football Hall of Fame inductees").

Output: {"c": [[college, lat, lon], ...],
         "p": [[league, year, round, pick, team id, player, wiki title, position, group, college index or -1, flags]]}
flags: 1 Pro Bowler (or AFL All-Star), 2 Hall of Famer. Hall of Famers are matched to the inductee list by article title.
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from franchises import DEFUNCT, FRANCHISES, OVERRIDE  # noqa: E402

GROUPS = [
    ('QB', r'^(qb|quarterback|tailback.?qb)'),
    ('K/P', r'^(k|p|pk|ls|kicker|punter|placekicker|long snapper)\b'),
    ('TE', r'^(te|tight ?end)'),
    ('WR', r'^(wr|se|fl|wide|split end|flanker|end\b|e\b|receiver)'),
    ('RB', r'^(rb|hb|fb|b\b|wb|tb|running|half|full|back\b|wingback|tailback|blocking back)'),
    ('OL', r'^(ot|og|oc|ol|c\b|g\b|t\b|center|guard|tackle|offensive (tackle|guard|line|center))'),
    ('DL', r'^(de|dt|nt|dl|defensive (end|tackle|line)|nose|middle guard)'),
    ('LB', r'^(lb|olb|ilb|mlb|linebacker|outside lineb|inside lineb|middle lineb)'),
    ('DB', r'^(cb|s\b|fs|ss|db|safety|cornerback|defensive back|free safety|strong safety)'),
]


def group(pos):
    p = pos.strip().lower().lstrip('|')
    p = re.sub(r'^hof\|', '', p)
    for g, pat in GROUPS:
        if re.search(pat, p):
            return g
    return ''


def main(site, raw):
    rows = json.load(open(os.path.join(raw, 'draft_rows.json'), encoding='utf8'))
    coords = json.load(open(os.path.join(raw, 'college_coords.json'), encoding='utf8'))
    hof_text = json.loads(open(os.path.join(raw, 'wiki_hof', 'pages.jsonl'), encoding='utf8').readline())['text']
    hof = set()
    for a, b, link in re.findall(r'\{\{\s*sortname\s*\|([^|}]*)\|([^|}]*)(?:\|([^|}]*))?', hof_text):
        hof.add((link or f'{a} {b}').strip())
    print(len(hof), 'Hall of Famers in the list')

    # team names -> franchise ids, by year
    by_name = defaultdict(list)
    for fid, (_, _, hist) in FRANCHISES.items():
        for a, b, n in hist:
            by_name[n.lower()].append((fid, a, b))
    for fid, n in DEFUNCT.items():
        by_name[n.lower()].append((fid, 1900, 1960))
    for (fid, y), n in OVERRIDE.items():
        by_name[n.lower()].append((fid, y, y))
    extra = {'boston yanks': 'BYK', 'brooklyn tigers': 'BKN', 'card-pitt': 'CRP', 'phil-pitt': 'STG', 'new york bulldogs': 'BYK',
             'new york yanks': 'NYY', 'dallas texans': None, 'chicago cardinals': 'ARI', 'baltimore colts': None}

    def team_id(name, y):
        n = re.sub(r'\s*\(.*|\s+(NFL|AFL)$', '', name.strip()).strip().lower()
        for fid, a, b in by_name.get(n, []):
            if a <= y <= b:
                return fid
        if n == 'dallas texans':
            return 'KC' if y >= 1960 else 'DTX'
        if n == 'baltimore colts':
            return 'IND' if y >= 1953 else 'BCL'
        if extra.get(n):
            return extra[n]
        c = by_name.get(n, [])
        return c[0][0] if c else ''

    # colleges: the university article, else another name of the same program
    prog_of = lambda r: re.sub(r'^\d{4} | football team$| football$', '', r.get('clink') or '')
    prog2full, disp2full = {}, {}
    for r in rows:
        if r.get('cfull') and coords.get(r['cfull']):
            if prog_of(r):
                prog2full.setdefault(prog_of(r), r['cfull'])
            disp2full.setdefault(r['col'], r['cfull'])
    cidx, cl = {}, []
    out, unk = [], Counter()
    for r in rows:
        full = r.get('cfull') if r.get('cfull') and coords.get(r.get('cfull')) else None
        full = full or (prog2full.get(prog_of(r)) if prog_of(r) else None) or (disp2full.get(r['col']) if r['col'] else None)
        ci = -1
        if full:
            if full not in cidx:
                cidx[full] = len(cl)
                cl.append([r['col'] if disp2full.get(r['col']) == full else full, *coords[full]])
            ci = cidx[full]
        tid = team_id(r['team'], r['y'])
        if not tid:
            unk[r['team']] += 1
        g = group(r['pos'])
        link = r.get('link') or ''
        flags = (1 if r['pb'] else 0) | (2 if (r['hof'] or link in hof) else 0)
        if flags & 2:
            flags |= 1
        out.append([r['lg'], r['y'], r['r'], r['p'], tid, r['nm'], link, re.sub(r'^\|', '', r['pos']), g, ci, flags])
    # AFL and NFL drafted the same players in 1960-66: share the article and honours between the two picks
    same = defaultdict(list)
    for p in out:
        same[(p[5], p[9], p[1])].append(p)
    for ps in same.values():
        if len(ps) > 1:
            fl = 0
            lk = next((p[6] for p in ps if p[6]), '')
            for p in ps:
                fl |= p[10]
            for p in ps:
                p[10] = fl
                p[6] = p[6] or lk
    # short names for colleges: the name most rows show
    shown = defaultdict(Counter)
    for p, r in zip(out, rows):
        if p[9] >= 0:
            shown[p[9]][r['col']] += 1
    for i, c in shown.items():
        cl[i][0] = c.most_common(1)[0][0]
    json.dump(dict(c=cl, p=out), open(os.path.join(site, 'draft.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print(f'{len(out)} picks, {sum(1 for p in out if p[10] & 2)} Hall of Famers, {sum(1 for p in out if p[10] & 1)} Pro Bowlers; '
          f'{sum(1 for p in out if p[9] >= 0)} placed at {len(cl)} colleges; no group {sum(1 for p in out if not p[8])}')
    print('teams not matched:', unk.most_common(15))
    print('positions not grouped:', Counter(p[7] for p in out if not p[8]).most_common(20))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
