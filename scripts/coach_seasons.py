"""Head coaches of every team-season, from the team-season articles' infoboxes (and nflverse's per-game coaches from 1999).

python -I scripts/coach_seasons.py . raw      # writes raw/coach_seasons.json and raw/coach_titles.txt

raw/coach_seasons.json: {"TEAM|YEAR": [[[coach, ...], games or null], ...]}: the season's coaching segments in order; a
segment with two or more coaches is a co-coaching arrangement; games is that segment's number of games when the article
gives its record ("(4–5)") or game span ("(First 15 games)"), else null.
raw/coach_titles.txt: every linked coach article title, for fetch_wiki.py.
"""
import csv
import json
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from franchises import NFLVERSE  # noqa: E402


FOOTBALL = re.compile(r'Infobox (?:NFL|AFL|AAFC|American football|gridiron football|football)|short description\|(?:NFL|AFL|AAFC)[^}]*season|Category:\d{4} (?:NFL|AFL|AAFC|All-America Football Conference|American Football League) season|NFL season by team', re.I)


def alt_titles(site):
    """Titles to try for team-seasons whose plain title is missing or another sport's article."""
    out = []
    pages = {}
    for line in open(os.path.join(site, 'raw', 'wiki_seasons', 'pages.jsonl'), encoding='utf8'):
        p = json.loads(line)
        pages[p['q']] = p
    for q, p in pages.items():
        if q.endswith(') season'):
            continue
        if not p['text'] or not FOOTBALL.search(p['text'][:6000]):
            out += [q.replace(' season', ' (NFL) season'), q.replace(' season', ' (AAFC) season')]
    return out


def clean_link(t):
    t = t.strip().replace('_', ' ')
    return t[:1].upper() + t[1:]


def parse_field(v):
    """'[[A]] (games 1–5)<br>[[B]] and [[C]] (6–11)' -> [([A], 5), ([B, C], 6)] (games when known)."""
    v = re.sub(r'<ref[^>]*/>|<ref.*?</ref>|\{\{(?:efn|refn|sfn|cite)[^{}]*\}\}', '', v, flags=re.S)
    v = re.sub(r'\{\{(?:nowrap|small)\|([^{}]*)\}\}', r'\1', v)
    v = re.sub(r'\{\{\s*(?:ubl|unbulleted list|plainlist|hlist)\s*\|', '', v, flags=re.I).replace('}}', '')
    parts = re.split(r'<br\s*/?>|\n\*|\{\{!\}\}|;', v)
    segs = []
    for p in parts:
        names = [clean_link(m.group(1)) for m in re.finditer(r'\[\[([^\]|#]+)(?:\|[^\]]*)?\]\]', p)]
        if not names:
            bare = re.sub(r"<[^>]+>|\(.*?\)|'''?", '', p).strip(' ,*')
            bare = re.sub(r'\s+and\s*$', '', bare).strip()
            if bare and re.match(r"^[A-Z][\w.'\- ]+$", bare) and len(bare) < 40:
                names = [n.strip() for n in re.split(r'\s+and\s+|,\s*', bare) if n.strip()]
        if not names:
            continue
        g = None
        m = re.search(r'(\d+)\s*[–\-—−]\s*(\d+)(?:\s*[–\-—−]\s*(\d+))?', re.sub(r'\[\[[^\]]*\]\]', '', p))
        if m and not re.search(r'games?\s+\d', p, re.I):
            g = sum(int(x) for x in m.groups() if x)
        mm = re.search(r'(?:first|final|last)\s+(\d+)\s+games?', p, re.I) or re.search(r'games?\s+(\d+)\s*[–\-—]\s*(\d+)', p, re.I)
        if mm:
            g = int(mm.group(1)) if mm.lastindex == 1 else int(mm.group(2)) - int(mm.group(1)) + 1
        # a part that only continues a co-coach line ("[[A]] and" / "[[B]]") joins the segment before it
        if segs and segs[-1][1] is None and re.search(r'(\band|,)\s*$', re.sub(r'<[^>]+>', '', segs[-1][2]).strip()):
            segs[-1] = (segs[-1][0] + names, g if g is not None else segs[-1][1], p)
        else:
            segs.append((names, g, p))
    return [[s[0], s[1]] for s in segs]


def main(site, raw):
    seasons = json.load(open(os.path.join(site, 'seasons.json'), encoding='utf8'))
    pages = {}
    for line in open(os.path.join(raw, 'wiki_seasons', 'pages.jsonl'), encoding='utf8'):
        p = json.loads(line)
        pages[p['q']] = p
    out, titles, missing = {}, set(), []
    for r in seasons:
        p = None
        for q in (f"{r['s']} {r['nm']} season", f"{r['s']} {r['nm']} (NFL) season", f"{r['s']} {r['nm']} (AAFC) season"):
            c = pages.get(q)
            if c and c['text'] and FOOTBALL.search(c['text'][:6000]):
                p = c
                break
        m = p and p['text'] and re.search(r'\|\s*(?:head_coach|headcoach|coach)\s*=([^\n]*(?:\n(?!\s*\|)[^\n]*)*)', p['text'])
        segs = parse_field(m.group(1)) if m else []
        key = f"{r['id']}|{r['s']}"
        if segs:
            out[key] = segs
            for s in segs:
                titles.update(s[0])
        else:
            missing.append(key)
    # nflverse names each game's head coaches from 1999: use them for the split of a season with more than one
    by = defaultdict(list)
    for g in csv.DictReader(open(os.path.join(raw, 'games.csv'), encoding='utf8')):
        if g['home_score'] == '':
            continue
        for side in ('home', 'away'):
            t = NFLVERSE.get(g[side + '_team'], g[side + '_team'])
            by[f"{t}|{g['season']}"].append((g['gameday'], g[side + '_coach']))
    nv = 0
    for key, games in by.items():
        games.sort()
        runs = []
        for _, c in games:
            if runs and runs[-1][0] == c:
                runs[-1][1] += 1
            else:
                runs.append([c, 1])
        segs = out.get(key, [])
        flat = [n for s in segs for n in s[0]]
        if len(runs) == 1 and segs:
            continue
        # match nflverse names to the article's linked titles by surname
        def title_for(name):
            last = name.split()[-1].lower()
            for t in flat:
                if re.sub(r' \(.*\)$', '', t).split()[-1].lower() == last:
                    return t
            return name
        out[key] = [[[title_for(c)], n] for c, n in runs]
        titles.update(title_for(c) for c, _ in runs)
        nv += 1
    json.dump(out, open(os.path.join(raw, 'coach_seasons.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    open(os.path.join(raw, 'coach_titles.txt'), 'w', encoding='utf8').write('\n'.join(sorted(titles)) + '\n')
    print(f'{len(out)} team-seasons with coaches ({nv} split from nflverse), {len(missing)} without; {len(titles)} coach titles')
    print('without:', ' '.join(missing[:60]))


if __name__ == '__main__':
    if sys.argv[1] == 'alt':  # python -I scripts/coach_seasons.py alt . > raw/alt_titles.txt
        print('\n'.join(alt_titles(sys.argv[2])))
    else:
        main(sys.argv[1], sys.argv[2])
