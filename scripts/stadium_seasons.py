"""Home stadiums of every team-season, from the team-season articles' infoboxes.

python -I scripts/stadium_seasons.py . raw     # writes raw/stadium_seasons.json and raw/stadium_titles.txt

raw/stadium_seasons.json: {"TEAM|YEAR": [[article title, name shown that season], ...]}, the main stadium first.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from coach_seasons import FOOTBALL  # noqa: E402

SKIP = re.compile(r'^(traveling team|touring team|road team|none|various|n/?a)$', re.I)


def parse(v):
    v = re.sub(r'<ref[^>]*/>|<ref.*?(</ref>|$)|<!--.*?-->', '', v, flags=re.S)
    v = re.sub(r'\{\{(?:nowrap|small|nobr)\|([^{}]*)\}\}', r'\1', v)
    out = []
    for part in re.split(r'<br\s*/?>|\{\{\s*(?:plainlist|ubl|unbulleted list)\s*\||\n\*|\s*/\s*(?=\[\[)|,\s*(?=\[\[)', v):
        m = re.search(r'\[\[([^\]|#]+)(?:\|([^\]]+))?\]\]', part)
        if m:
            t, shown = m.group(1).strip(), (m.group(2) or m.group(1)).strip()
        else:
            t = shown = re.sub(r'\(.*?\)|[{}|\']', '', part).strip()
            if not t:
                continue
            t = ''  # no article
        if SKIP.match(shown) or SKIP.match(t):
            continue
        if not any(x[0] == t and x[1] == shown for x in out):
            out.append([t, shown])
    return out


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
        m = p and re.search(r'\|\s*(?:stadium|home_field|home_stadium|field)\s*=([^\n]*(?:\n(?!\s*\||\s*\}\})[^\n]*)*)', p['text'])
        st = parse(m.group(1)) if m else []
        key = f"{r['id']}|{r['s']}"
        if st:
            out[key] = st
            titles.update(t for t, _ in st if t)
        else:
            missing.append(key)
    # an unlinked name takes the article another season links under that name
    named = {}
    for st in out.values():
        for t, shown in st:
            if t:
                named.setdefault(shown, t)
                named.setdefault(t, t)
    for st in out.values():
        for x in st:
            x[0] = x[0] or named.get(x[1], '')
    json.dump(out, open(os.path.join(raw, 'stadium_seasons.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    open(os.path.join(raw, 'stadium_titles.txt'), 'w', encoding='utf8').write('\n'.join(sorted(titles)) + '\n')
    print(f'{len(out)} team-seasons with a stadium, {len(titles)} stadium articles; missing {len(missing)}:', missing[:40], file=sys.stderr)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
