"""Game-by-game NFL viewers from Sports Media Watch's articles (raw/smw/posts.jsonl, from fetch_smw.py).

python -I scripts/build_smw.py [--debug [--why <reason>]] [--ctx <team ids>]

For each matchup named in an article ("Packers-Bears"), takes the audience in the same sentence: "27.94 million for
Packers-Bears" or "Packers-Bears ... averaged a 12.8 and 27.94 million". Only games played 0-10 days before the article
count (its recap), only when exactly one game between the two teams fits, and never the Super Bowl (Wikipedia has
those). A figure is skipped when the words around it make it something else: a comparison (last year, since, from,
than), a peak or quarter-hour, a streaming or Spanish-language add-on, an altcast, a competing show, another year, a
holiday that is not the game's. "Window", "mostly", "featuring" mark the average of a regional window the game led.
When articles give a game different figures, the one most of them agree on (within 8%) wins, a single game's figure
counting double against a window's; a tie drops the game. The earliest article with the winning figure is credited.

Writes smw.json: {g:[[season, date, away, home, viewers M, network, window?, article index]], a:[[date, title, url]]}
"""
import html
import json
import os
import re
import sys
from collections import defaultdict
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEBUG = '--debug' in sys.argv
teams = json.load(open(os.path.join(ROOT, 'teams.json'), encoding='utf8'))
games = json.load(open(os.path.join(ROOT, 'games.json'), encoding='utf8'))

NICK = {}
for t in teams:
    if t['active'] and t['last'] >= 2022:
        NICK[t['nm'].split()[-1]] = t['id']
NICK.update({'Niners': 'SF', 'Commies': 'WSH', 'Bucs': 'TB', 'Pats': 'NE', 'Jags': 'JAX', 'Football Team': 'WSH'})
nk = '|'.join(sorted(map(re.escape, NICK), key=len, reverse=True))
MATCH = re.compile(rf'\b({nk})\s*(?:-|–|—|/| vs\.? | at )\s*({nk})\b')
NUM = re.compile(r'(\d{1,3}(?:\.\d{1,2})?)\s*(million|M)\b')
NET = re.compile(r'\b(FOX|Fox|CBS|NBC|ABC|ESPN|Prime Video|Amazon|Netflix|NFL Network|YouTube|Peacock|Nickelodeon|Paramount\+)\b')

by_season = defaultdict(list)
for g in games:
    if g[0] >= 2014:
        by_season[g[0]].append(g)


def season_of(d):
    return d.year if d.month >= 7 else d.year - 1


posts = [json.loads(l) for l in open(os.path.join(ROOT, 'raw', 'smw', 'posts.jsonl'), encoding='utf8')]
posts.sort(key=lambda p: p['date'])
found = defaultdict(list)   # (season, date, home, away) -> [(article date, viewers, net, window, post index)]
stats = defaultdict(int)
CTX = {}
# words that mean a figure is not this game's own Nielsen audience: a comparison, a peak, a streaming add-on, an altcast
SKIP = re.compile(r'last (year|season)|a year (ago|earlier)|previous|record|\bsince\b|peak|quarter-hour|includ|Adobe|'
                  r'outdr|doubl|compet|opposite|\bthan\b|lead-in|accounting|share of|\bover\b|stream|Telemundo|Spanish|ESPN2|ESPN\+|\balt|ManningCast|simulcast|Nickelodeon|Disney|through Week|'
                  r'\bfrom\b|%', re.I)
PRESKIP = re.compile(SKIP.pattern.replace('|\\bfrom\\b|%', '|\\b(?:from|than|by|behind|trailing|surpass\\w*|top\\w*)\\s+(?:the\\s+)?(?:\\w+\\s+)?$'), re.I)
YEAR = re.compile(r'\b(19[5-9]\d|20[0-3]\d)\b')
AFTER = re.compile(r'^\s*(viewers\s*)?(for|across Nielsen and|includ|with Adobe|rising)|^[^.;]{0,40}(Adobe|streaming)', re.I)
WINDOW = re.compile(r'\b(mostly|window|doubleheader|singleheader|regional)\b')


