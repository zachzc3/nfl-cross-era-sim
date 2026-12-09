"""Fan rivalry points from the Know Rivalry project (knowrivalry.com, CC BY-SA), NFL team pages.

python -I scripts/parse_rivalry.py raw/knowrivalry > raw/rivalry_points.json

Each team page lists its rivals with the rivalry points its fans give the rival (0-100: fans split 100 points
among the teams they see as rivals), the points the rival's fans give back, and their sum (0-200).
Output: [[team slug A, team slug B, points A gives B, points B gives A], ...], one row per pair.
"""
import json
import os
import re
import sys

ROW = re.compile(r'href="/team/([a-z0-9-]+)/rival/([a-z0-9-]+)/".*?team-a-pts">([\d.]+)<.*?total-pts">([\d.]+)<.*?team-b-pts">([\d.]+)<', re.S)


def main(d):
    pairs = {}
    for f in sorted(os.listdir(d)):
        if f == 'league.html' or not f.endswith('.html'):
            continue
        for a, b, pa, tot, pb in ROW.findall(open(os.path.join(d, f), encoding='utf8').read()):
            key = tuple(sorted((a, b)))
            row = [a, b, float(pa), float(pb)] if key == (a, b) else [b, a, float(pb), float(pa)]
            pairs[key] = row
    json.dump(sorted(pairs.values(), key=lambda r: -(r[2] + r[3])), sys.stdout, indent=0)
    print(f'{len(pairs)} rival pairs', file=sys.stderr)


if __name__ == '__main__':
    main(sys.argv[1])
