"""Build ratings.json for the Ratings tab from Wikipedia articles (CC BY-SA 4.0), fetched with

  python -I scripts/fetch_wiki.py titles raw/wiki_ratings/titles.txt raw/wiki_ratings

Figures are Nielsen numbers as Wikipedia's articles quote them (each with its own citation there):
  Super Bowl television ratings          every Super Bowl: network, average viewers, halftime viewers, household
                                         rating/share, 18-49 rating/share, 30-second ad cost
  NBC Sunday Night Football              season average viewers, rating, share (2006-)
  NFL Kickoff Game                       the season opener's viewers and rating (2002-)
  AFC Championship Game                  title-game viewers by year
  Monday Night Football                  most-watched regular-season games (all windows, not only Monday)
  List of most watched television broadcasts in the United States   the all-time top 20

Writes ratings.json: {sb:[[season, n, networks, viewers M, halftime M, hh rating, hh share, demo rating, demo share,
ad cost $]], snf:[[season, viewers, rating, share]], kick:[[season, network, rating, share, viewers]],
conf:{AFC:[[season, viewers]]}, top:[[season, date, away, away pts, home, home pts, networks, viewers, note]],
all:[[rank, title, viewers M, year, is NFL]]}
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = {}
for line in open(os.path.join(ROOT, 'raw', 'wiki_ratings', 'pages.jsonl'), encoding='utf8'):
    d = json.loads(line)
    P[d['q']] = d['text'] or ''
TEAMS = json.load(open(os.path.join(ROOT, 'teams.json'), encoding='utf8'))


def clean(s):
    s = re.sub(r'<ref[^>]*/>', '', s)
    s = re.sub(r'<ref[^>]*>.*?</ref>', '', s, flags=re.S)
    s = re.sub(r'<ref[^>]*>.*$', '', s, flags=re.S)          # a reference cut off by the cell split
    s = re.sub(r'\{\{(?:abbr|small|nowrap|center)\|([^|}]*)(?:\|[^}]*)?\}\}', r'\1', s)
    s = re.sub(r'\{\{[^{}]*\}\}', '', s)
    s = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]', r'\1', s)
    s = re.sub(r'<br\s*/?>', ' / ', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = s.replace("'''", '').replace("''", '')
    return re.sub(r'\s+', ' ', s).strip()


def cells_of(row):
    """Cells of one wikitable row as (attributes, text)."""
    out = []
    for line in row.split('\n'):
        line = line.strip()
        if not line or line[0] not in '|!' or line.startswith('|+') or line.startswith('|}'):
            if out and line and line[0] not in '|!':       # a cell that runs onto the next line
                out[-1] = (out[-1][0], out[-1][1] + ' ' + line)
            continue
        for part in re.split(r'\|\||!!', line[1:]):
            m = re.match(r'^([^|\[{]*=[^|\[{]*)\|(?!\|)(.*)$', part)
            out.append((m.group(1), m.group(2)) if m else ('', part))
    return out


def table(text, start=0):
    """Rows of the first wikitable at or after start, rowspans filled in, header rows dropped."""
    i = text.index('{|', start)
    depth, j = 0, i
    while True:
        a, b = text.find('{|', j), text.find('|}', j)
        if a != -1 and a < b:
            depth += 1
            j = a + 2
        else:
            depth -= 1
            j = b + 2
            if depth == 0:
                break
    body = text[i:j]
    rows, carry = [], {}
    for raw in re.split(r'\n\|-[^\n]*', body)[1:]:
        if re.match(r'\s*!', raw) and not re.search(r'\n\|', raw):
            continue                                       # header row
        cells, k = [], 0
        src = cells_of(raw)
        while src or k in carry:
            if k in carry:
                txt, left = carry[k]
                cells.append(txt)
                carry[k] = (txt, left - 1)
                if left - 1 == 0:
                    del carry[k]
                k += 1
                continue
            attr, txt = src.pop(0)
            m = re.search(r'rowspan\s*=\s*"?(\d+)', attr)
            if m and int(m.group(1)) > 1:
                carry[k] = (txt, int(m.group(1)) - 1)
            cells.append(txt)
            k += 1
        rows.append(cells)
    return rows


def num(s):
    s = clean(s).replace(',', '').replace('$', '')
    m = re.search(r'-?\d+(?:\.\d+)?', s)
    return float(m.group(0)) if m else None


def team_id(link):
    """The team from a '[[2023 Philadelphia Eagles season|Eagles]]' link."""
    m = re.search(r'\[\[(\d{4}) ([^|\]]+?) season', link)
    if not m:
        return None
    y, nm = int(m.group(1)), m.group(2)
    for t in TEAMS:
        for a, b, n in t['names']:
            if n == nm and a <= y + 1 and y - 1 <= b:
                return t['id']
    return None


out = {}

# Super Bowls
t = P['Super Bowl television ratings']
i = t.index('{|')
sb = []
for r in table(t, i):
    if len(r) < 10:
        continue
    n = re.search(r'data-sort-value="(\d+)"', r[0]) or re.search(r'Super Bowl ([LXVI]+|\d+)', r[0])
    yr = re.search(r'(\d{4})', clean(r[1]))
    if not yr:
        continue
    num0 = None
    m = re.search(r'data-sort-value="(\d+)"', r[0])
    if m:
        num0 = int(m.group(1))
    sb.append([int(yr.group(1)) - 1, num0, clean(r[2]), num(r[3]), num(r[4]), num(r[5]), num(r[6]), num(r[7]), num(r[8]), num(r[9])])
# Super Bowl I was on CBS and NBC at once: one row with both networks and their combined audience
merged = []
for row in sb:
    if merged and merged[-1][0] == row[0]:
        a = merged[-1]
        a[2] = a[2] + ' + ' + row[2]
        a[3] = round((a[3] or 0) + (row[3] or 0), 2)
        a[5] = round((a[5] or 0) + (row[5] or 0), 1)
        a[6] = (a[6] or 0) + (row[6] or 0)
        a[9] = None
        continue
    merged.append(row)
out['sb'] = [r for r in merged if r[3]]
for k, r in enumerate(out['sb']):
    r[1] = k + 1
print('Super Bowls', len(out['sb']), out['sb'][0], out['sb'][-1], file=sys.stderr)

# Sunday Night Football season averages
t = P['NBC Sunday Night Football']
i = t.index('{|', t.index('Nielsen ratings'))
out['snf'] = [[int(num(r[0])), num(r[1]), num(r[2]), num(r[3])] for r in table(t, i) if len(r) >= 4 and num(r[0]) and num(r[1])]
print('SNF', len(out['snf']), out['snf'][:2], out['snf'][-1], file=sys.stderr)

# Kickoff game
t = P['NFL Kickoff Game']
i = t.index('{|', t.index('Television ratings'))
kick = []
for r in table(t, i):
    if len(r) < 4 or not num(r[0]):
        continue
    rs = re.findall(r'\d+(?:\.\d+)?', clean(r[2]))
    if 'dagger' in r[3]:
        continue                                           # a preliminary figure
    kick.append([int(num(r[0])), clean(r[1]), float(rs[0]) if rs else None, float(rs[1]) if len(rs) > 1 else None, num(r[3])])
out['kick'] = [k for k in kick if k[4]]
print('Kickoff', len(out['kick']), out['kick'][-1], file=sys.stderr)

# AFC title game: "*2011: 54.9 million viewers" (the calendar year the game was played, so season = year - 1). The NFC
# article lists only one year, so it is left out.
out['conf'] = {}
for c in ('AFC',):
    t = P[c + ' Championship Game']
    sec = t[t.index('TV ratings'):]
    sec = sec[:sec.find('\n==', 5) if sec.find('\n==', 5) > 0 else len(sec)]
    out['conf'][c] = [[int(m.group(1)) - 1, float(m.group(2))] for m in re.finditer(r'\*\s*(\d{4}):\s*([\d.]+) million', sec)]
    print(c, len(out['conf'][c]), out['conf'][c][-3:], file=sys.stderr)

# most-watched regular-season games
t = P['Monday Night Football']
i = t.index('{|', t.index('Top-rated regular season games'))
top = []
for r in table(t, i):
    if len(r) < 11:
        continue
    m = re.search(r'\[\[(\d{4}) NFL season', r[3])            # the season, not the calendar year a January game fell in
    yr = int(m.group(1)) if m else num(r[3])
    a, b = team_id(r[5]), team_id(r[7])
    v = num(r[10])
    if yr is None or not a or not b or not v:
        continue
    top.append([int(yr), clean(r[1]) + ', ' + clean(r[2]), a, int(num(r[6]) or 0), b, int(num(r[8]) or 0), clean(r[9]), v, clean(r[11]) if len(r) > 11 else ''])
out['top'] = top
print('top games', len(top), top[:1], file=sys.stderr)

# all-time US broadcasts
t = P['List of most watched television broadcasts in the United States']
i = t.index('{|')
al = []
for r in table(t, i):
    if len(r) < 5:
        continue
    v = num(r[2])
    yr = re.search(r'(19[5-9]\d|20[0-4]\d)', clean(r[3])) or re.search(r'(19[5-9]\d|20[0-4]\d)', clean(' '.join(r[3:])))
    nm = clean(r[1])
    al.append([int(num(r[0]) or 0), nm, round(v / 1e6, 1) if v and v > 1e4 else v, int(yr.group(1)) if yr else None, bool(re.search(r'Super Bowl|NFL|AFC|NFC', nm))])
ROM = {'I': 1, 'V': 5, 'X': 10, 'L': 50}
def roman(x):
    v = [ROM[c] for c in x]
    return sum(-a if i + 1 < len(v) and a < v[i + 1] else a for i, a in enumerate(v))
for a in al:
    m = re.match(r'Super Bowl ([IVXL]+|\d+)$', a[1])
    if m:
        n = int(m.group(1)) if m.group(1).isdigit() else roman(m.group(1))
        a[3] = next((r[0] + 1 for r in out['sb'] if r[1] == n), a[3])    # the calendar year it was played
for a in al:
    if a[3] is None and a[1].startswith('M*A*S*H'):
        a[3] = 1983                                        # the finale aired February 28, 1983 (date cell spans lines)
out['all'] = al
print('all-time', len(al), al[:2], file=sys.stderr)

json.dump(out, open(os.path.join(ROOT, 'ratings.json'), 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False)
