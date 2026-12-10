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
    if g[0] >= 2021:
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
json.dump({'g': out, 'a': arts}, open(os.path.join(ROOT, 'smw.json'), 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False)
print(dict(stats), 'dropped', dropped, 'games', len(out), 'articles', len(arts), file=sys.stderr)
for s in sorted({o[0] for o in out}):
    print(s, sum(1 for o in out if o[0] == s), 'of', len(by_season[s]), 'games', file=sys.stderr)
if '--ctx' in sys.argv:
    for o in out:
        if o[2] in sys.argv or o[3] in sys.argv:
            print(o[1], o[2], o[3], o[4], '|', CTX.get((o[1], o[3], o[4]), '')[-200:].replace('\n', ' '), file=sys.stderr)
