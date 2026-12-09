"""Franchise ids, names by season, colours and leagues.

Ids are FiveThirtyEight's franchise codes (nfl_elo.csv). Names are from each franchise's Wikipedia article.
"""

# id: (colour, second colour, [(first season, last season, name), ...])
FRANCHISES = {
    'ARI': ('#97233f', '#000000', [(1920, 1921, 'Racine Cardinals'), (1922, 1959, 'Chicago Cardinals'), (1960, 1987, 'St. Louis Cardinals'), (1988, 1993, 'Phoenix Cardinals'), (1994, 9999, 'Arizona Cardinals')]),
    'ATL': ('#a71930', '#000000', [(1966, 9999, 'Atlanta Falcons')]),
    'BAL': ('#241773', '#9e7c0c', [(1996, 9999, 'Baltimore Ravens')]),
    'BUF': ('#00338d', '#c60c30', [(1960, 9999, 'Buffalo Bills')]),
    'CAR': ('#0085ca', '#101820', [(1995, 9999, 'Carolina Panthers')]),
    'CHI': ('#0b162a', '#c83803', [(1920, 1920, 'Decatur Staleys'), (1921, 1921, 'Chicago Staleys'), (1922, 9999, 'Chicago Bears')]),
    'CIN': ('#fb4f14', '#000000', [(1968, 9999, 'Cincinnati Bengals')]),
    'CLE': ('#311d00', '#ff3c00', [(1946, 9999, 'Cleveland Browns')]),
    'DAL': ('#003594', '#869397', [(1960, 9999, 'Dallas Cowboys')]),
    'DEN': ('#fb4f14', '#002244', [(1960, 9999, 'Denver Broncos')]),
    'DET': ('#0076b6', '#b0b7bc', [(1930, 1933, 'Portsmouth Spartans'), (1934, 9999, 'Detroit Lions')]),
    'GB': ('#203731', '#ffb612', [(1921, 9999, 'Green Bay Packers')]),
    'HOU': ('#03202f', '#a71930', [(2002, 9999, 'Houston Texans')]),
    'IND': ('#002c5f', '#a2aaad', [(1953, 1983, 'Baltimore Colts'), (1984, 9999, 'Indianapolis Colts')]),
    'JAX': ('#006778', '#d7a22a', [(1995, 9999, 'Jacksonville Jaguars')]),
    'KC': ('#e31837', '#ffb81c', [(1960, 1962, 'Dallas Texans'), (1963, 9999, 'Kansas City Chiefs')]),
    'LAC': ('#0080c6', '#ffc20e', [(1960, 1960, 'Los Angeles Chargers'), (1961, 2016, 'San Diego Chargers'), (2017, 9999, 'Los Angeles Chargers')]),
    'LAR': ('#003594', '#ffa300', [(1937, 1945, 'Cleveland Rams'), (1946, 1994, 'Los Angeles Rams'), (1995, 2015, 'St. Louis Rams'), (2016, 9999, 'Los Angeles Rams')]),
    'MIA': ('#008e97', '#fc4c02', [(1966, 9999, 'Miami Dolphins')]),
    'MIN': ('#4f2683', '#ffc62f', [(1961, 9999, 'Minnesota Vikings')]),
    'NE': ('#002244', '#c60c30', [(1960, 1970, 'Boston Patriots'), (1971, 9999, 'New England Patriots')]),
    'NO': ('#d3bc8d', '#101820', [(1967, 9999, 'New Orleans Saints')]),
    'NYG': ('#0b2265', '#a71930', [(1925, 9999, 'New York Giants')]),
    'NYJ': ('#125740', '#ffffff', [(1960, 1962, 'New York Titans'), (1963, 9999, 'New York Jets')]),
    'OAK': ('#000000', '#a5acaf', [(1960, 1981, 'Oakland Raiders'), (1982, 1994, 'Los Angeles Raiders'), (1995, 2019, 'Oakland Raiders'), (2020, 9999, 'Las Vegas Raiders')]),
    'PHI': ('#004c54', '#a5acaf', [(1933, 9999, 'Philadelphia Eagles')]),
    'PIT': ('#101820', '#ffb612', [(1933, 1939, 'Pittsburgh Pirates'), (1940, 9999, 'Pittsburgh Steelers')]),
    'SEA': ('#002244', '#69be28', [(1976, 9999, 'Seattle Seahawks')]),
    'SF': ('#aa0000', '#b3995d', [(1946, 9999, 'San Francisco 49ers')]),
    'TB': ('#d50a0a', '#34302b', [(1976, 9999, 'Tampa Bay Buccaneers')]),
    'TEN': ('#0c2340', '#4b92db', [(1960, 1996, 'Houston Oilers'), (1997, 1998, 'Tennessee Oilers'), (1999, 9999, 'Tennessee Titans')]),
    'WSH': ('#5a1414', '#ffb612', [(1932, 1932, 'Boston Braves'), (1933, 1936, 'Boston Redskins'), (1937, 2019, 'Washington Redskins'), (2020, 2021, 'Washington Football Team'), (2022, 9999, 'Washington Commanders')]),
}

