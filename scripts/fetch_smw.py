"""Fetch Sports Media Watch's NFL viewership articles through the site's public WordPress API, one request at a time.

python -I scripts/fetch_smw.py <first year> <last year>

Writes raw/smw/posts.jsonl: {id, date, link, title, text} for every post in the site's ratings category whose title or
text mentions the NFL, published September of <first year> through February after <last year>. Skips posts already
fetched. The site's figures are published on the TV ratings tab credited and linked to each article (see README).
"""
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'raw', 'smw')
UA = 'sports-history-data-builder/1.0 (personal research script; one request at a time)'
API = 'https://www.sportsmediawatch.com/wp-json/wp/v2/'


def get(path, **q):
    url = API + path + '?' + urllib.parse.urlencode(q)
    for attempt in range(6):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=60)
            return json.loads(r.read()), int(r.headers.get('X-WP-TotalPages', '1'))
        except urllib.error.HTTPError as e:
            if e.code == 400:                      # past the last page
                return [], 0
            print('retry', e, file=sys.stderr)
        except Exception as e:
            print('retry', e, file=sys.stderr)
        time.sleep(5 * (attempt + 1))
    raise SystemExit('API kept failing')


def text_of(h):
    h = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', h, flags=re.S)
    h = re.sub(r'</(p|li|h\d|tr)>', '\n', h)
    h = re.sub(r'<[^>]+>', ' ', h)
    return re.sub(r'[ \t]+', ' ', html.unescape(h)).strip()


def main(y0, y1):
    os.makedirs(OUT, exist_ok=True)
    op = os.path.join(OUT, 'posts.jsonl')
    have = set()
    if os.path.exists(op):
        have = {json.loads(l)['id'] for l in open(op, encoding='utf8')}
    cats, _ = get('categories', search='ratings', _fields='id,name,slug')
    cat = next(c['id'] for c in cats if c['slug'] == 'ratings')
    n = 0
    with open(op, 'a', encoding='utf8') as f:
        page = 1
        while True:
            posts, pages = get('posts', categories=cat, search='NFL', per_page=100, page=page,
                               after=f'{y0}-08-15T00:00:00', before=f'{y1 + 1}-02-28T23:59:59',
                               _fields='id,date,link,title,content')
            for p in posts:
                if p['id'] in have:
                    continue
                f.write(json.dumps({'id': p['id'], 'date': p['date'], 'link': p['link'],
                                    'title': html.unescape(p['title']['rendered']),
                                    'text': text_of(p['content']['rendered'])}, ensure_ascii=False) + '\n')
                n += 1
            print('page', page, 'of', pages, file=sys.stderr)
            if page >= pages or not posts:
                break
            page += 1
            time.sleep(3)
    print('new posts', n, file=sys.stderr)


if __name__ == '__main__':
    main(int(sys.argv[1]), int(sys.argv[2]))