def recap_game(a, b, d):
    """The one game between a and b played 0-10 days before the article, or None."""
    c = [g for s in (season_of(d), season_of(d) - 1) for g in by_season.get(s, [])
         if {g[2], g[3]} == {a, b} and 0 <= (d - date.fromisoformat(g[1])).days <= 10]
    return c[0] if len(c) == 1 else None


for pi, p in enumerate(posts):
    d = date.fromisoformat(p['date'][:10])
    txt = p['text']
    ms = list(MATCH.finditer(txt))
    for k, m in enumerate(ms):
        a, b = NICK[m.group(1)], NICK[m.group(2)]
        if a == b:
            continue
        stats['matchups'] += 1
        start = ms[k - 1].end() if k else 0
        end = ms[k + 1].start() if k + 1 < len(ms) else len(txt)
        pre = txt[max(start, m.start() - 160):m.start()]
        post = txt[m.end():min(end, m.end() + 200)]
        pre = re.split(r'[.!?]\s', pre)[-1]           # same sentence only
        post = re.split(r'[.!?]\s', post)[0]
        g = recap_game(a, b, d)
        near = pre[-60:] + post[:60]
        if g and (g[7] == 's' or re.search(r'did not report|per Pro Football Talk|estimated|projected', pre + post)
                  or ('Thanksgiving' in near and not (g[1][5:7] == '11' and '22' <= g[1][8:] <= '28'))
                  or ('Christmas' in near and not g[1][5:] in ('12-24', '12-25', '12-26'))
                  or ('Black Friday' in near and not (g[1][5:7] == '11' and '23' <= g[1][8:] <= '29'))):
            stats['wrong game / not Nielsen'] += 1
            continue
        if not g:
            stats['not a recap'] += 1
            continue
        v, why, forced_window = None, '', False
        # "... 32 million for Seahawks-49ers": the figure just before the matchup
        f = re.search(r'(\d{1,3}(?:\.\d{1,2})?)\s*(?:million|M)\b(?: viewers)? (?:for|with) (?:the )?$', pre)
        fw = None if f else re.search(r'(\d{1,3}(?:\.\d{1,2})?)\s*(?:million|M)\b([^.;%]{0,70}?)(?:featuring|mostly|\()\s*$', pre)
        if fw and re.search(r'window|singleheader|doubleheader|coverage|slate|action', fw.group(2))                 and not SKIP.search(fw.group(2)):
            v, forced_window = float(fw.group(1)), True
        elif f:
            why = 'pre skip' if SKIP.search(pre[f.start():]) else ''
            if not why and re.search(r'^[^.;]{0,40}\b(of|in|during) (\w+ ){0,2}(last|the (prior|previous)) (year|season)\b(?!\S?s\b)', post, re.I):
                why = 'other year'   # '17.61 million for Cowboys-Giants in September of last year'
            if not why:
                v = float(f.group(1))
        else:
            # "Bills-Lions scored an 11.8 and 31.78 million": the first figure after it, nothing in between
            n = NUM.search(post[:130])
            if PRESKIP.search(pre[-45:]):
                why = 'comparison before'
            elif any(int(y) not in (d.year, d.year - 1) for y in YEAR.findall(pre[-45:] + post[:60])):
                why = 'other year'
            elif not n:
                why = 'no figure'
            elif SKIP.search(post[:n.start()]) or YEAR.search(post[:n.start()]):
                why = 'skip between'
            elif re.search(r'(^|[^\d\s])\s*\band\s*$', post[:n.start()]):   # 'and 33.7 million' starts the next game; '11.8 and 31.78' is rating and viewers
                why = 'and'
            elif AFTER.search(post[n.end():]):
                why = 'after'
            else:
                v = float(n.group(1))
        if why:
            stats[why] += 1
            if DEBUG and '--why' in sys.argv and why == sys.argv[-1]:
                print(why, '|', (pre[-80:] + ' [[' + m.group(0) + ']] ' + post[:110]), file=sys.stderr)
        if v is None or not 1 <= v <= 140:
            continue
        window = forced_window or bool(WINDOW.search(pre[-50:] + post[:40]))
        net = NET.search(post) or NET.search(pre[-60:])
        found[(g[0], g[1], g[3], g[2])].append((p['date'][:10], v, net.group(1) if net else '', window, pi))
        CTX[(g[1], g[2], v)] = (pre[-90:] + ' [[' + m.group(0) + ']] ' + post[:90])
        stats['matched'] += 1