# Defunct teams and 1920-21 opponents: one name each (the name they played under most).
DEFUNCT = {
    'RII': 'Rock Island Independents', 'STP': 'St. Paul Ideals', 'AKR': 'Akron Pros', 'WHE': 'Wheeling Stogies',
    'BFF': 'Buffalo All-Americans', 'WBU': 'West Buffalo', 'DAY': 'Dayton Triangles', 'COL': 'Columbus Panhandles',
    'MUN': 'Muncie Flyers', 'RCH': 'Rochester Jeffersons', 'ABU': 'All-Buffalo', 'MUT': 'Muncie Tigers',
    'CBD': 'Canton Bulldogs', 'PTQ': 'Pitcairn Quakers', 'HAM': 'Hammond Pros', 'KEW': 'Kewanee Walworths',
    'TLM': 'Toledo Maroons', 'DHR': 'Detroit Heralds', 'CLP': 'Cleveland Panthers', 'CHT': 'Chicago Tigers',
    'CTI': 'Cleveland Tigers', 'FTP': 'Fort Wayne Pyramids', 'UTI': 'Union AA of Phoenixville', 'CNC': 'Cincinnati Celts',
    'FTW': 'Fort Wayne Friars', 'MCK': 'McKeesport Olympics', 'SYR': 'Syracuse Pros', 'LOG': 'Chicago Logan Squares',
    'RCK': 'Rockford Athletic Club', 'ATN': 'Cincinnati Athletic Club', 'ZAN': 'Zanesville Mark Grays', 'PUL': 'Pullman Thorobreds',
    'THO': 'Thorn Tornadoes', 'CHL': 'Chicago Boosters', 'GAR': 'Gary Elks', 'MNM': 'Minneapolis Marines',
    'ROS': 'Rochester Scalpers', 'LAN': 'Lansing Oldsmobile', 'ELY': 'Elyria Pros', 'CHB': 'Chicago Blues',
    'WJA': 'Washington Senators', 'WGC': 'West Green Bay', 'DTM': 'Detroit Maroons', 'CWP': 'Columbus Wagner Pirates',
    'UAP': 'Union AA', 'RIC': 'Richmond', 'CST': 'Chicago Stayms', 'CCL': 'Cincinnati Celts',
    'MNN': 'Minneapolis Marines', 'DTI': 'Detroit Tigers', 'ECG': 'Evansville Crimson Giants', 'LOU': 'Louisville Brecks',
    'NG1': 'New York Brickley Giants', 'TON': 'Tonawanda Kardex', 'SEN': 'Washington Senators', 'OOR': 'Oorang Indians',
    'MIL': 'Milwaukee Badgers', 'TOL': 'Toledo Maroons', 'RAC': 'Racine Legion', 'DUL': 'Duluth Kelleys',
    'SLA': 'St. Louis All-Stars', 'CIB': 'Cleveland Bulldogs', 'FYJ': 'Frankford Yellow Jackets', 'KEN': 'Kenosha Maroons',
    'KCB': 'Kansas City Blues', 'DPN': 'Detroit Panthers', 'PTB': 'Pottsville Maroons', 'PRV': 'Providence Steam Roller',
    'BRL': 'Brooklyn Lions', 'LAB': 'Los Angeles Buccaneers', 'HRT': 'Hartford Blues', 'NYA': 'New York Yankees',
    'DWL': 'Detroit Wolverines', 'TOR': 'Orange Tornadoes', 'SIS': 'Staten Island Stapletons', 'BKN': 'Brooklyn Dodgers',
    'CLI': 'Cleveland Indians', 'RED': 'Cincinnati Reds', 'GUN': 'St. Louis Gunners', 'STG': 'Phil-Pitt Steagles',
    'CRP': 'Card-Pitt', 'BYK': 'Boston Yanks', 'MSA': 'Miami Seahawks', 'BBA': 'Buffalo Bills (AAFC)',
    'BDA': 'Brooklyn Dodgers (AAFC)', 'NAA': 'New York Yankees (AAFC)', 'LDA': 'Los Angeles Dons', 'CRA': 'Chicago Rockets',
    'BCL': 'Baltimore Colts', 'NYY': 'New York Yanks', 'DTX': 'Dallas Texans',
}

