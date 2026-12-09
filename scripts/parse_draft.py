"""Parse every pick from Wikipedia's yearly draft articles (raw/wiki_draft/pages.jsonl, from fetch_wiki.py).

python -I scripts/parse_draft.py raw          # writes raw/draft_rows.json and raw/college_titles.txt

Two formats: {{NFLDraft-row}} templates (most years; probowl=yes, hof=yes) and plain wikitables (older years), where a
legend gives each cell colour a meaning (Pro Bowler, AFL All-Star, Hall of Famer) and "HOF" may follow a name.
Each row: [league, year, round, pick, team name, player, player article, position, college shown, college article].
"""
import json
import os
import re
import sys


def templates(text, name):
    out, i = [], 0
    pat = re.compile(r'\{\{\s*' + name + r'\s*\|', re.I)
    while True:
        m = pat.search(text, i)
        if not m:
            return out
        j, depth = m.start(), 0
        while j < len(text):
            if text.startswith('{{', j):
                depth += 1
                j += 2
            elif text.startswith('}}', j):
                depth -= 1
                j += 2
                if depth == 0:
                    break
            else:
                j += 1
        out.append(text[m.end():j - 2])
        i = j


def split_top(s, sep='|'):
    """Split on sep outside [[ ]] and {{ }}."""
    parts, depth, cur, i = [], 0, '', 0
    while i < len(s):
        if s.startswith('[[', i) or s.startswith('{{', i):
            depth += 1
            cur += s[i:i + 2]
            i += 2
        elif s.startswith(']]', i) or s.startswith('}}', i):
            depth -= 1
            cur += s[i:i + 2]
            i += 2
        elif s.startswith(sep, i) and depth == 0:
            parts.append(cur)
            cur = ''
            i += len(sep)
        else:
            cur += s[i]
            i += 1
    parts.append(cur)
    return parts


def strip_refs(s):
    s = re.sub(r'<ref[^>]*/>', '', s)
    s = re.sub(r'<ref[^>]*>.*?</ref>', '', s, flags=re.S)
    s = re.sub(r'\{\{\s*(?:efn|refn|sfn|cite)[^{}]*(?:\{\{[^{}]*\}\}[^{}]*)*\}\}', '', s, flags=re.I)
    return s


def plain(s):
    s = strip_refs(s)
    s = re.sub(r'<sup>.*?</sup>|<small>.*?</small>', '', s, flags=re.S)
    s = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', s)
    s = re.sub(r'\{\{\s*(?:sortname)\s*\|([^|}]*)\|([^|}]*)[^}]*\}\}', r'\1 \2', s, flags=re.I)
    s = re.sub(r'\{\{\s*(?:sort|nowrap)\s*\|(?:[^|}]*\|)?([^|}]*)\}\}', r'\1', s, flags=re.I)
    s = re.sub(r'\{\{[^{}]*\}\}', '', s)
    s = re.sub(r"<[^>]+>|'''?", '', s)
    return re.sub(r'\s+', ' ', s).replace('&nbsp;', ' ').strip(' *†‡§#^')


def first_link(s):
    m = re.search(r'\[\[([^\]|#]+)', strip_refs(s))
    return m.group(1).strip() if m else ''


def parse_template(body):
    kv = {}
    for part in split_top(body):
        if '=' in part:
            k, v = part.split('=', 1)
            kv[k.strip().lower()] = v.strip()
    return kv