out, used, dropped = [], {}, 0
for (s, gd, away, home), c in sorted(found.items()):
    c.sort()
    # group figures within 8% of each other; keep the group most articles agree on (ties: the one the earliest
    # article is in), and drop the game when its articles disagree with no majority
    vs = sorted(c, key=lambda x: x[1])
    groups = [[vs[0]]]
    for x in vs[1:]:
        if x[1] <= groups[-1][0][1] * 1.08:
            groups[-1].append(x)
        else:
            groups.append([x])
    groups.sort(key=lambda gr: (-sum(2 - x[3] for x in gr), min(x[0] for x in gr)))
    if len(groups) > 1 and sum(2 - x[3] for x in groups[0]) == sum(2 - x[3] for x in groups[1]):
        dropped += 1
        if DEBUG:
            print('drop', s, gd, away, home, file=sys.stderr)
            for x in vs: print('     ', x[0], CTX.get((gd, home, x[1])), file=sys.stderr)
        continue
    best = sorted(groups[0])[0]                        # the earliest article in the agreeing group
    pi = best[4]
    if pi not in used:
        used[pi] = len(used)
    net = best[2].replace('Fox', 'FOX').replace('Amazon', 'Prime Video')
    out.append([s, gd, away, home, best[1], net, int(best[3]), used[pi]])
arts = [None] * len(used)
for pi, k in used.items():
    p = posts[pi]
    arts[k] = [p['date'][:10], p['title'], p['link']]
# ---- 2014-2021: the site's season pages (raw/smw/seasons/<year>.html), one table row per national window or game
ABBR = {'ARI': 'ARI', 'ARIZ': 'ARI', 'ATL': 'ATL', 'BAL': 'BAL', 'BUF': 'BUF', 'CAR': 'CAR', 'CHI': 'CHI', 'CIN': 'CIN',
        'CLE': 'CLE', 'DAL': 'DAL', 'DEN': 'DEN', 'DET': 'DET', 'GB': 'GB', 'HOU': 'HOU', 'IND': 'IND', 'JAX': 'JAX',
        'JAC': 'JAX', 'KC': 'KC', 'LAC': 'LAC', 'SD': 'LAC', 'LAR': 'LAR', 'STL': 'LAR', 'LA': 'LAR', 'LV': 'OAK',
        'OAK': 'OAK', 'MIA': 'MIA', 'MIN': 'MIN', 'NE': 'NE', 'NO': 'NO', 'NYG': 'NYG', 'NYJ': 'NYJ', 'PHI': 'PHI',
        'PIT': 'PIT', 'SEA': 'SEA', 'SF': 'SF', 'TB': 'TB', 'TEN': 'TEN', 'WSH': 'WSH', 'WAS': 'WSH'}
ABBR.update(NICK)
ABBR.update({'Redskins': 'WSH', 'Rams': 'LAR', 'Chargers': 'LAC', 'Raiders': 'OAK'})
WORDS = {w: i + 1 for i, w in enumerate('ONE TWO THREE FOUR FIVE SIX SEVEN EIGHT NINE TEN ELEVEN TWELVE THIRTEEN FOURTEEN '
                                          'FIFTEEN SIXTEEN SEVENTEEN EIGHTEEN'.split())}
ak = '|'.join(sorted(map(re.escape, ABBR), key=len, reverse=True))
PAIR = re.compile(rf'^({ak})\s*[-/]\s*({ak})\b')
WIN_LABEL = re.compile(r'\b(DH|Single|Regional|National|Doubleheader)\b', re.I)


def week_of(g, kick):
    return (date.fromisoformat(g[1]) - kick).days // 7 + 1


