"""Monthly English Wikipedia page views of each active team's article, 2023-2025.

Wikimedia pageview data is released under CC0. Writes raw/pageviews.json {team: views}.
Run: python -I scripts/fetch_pageviews.py
"""
import json, os, time, urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = 'cross-era-sim-data/1.0 (static sports history site; contact via GitHub)'
teams = json.load(open(os.path.join(ROOT, 'teams.json'), encoding='utf-8'))
out = {}
for t in teams:
    if not t['active']:
        continue
    title = urllib.parse.quote(t['nm'].replace(' ', '_'), safe='')
    url = ('https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/'
           f'all-access/user/{title}/monthly/2023010100/2025123100')
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    for wait in (5, 15, 45, 90):
        try:
            items = json.load(urllib.request.urlopen(req))['items']
            break
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            time.sleep(wait)
    out[t['id']] = sum(i['views'] for i in items)
    print(t['id'], t['nm'], len(items), out[t['id']])
    time.sleep(3)
json.dump(out, open(os.path.join(ROOT, 'raw', 'pageviews.json'), 'w'), indent=1)
