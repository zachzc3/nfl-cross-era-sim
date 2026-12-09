"""rivalries.json: the Know Rivalry pairs mapped to franchise ids.

python -I scripts/build_rivalry.py . raw     # reads raw/rivalry_points.json (parse_rivalry.py)

Output: [[team A, team B, points A's fans give B, points B's fans give A], ...], most intense first.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from franchises import FRANCHISES  # noqa: E402


def main(site, raw):
    by_slug = {}
    for fid, (_, _, hist) in FRANCHISES.items():
        by_slug[re.sub(r'[^a-z0-9]+', '-', hist[-1][2].lower()).strip('-')] = fid
    out = []
    for a, b, pa, pb in json.load(open(os.path.join(raw, 'rivalry_points.json'), encoding='utf8')):
        ia, ib = (by_slug.get(re.sub(r'-\d+$', '', s)) for s in (a, b))
        if not ia or not ib:
            sys.exit(f'no franchise for {a} or {b}')
        out.append([ia, ib, pa, pb])
    json.dump(out, open(os.path.join(site, 'rivalries.json'), 'w', encoding='utf8'), separators=(',', ':'))
    print(len(out), 'rivalries', file=sys.stderr)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