have = {(o[0], o[1], o[3]) for o in out}
posts_arts0 = len(arts)
for y in range(2014, 2022):
    fp = os.path.join(ROOT, 'raw', 'smw', 'seasons', f'{y}.html')
    if not os.path.exists(fp):
        continue
    h = open(fp, encoding='utf8').read()
    ai = len(arts)
    arts.append([str(y), f'{y} NFL television ratings',
                 f'https://www.sportsmediawatch.com/nfl-tv-ratings-viewership/{y}-season/'])
    sg = by_season[y]
    kick = min(date.fromisoformat(g[1]) for g in sg)
    week, n0 = None, len(out)
    for tok in re.finditer(r'<(p|h\d)(?:\s[^>]*)?>((?:(?!<table|<tr).)*?)</\1>|<tr[^>]*>(.*?)</tr>', h, re.S):
        if tok.group(1):                                   # a label above a table: "Week 5", "Divisional round"
            t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', tok.group(2)))).strip()
            if len(t) < 40:
                wk = re.match(r'Week\s+(\d+)', t, re.I)
                if wk:
                    week = int(wk.group(1))
                elif re.search(r'wild|division|conference|championship|super bowl|pro bowl|playoff', t, re.I):
                    week = 'po'
            continue
        r = tok.group(3)
        cells = [re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', c))).strip()
                 for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, re.S)]
        if not cells:
            continue
        w = re.match(r'WEEK\s+(\w+)', cells[0].upper())
        if w and len(cells) == 1:
            week = WORDS.get(w.group(1), int(w.group(1)) if w.group(1).isdigit() else None)
            continue
        if len(cells) < 4:
            if re.search(r'WILD|DIVISION|CONFERENCE|CHAMPIONSHIP|SUPER BOWL|PRO BOWL|PLAYOFF', cells[0].upper()):
                week = 'po'
            continue
        if re.match(r'(SB\s*\d|Super Bowl|Pro Bowl)', cells[0], re.I):
            continue                                       # Wikipedia has the Super Bowls
        m = PAIR.match(cells[1])
        if not m and PAIR.match(cells[0]):                 # 2015: "Ravens/Broncos (80%) Doubleheader Gm. 2", net
            cells = [cells[0][PAIR.match(cells[0]).end():]] + cells
            m = PAIR.match(cells[1])
        if not m:
            stats['season rows without one game'] += 1
            continue
        a, b = ABBR[m.group(1)], ABBR[m.group(2)]
        vc = next((c for c in cells[2:] if re.search(r'\d+(\.\d+)?\s*M\b', c)), None)
        if not vc:
            continue
        v = float(re.search(r'(\d+(?:\.\d+)?)\s*M\b', vc).group(1))
        cand = [g for g in sg if {g[2], g[3]} == {a, b} and g[7] != 's']
        if len(cand) > 1:
            if isinstance(week, int):
                cand = [g for g in cand if week_of(g, kick) == week and not g[7]]
            elif week == 'po':
                cand = [g for g in cand if g[7]]
        if len(cand) != 1:
            stats['season rows unmatched'] += 1
            if DEBUG:
                print('unmatched', y, week, cells[:2], [g[1] for g in cand], file=sys.stderr)
            continue
        g = cand[0]
        if v < 2.5:                                        # NFL Network replays and out-of-market streams
            continue
        window = bool(re.search(r'\(\d+%\)', cells[1]) or WIN_LABEL.search(cells[0])) and not g[7]
        key = (g[0], g[1], g[2])
        if key in have:
            prev = next((o for o in out if (o[0], o[1], o[3]) == key), None)
            if prev and prev[6] and not window and prev[7] >= posts_arts0:
                out.remove(prev)                           # the game's own figure beats its window's
            else:
                continue
        have.add(key)
        net = cells[2].split(',')[0].strip().replace('NFLN', 'NFL Network').replace('Fox', 'FOX').replace('Amazon', 'Prime Video')
        if net not in ('CBS', 'FOX', 'NBC', 'ABC', 'ESPN', 'NFL Network', 'Prime Video', 'Yahoo', 'Twitter'):
            net = re.split(r'[ /]', net)[0]
        out.append([g[0], g[1], g[3], g[2], v, net, int(window), ai])
    print(y, 'season page', len(out) - n0, 'games', file=sys.stderr)