def parse_tables(text, league, year):
    rows = []
    legend = {}
    leg = text[:text.find('{|class="wikitable') if '{|class="wikitable' in text else len(text)]
    for m in re.finditer(r'background(?:-color)?\s*:\s*([#\w]+)[^|\n]*\|\s*\n?\|?\s*=?\s*(\[\[[^\]]*\]\][^\n|]*)', leg):
        what = m.group(2).lower()
        col = m.group(1).lower()
        if 'hall of fame' in what:
            legend[col] = 'hof'
        elif 'pro bowl' in what:
            legend[col] = 'pb'
        elif 'all-star' in what or 'all star' in what:
            legend[col] = 'as'
    rnd = None
    pos = 0
    head_team = ''
    for m in re.finditer(r'(===?\s*Round\s+(\d+)\s*===?)|(\n==+\s*(?!Round)([^=\n]+?)\s*==+)|(\{\|[^\n]*wikitable.*?\n\|\})', text, re.S | re.I):
        if m.group(1):
            rnd = int(m.group(2))
            continue
        if m.group(3):
            head_team = plain(m.group(4))  # 1960 AFL draft: one table per team, under the team's heading
            continue
        tbl = m.group(5)
        lines = tbl.split('\n')
        header = []
        for l in lines:
            if l.startswith('!'):
                header += [plain(split_top(h)[-1]).lower() for h in re.split(r'!!|\n!', l.lstrip('!'))]
        if not any('player' in h or 'name' in h for h in header):
            continue
        col = {}
        for i, h in enumerate(header):
            for key, pat in (('round', r'^(rnd|round)'), ('pick', r'pick|overall|^#|^no'), ('team', r'team|club'), ('player', r'player|name'),
                             ('pos', r'pos'), ('college', r'college|school')):
                if key not in col and re.search(pat, h):
                    col[key] = i
                    break
        if 'player' not in col:
            continue
        for chunk in re.split(r'\n\|-[^\n]*', tbl):
            cl = [l for l in chunk.split('\n') if l.startswith('|') and not l.startswith('|}') and not l.startswith('{|')]
            if not cl:
                continue
            cells = []
            for l in cl:
                cells += split_top(re.sub(r'^\|\|?', '', l), '||')
            vals, flags = [], set()
            for c in cells:
                parts = split_top(c)
                attr, val = (parts[0], '|'.join(parts[1:])) if len(parts) > 1 and re.search(r'style|align|bgcolor|rowspan|colspan', parts[0]) else ('', c)
                vals.append((attr, val))
            if len(vals) < len(col) - 1:
                continue
            get = lambda k: vals[col[k]] if k in col and col[k] < len(vals) else ('', '')
            pattr, pval = get('player')
            for c in re.findall(r'background(?:-color)?\s*:\s*([#\w]+)', pattr + get('pick')[0] + ' '.join(a for a, _ in vals)):
                if c.lower() in legend:
                    flags.add(legend[c.lower()])
            if re.search(r'<sup>\s*HOF', pval):
                flags.add('hof')
            player = plain(pval)
            if not player or player.lower() in ('player', 'name'):
                continue
            pk = plain(get('pick')[1])
            pk = int(re.sub(r'\D', '', pk)) if re.sub(r'\D', '', pk) else None
            rd = plain(get('round')[1]) if 'round' in col else ''
            rd = int(re.sub(r'\D', '', rd)) if re.sub(r'\D', '', rd) else rnd
            team = plain(re.sub(r'<sup>.*?</sup>', '', get('team')[1], flags=re.S)) if 'team' in col else head_team
            cval = get('college')[1]
            rows.append(dict(lg=league, y=year, r=rd, p=pk, team=team, nm=player, link=first_link(pval), pos=plain(get('pos')[1]),
                             col=plain(cval), clink=first_link(cval), hof='hof' in flags, pb=bool(flags & {'pb', 'as', 'hof'} - {'hof'}) or 'pb' in flags or 'as' in flags))
            pos += 1
    return rows


def main(raw):
    out = []
    for line in open(os.path.join(raw, 'wiki_draft', 'pages.jsonl'), encoding='utf8'):
        p = json.loads(line)
        if not p['text']:
            continue
        year, league = int(p['q'][:4]), p['q'][5:8]
        text = p['text']
        tpl = templates(text, 'NFLDraft-row')
        rows = []
        for body in tpl:
            kv = parse_template(body)
            if kv.get('undrafted', '').lower().startswith('y') or not kv.get('last'):
                continue
            name = plain(f"{kv.get('first', '')} {kv.get('last', '')}")
            dab = kv.get('dab', '')
            link = (dab if '(' in dab else f"{name} ({dab})") if dab else name
            if kv.get('playerpageexists', 'yes').lower().startswith('n'):
                link = ''
            rd = re.sub(r'\D', '', kv.get('round', ''))
            pk = re.sub(r'\D', '', kv.get('picknum', ''))
            rows.append(dict(lg=league, y=year, r=int(rd) if rd else None, p=int(pk) if pk else None, team=plain(kv.get('team', '')),
                             nm=name, link=link, pos=plain(kv.get('position', '')), col=plain(kv.get('collegelink') or kv.get('college', '')),
                             cfull=plain(kv.get('college', '')), clink=plain(kv.get('collegeteam', '')),
                             hof=kv.get('hof', '').lower().startswith('y'), pb=kv.get('probowl', '').lower().startswith('y')))
        if len(rows) < 50:
            rows += parse_tables(text, league, year)
        out += rows
        print(p['q'], len(tpl), len(rows), file=sys.stderr)
    json.dump(out, open(os.path.join(raw, 'draft_rows.json'), 'w', encoding='utf8'), ensure_ascii=False)
    titles = sorted({r['cfull'] for r in out if r.get('cfull')})
    open(os.path.join(raw, 'college_titles.txt'), 'w', encoding='utf8').write('\n'.join(titles) + '\n')
    print(len(out), 'picks', file=sys.stderr)


if __name__ == '__main__':
    main(sys.argv[1])