AAFC = {'CLE', 'SF', 'MSA', 'BBA', 'BDA', 'NAA', 'LDA', 'CRA', 'BCL'}  # 1946-49 (BCL 1947-49)
AFL = {'NE', 'DEN', 'LAC', 'KC', 'OAK', 'TEN', 'NYJ', 'BUF', 'MIA', 'CIN'}  # 1960-69


def league(fid, season):
    if 1946 <= season <= 1949 and fid in AAFC:
        return 'AAFC'
    if 1960 <= season <= 1969 and fid in AFL:
        return 'AFL'
    return 'NFL'


OVERRIDE = {('CIB', 1923): 'Cleveland Indians', ('BFF', 1924): 'Buffalo Bisons', ('BFF', 1925): 'Buffalo Bisons',
            ('BFF', 1926): 'Buffalo Rangers', ('BFF', 1927): 'Buffalo Bisons', ('BFF', 1929): 'Buffalo Bisons',
            ('BKN', 1944): 'Brooklyn Tigers', ('COL', 1923): 'Columbus Tigers', ('COL', 1924): 'Columbus Tigers',
            ('COL', 1925): 'Columbus Tigers', ('COL', 1926): 'Columbus Tigers', ('AKR', 1926): 'Akron Indians'}


def name(fid, season):
    if (fid, season) in OVERRIDE:
        return OVERRIDE[(fid, season)]
    if fid in FRANCHISES:
        for a, b, n in FRANCHISES[fid][2]:
            if a <= season <= b:
                return n
        return FRANCHISES[fid][2][-1][2]
    return DEFUNCT.get(fid, fid)


# nflverse codes -> FiveThirtyEight franchise codes
NFLVERSE = {'LA': 'LAR', 'STL': 'LAR', 'LV': 'OAK', 'SD': 'LAC', 'WAS': 'WSH'}

# NFL champions decided by standings, before the first title game (1933); 1932 had a playoff game.
STANDINGS_CHAMPS = {1920: 'AKR', 1921: 'CHI', 1922: 'CBD', 1923: 'CBD', 1924: 'CIB', 1925: 'ARI', 1926: 'FYJ',
                    1927: 'NYG', 1928: 'PRV', 1929: 'GB', 1930: 'GB', 1931: 'GB'}