# ---- 2022-2023: the site's season charts are images; scripts/smw_charts_2022_23.tsv is a hand transcription of them
# (date, the featured game as away/home, network, viewers M, window 1/0). They replace the figures read from articles.
CH = os.path.join(ROOT, 'scripts', 'smw_charts_2022_23.tsv')
if os.path.exists(CH):
    pages = {2022: len(arts), 2023: len(arts) + 1}
    arts.append(['2022', '2022 NFL television ratings', 'https://www.sportsmediawatch.com/nfl-tv-ratings-viewership/2022-season/'])
    arts.append(['2023', 'NFL TV ratings (2023 season)', 'https://www.sportsmediawatch.com/nfl-tv-ratings-viewership/'])
    nch = 0
    for line in open(CH, encoding='utf8'):
        dt_, pair, net, v, w = line.rstrip('\n').split('\t')
        a, b = (ABBR[x] for x in pair.split('/'))
        d0 = date.fromisoformat(dt_)
        cand = [g for g in by_season.get(season_of(d0), []) if {g[2], g[3]} == {a, b}
                and abs((date.fromisoformat(g[1]) - d0).days) <= 3]
        if len(cand) != 1:
            stats['chart rows unmatched'] += 1
            if DEBUG:
                print('chart unmatched', line.strip(), file=sys.stderr)
            continue
        g = cand[0]
        out[:] = [o for o in out if not (o[1] == g[1] and o[3] == g[2])]
        out.append([g[0], g[1], g[3], g[2], float(v), net, int(w) and not g[7], pages[g[0]]])
        nch += 1
    print('charts', nch, 'games', file=sys.stderr)
# ---- 2001-02 to 2011-12 playoffs: one table in a 2012 article (raw/smw/playoffs02.html); Super Bowls left to Wikipedia
PO = os.path.join(ROOT, 'raw', 'smw', 'playoffs02.html')
if os.path.exists(PO):
    ai = len(arts)
    arts.append(['2002–12', 'NFL playoffs numbers game (ratings and viewership dating back to ’02)',
                 'https://www.sportsmediawatch.com/2012/02/nfl-playoffs-numbers-game-ratings-and-viewership-dating-back-to-02/'])
    npo = 0; day = None
    for r in re.findall(r'<tr[^>]*>(.*?)</tr>', open(PO, encoding='utf8').read(), re.S):
        c = [re.sub(r'<[^>]+>|\s+', ' ', x).strip() for x in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, re.S)]
        dm = re.match(r'\w+\.,\s*(\d+)/(\d+)/(\d+)', c[0]) if c else None
        if dm:
            day = date(2000 + int(dm.group(3)), int(dm.group(1)), int(dm.group(2))); c = c[1:]
        if len(c) != 5 or not day:
            continue
        m = re.match(r'([A-Z]+)\s+\d+\s*,\s*([A-Z]+)\s+\d+', c[1]); v = c[4].replace(',', '')
        if not m or not v.isdigit():
            continue
        a, b = ABBR[m.group(1)], ABBR[m.group(2)]
        cand = [g for g in games if g[0] == season_of(day) and g[2] == b and g[3] == a
                and abs((date.fromisoformat(g[1]) - day).days) <= 3 and g[7] in 'wdc' and g[7]]
        if len(cand) != 1:
            stats['playoff rows unmatched'] += 1
            continue
        g = cand[0]
        out.append([g[0], g[1], a, b, int(v) / 1000, c[2], False, ai]); npo += 1
    print('playoffs 2002-12', npo, 'games', file=sys.stderr)
out.sort(key=lambda o: (o[1], o[3]))
json.dump({'g': out, 'a': arts}, open(os.path.join(ROOT, 'smw.json'), 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False)
print(dict(stats), 'dropped', dropped, 'games', len(out), 'articles', len(arts), file=sys.stderr)
for s in sorted({o[0] for o in out}):
    print(s, sum(1 for o in out if o[0] == s), 'of', sum(1 for g in games if g[0] == s), 'games', file=sys.stderr)
if '--ctx' in sys.argv:
    for o in out:
        if o[2] in sys.argv or o[3] in sys.argv:
            print(o[1], o[2], o[3], o[4], '|', CTX.get((o[1], o[3], o[4]), '')[-200:].replace('\n', ' '), file=sys.stderr)
