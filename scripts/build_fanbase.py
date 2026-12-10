"""Build fanbase.json and counties.json for the Fanbase tab.

Inputs (download into raw/census/ first, see README):
  counties-10m.json  us-atlas 3 county shapes (ISC licence, from Census cartographic boundaries)
  co-est2020.csv     Census Bureau county population estimates, vintage 2020 (public domain)
  stadiums.json      the site's own team-season stadium list (Wikipedia)
  ../pageviews.json  English Wikipedia views of each team's article, 2023-25 (CC0; scripts/fetch_pageviews.py)
  ../demog/history.json, ../demog/demog.json  copied from the site owner's state-migration repo (built there from
                     Census Bureau tables, public domain): county population at every census, and race and Hispanic
                     origin by county for 2000, 2010, 2020 and 2024
  ../demog/births.json  also from state-migration: residents of each state by state of birth, every census 1920-2000
                     (IPUMS USA samples) and 2005-2024 (Census ACS microdata)

Writes:
  counties.json  the us-atlas topology, unchanged apart from the nation object
  fanbase.json   {pop:{fips:population 2020}, cy:[census years], ph:{fips:[population in each]}, hy:[2000,2010,2020,2024],
                 hs:{fips:[Hispanic share in each, per mille]},
                 by:[birthplace years], bp:{state fips:[[birth state fips, per mille of residents] for each year]}, loc:{team:[[fromYear,lat,lon],...]}, pv:{team:views}}
"""
import csv, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'raw', 'census')

topo = json.load(open(os.path.join(RAW, 'counties-10m.json'), encoding='utf-8'))
topo['objects'].pop('nation', None)
ids = {g['id'] for g in topo['objects']['counties']['geometries']}

pop = {}
with open(os.path.join(RAW, 'co-est2020.csv'), encoding='latin-1') as f:
    for r in csv.DictReader(f):
        if r['SUMLEV'] != '050':
            continue
        pop[r['STATE'] + r['COUNTY']] = int(r['POPESTIMATE2020'])
# us-atlas still has a few older county codes
pop.setdefault('46113', pop.get('46102', 0))  # Shannon -> Oglala Lakota, SD
pop.setdefault('02270', pop.get('02158', 0))  # Wade Hampton -> Kusilvak, AK
if '02261' in ids and '02261' not in pop:      # Valdez-Cordova, split in 2019
    pop['02261'] = pop.get('02063', 0) + pop.get('02066', 0)
missing = sorted(i for i in ids if i not in pop)
print('counties', len(ids), 'with population', len(ids) - len(missing), 'missing', missing[:10])

st = json.load(open(os.path.join(ROOT, 'stadiums.json'), encoding='utf-8'))
coords = {}
for key, lst in st['ts'].items():
    team, year = key.split('|')
    for idx, _ in lst:
        s = st['s'][idx]
        if s[3] is not None:
            coords.setdefault(team, {})[int(year)] = (round(s[3], 3), round(s[4], 3))
            break

teams = json.load(open(os.path.join(ROOT, 'teams.json'), encoding='utf-8'))
loc = {}
for t in teams:
    yrs = coords.get(t['id'], {})
    if not yrs:
        print('no location', t['id'])
        continue
    runs, prev = [], None
    for y in range(t['first'], t['last'] + 1):
        if y in yrs:
            c = yrs[y]
        else:  # nearest season with a placed stadium
            c = yrs[min(yrs, key=lambda k: abs(k - y))]
        if c != prev:
            runs.append([y, c[0], c[1]])
            prev = c
    loc[t['id']] = runs

json.dump(topo, open(os.path.join(ROOT, 'counties.json'), 'w'), separators=(',', ':'))
pv = json.load(open(os.path.join(ROOT, 'raw', 'pageviews.json'), encoding='utf-8'))
DEM = os.path.join(ROOT, 'raw', 'demog')
hist = json.load(open(os.path.join(DEM, 'history.json'), encoding='utf-8'))
dem = json.load(open(os.path.join(DEM, 'demog.json'), encoding='utf-8'))
keep = [i for i, y in enumerate(hist['cy']) if y >= 1920]
cy = [hist['cy'][i] for i in keep]
ph, hs = {}, {}
for k in ids:
    if k in hist['c']:
        ph[k] = [hist['c'][k][i] or 0 for i in keep]
    if k in dem['c']:
        hs[k] = [round(1000 * r[1] / r[0]) if r and r[0] else 0 for r in dem['c'][k]]
print('population history', len(ph), 'Hispanic share', len(hs))
# state index 0-50 in births.json is alphabetical = FIPS order, DC included; 51 Puerto Rico, 52 abroad
births = json.load(open(os.path.join(DEM, 'births.json'), encoding='utf-8'))['years']
SF = sorted({k[:2] for k in ids})
by = [int(y) for y in births if int(y) >= 1920]
bp = {f: [] for f in SF}
hg = {f: [] for f in SF}  # per mille of residents born in the state itself (not elsewhere in the U.S., not abroad)
for y in by:
    tot, m, own = {}, {}, {}
    for r, b, n in births[str(y)]:
        tot[r] = tot.get(r, 0) + n
        if b == r:
            own[r] = n
        if b <= 50 and b != r:
            m[(r, b)] = n
    for r, f in enumerate(SF):
        bp[f].append([[SF[b], round(1000 * n / tot[r])] for (rr, b), n in sorted(m.items()) if rr == r and 1000 * n / tot[r] >= 1])
        hg[f].append(round(1000 * own.get(r, 0) / tot[r]) if tot.get(r) else 0)
print('birthplace years', by)
json.dump({'pop': {k: v for k, v in pop.items() if k in ids}, 'cy': cy, 'ph': ph, 'hy': dem['hy'], 'hs': hs, 'by': by, 'bp': bp, 'hg': hg,
           'loc': loc, 'pv': pv},
          open(os.path.join(ROOT, 'fanbase.json'), 'w'), separators=(',', ':'))
print('teams placed', len(loc), 'of', len(teams))
