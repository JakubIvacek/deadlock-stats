"""Shared, real data prep for the three Deadlock canvases (from digest.json + raw API files)."""
import json, re, datetime as dt, html

D = json.load(open('/home/keno/Documents/Github/Deadlock_app/design/digest.json'))
RAW = '/home/keno/Documents/Github/Deadlock_app/design/data/'


def slug(s):
    return re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')


def esc(s):
    return html.escape(str(s), quote=True)


def pct(x, d=1):
    return f"{x*100:.{d}f}%"


def num(n):
    return f"{n:,}"


def short(n):
    if n >= 1_000_000:
        return f"{n/1_000_000:.2f}M"
    if n >= 1000:
        return f"{n/1000:.1f}k"
    return str(n)


def mmss(s):
    return f"{s//60}:{s%60:02d}"


def date(ts, fmt='%b %d, %Y'):
    return dt.datetime.fromtimestamp(ts, dt.UTC).strftime(fmt).replace(' 0', ' ')


GLOBAL = D['global']
TIER = D['tier_list']
for i, h in enumerate(TIER):
    h['rank'] = i + 1
    wr = h['win_rate']
    h['tier'] = 'S' if wr >= .54 else 'A' if wr >= .52 else 'B' if wr >= .50 else 'C' if wr >= .48 else 'D'
TIERS = {t: [h for h in TIER if h['tier'] == t] for t in 'SABCD'}
BYNAME = {h['name']: h for h in TIER}

MK = D['mo_and_krill']
MKS = MK['summary']
MK_RANK = BYNAME['Mo & Krill']['rank']

PATCHES = D['patches']
for p in PATCHES:
    p['posted'] = dt.datetime.fromisoformat(p['date'].replace('Z', '+00:00')).strftime('%b %d, %Y').replace(' 0', ' ')
LEAD = D['leaderboard_eu_top10']

# Ability orders: name -> image key
ABIL = ['Scorn', 'Sand Blast', 'Burrow', 'Combo']
ORDERS = MK['ability_orders']
BEST_ORDER = max(ORDERS, key=lambda o: o['win_rate'])

# Items
POP = MK['popular_items']
BEST = MK['best_items']
CORE = POP[:6]

# weapon items computed from the raw per-item stats, same formulas as the digest
_items = {i['id']: i for i in json.load(open(RAW + 'items.json'))}
_stats = json.load(open(RAW + 'mk-item-stats.json'))
WEAPON = []
for s in _stats:
    i = _items.get(s['item_id'])
    if not i or i.get('item_slot_type') != 'weapon':
        continue
    WEAPON.append(dict(name=i['name'], slot='weapon', tier=i.get('item_tier'), cost=i.get('cost'),
                       win_rate=s['wins'] / s['matches'], pick_rate=s['matches'] / MKS['matches'],
                       matches=s['matches'], avg_buy_min=round(s['avg_buy_time_s'] / 60, 1)))
WEAPON.sort(key=lambda r: -r['matches'])
WEAPON = WEAPON[:4]
SPIRIT = [i for i in POP if i['slot'] == 'spirit']
VITAL = [i for i in POP if i['slot'] == 'vitality']

# Community builds: tags are unresolved numeric ids, so show build section names instead
_b = json.load(open(RAW + 'mk-builds.json'))
BUILDS = []
for b in _b:
    h = b['hero_build']
    cats = []
    for c in h['details']['mod_categories']:
        n = c['name'].strip()
        if n.startswith('#') or 'fuck' in n.lower() or n in cats or not c['mods']:
            continue
        cats.append(n)
    BUILDS.append(dict(name=h['name'].strip(), favorites=b['num_favorites'], updated=date(h['last_updated_timestamp']),
                       version=h['version'], sections=len(h['details']['mod_categories']),
                       items=sum(len(c['mods']) for c in h['details']['mod_categories']), cats=cats[:3]))

# Player
P = D['player']
RANKS = D['ranks']
P_RANK = RANKS[P['rank']['rank']]
P_RANK_NAME = f"{P_RANK['name']} {P['rank']['subrank']}"
MATCHES = P['recent_matches']
for m in MATCHES:
    m['kda'] = (m['player_kills'] + m['player_assists']) / max(1, m['player_deaths'])
    m['date'] = date(m['start_time'], '%b %d')
    m['time'] = date(m['start_time'], '%H:%M')
    m['dur'] = mmss(m['match_duration_s'])
    m['rank_name'] = f"{RANKS[m['badge']//10]['name']} {m['badge']%10}"
WINS = sum(1 for m in MATCHES if m['won'])
LOSSES = len(MATCHES) - WINS
AVG_KDA = sum(m['player_kills'] + m['player_assists'] for m in MATCHES) / sum(m['player_deaths'] for m in MATCHES)
AVG_NW = sum(m['net_worth'] for m in MATCHES) / len(MATCHES)
AVG_K = sum(m['player_kills'] for m in MATCHES) / 20
AVG_D = sum(m['player_deaths'] for m in MATCHES) / 20
AVG_A = sum(m['player_assists'] for m in MATCHES) / 20
RANK_FROM = MATCHES[-1]['rank_name']
STREAK = P['rank']['last_match']['player_rank_initial_win_streak']
HSTATS = sorted(P['hero_stats'], key=lambda h: -h['matches_played'])
for h in HSTATS:
    h['wr'] = h['wins'] / h['matches_played']
    h['kda'] = (h['kills'] + h['assists']) / max(1, h['deaths'])
    h['last'] = date(h['last_played'])
MATES = P['frequent_teammates']
for t in MATES:
    t['wr'] = t['wins'] / t['matches']

# hero icons that were uploaded
ICON_HEROES = set([h['name'] for h in TIER[:10]] + ['Mo & Krill', 'Pocket', 'Mina', 'Mirage', 'Sinclair', 'The Doorman', 'Viscous', 'Yamato', 'Dynamo', 'Celeste'])
ITEM_IMG = set(i['name'] for i in CORE + BEST)


def initials(n):
    w = [x for x in re.split(r'[^A-Za-z]+', n) if x]
    return (w[0][0] + (w[1][0] if len(w) > 1 else w[0][1])).upper()


ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
         'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII', 'XXIX', 'XXX', 'XXXI', 'XXXII', 'XXXIII', 'XXXIV', 'XXXV', 'XXXVI',
         'XXXVII', 'XXXVIII', 'XXXIX', 'XL', 'XLI', 'XLII', 'XLIII', 'XLIV']

NAV = [('Home', 'Main.dc.html'), ('Heroes', 'Hero.dc.html'), ('Items', 'Items.dc.html'), ('Builds', 'Items.dc.html#builds'),
       ('Players', 'Player.dc.html'), ('Leaderboard', 'Main.dc.html#leaderboard')]


def page(title, helmet, body, w, h):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{esc(title)}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
{helmet}
</helmet>
{body}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
class Component extends DCLogic {{
  renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
'''
