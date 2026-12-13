"""Canvas A: Occult Deco, Brass & Ink."""
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from data import *

U = json.load(open(os.path.join(os.path.dirname(__file__), 'urls_A.json')))
OUT = '/tmp/claude-1000/s/404402901355/scratchpad/A/project/'

INK, PANEL, PANEL2 = '#0C0D10', '#14151A', '#1B1C22'
BRASS, DIM, RULE = '#CDAA62', '#5E4E2E', '#26272D'
TXT, MUT, VER = '#EDE7D8', '#A8A090', '#5DB39B'

HELMET = f'''<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Limelight&amp;family=Jost:wght@400;500;600&amp;display=swap">
<style>
body{{margin:0;background:{INK}}}
a{{color:{BRASS}}}a:hover{{color:#E8CD8E}}
:focus-visible{{outline:2px solid {BRASS};outline-offset:3px}}
.d{{font-family:Limelight,'Didot',serif;font-weight:400;letter-spacing:.02em}}
.fr{{position:relative;border:1px solid {DIM};box-shadow:inset 0 0 0 5px {PANEL},inset 0 0 0 6px #3A311F;background:linear-gradient({BRASS},{BRASS}) 0 0/7px 7px no-repeat border-box,linear-gradient({BRASS},{BRASS}) 100% 0/7px 7px no-repeat border-box,linear-gradient({BRASS},{BRASS}) 0 100%/7px 7px no-repeat border-box,linear-gradient({BRASS},{BRASS}) 100% 100%/7px 7px no-repeat border-box,{PANEL}}}
.fr::before{{content:"";position:absolute;top:-5px;left:50%;width:8px;height:8px;background:{BRASS};transform:translateX(-50%) rotate(45deg)}}
.sh{{display:flex;align-items:center;gap:20px;margin:0;font-size:30px;color:{BRASS}}}
.sh::after{{content:"";flex:1;height:3px;border-top:1px solid {DIM};border-bottom:1px solid {DIM}}}
.t{{width:100%;border-collapse:separate;border-spacing:0;overflow:clip;font-variant-numeric:tabular-nums}}
.t th{{font:500 12px Jost,sans-serif;letter-spacing:.06em;text-transform:uppercase;color:{MUT};text-align:left;padding:10px 12px;border-bottom:1px solid {DIM}}}
.t td{{padding:9px 12px;border-bottom:1px solid {RULE};font-size:15px}}
.t .rh{{text-align:left;padding:8px 12px;border-bottom:1px solid {RULE};font:500 15px Jost,sans-serif;color:{TXT};text-transform:none;letter-spacing:0}}
.t tbody tr:last-child td,.t tbody tr:last-child th{{border-bottom:none}}
.n{{text-align:right !important}}
.tc td,.tc th{{padding-left:8px !important;padding-right:8px !important}}
.mono{{width:30px;height:30px;box-sizing:border-box;border:1px solid {DIM};display:grid;place-items:center;font:12px Limelight,serif;color:{BRASS};flex:none}}
.nl{{display:flex;align-items:center;min-height:44px;padding:0 14px;color:{TXT};text-decoration:none;font-size:15px;letter-spacing:.04em}}
.nl[aria-current]{{color:{BRASS};box-shadow:inset 0 -4px 0 -1px {INK},inset 0 -5px 0 0 {BRASS}}}
::placeholder{{color:#8F887A}}
.sr{{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}}
</style>'''

SUN = f'''<svg aria-hidden="true" width="34" height="22" viewBox="0 0 34 22" fill="none" stroke="{BRASS}" stroke-width="1.2"><path d="M2 21h30"/><path d="M8 21a9 9 0 0 1 18 0"/><path d="M17 21V3M17 21 7 7M17 21l10-14M17 21 3 14M17 21l14-7"/></svg>'''


def nav(cur, search=True):
    links = ''.join(f'<a class="nl" href="{h}"{" aria-current=&quot;page&quot;" if n == cur else ""}>{n}</a>' for n, h in NAV)
    links = links.replace('&quot;page&quot;', '"page"')
    s = ''
    if search:
        s = f'''<form role="search" style="display: flex; align-items: center; border: 1px solid {DIM}; min-height: 44px; margin-left: auto">
<label for="q-{cur}" class="sr">Search players</label>
<input id="q-{cur}" type="search" placeholder="Player name or ID" style="width: 180px; height: 42px; border: none; padding: 0 12px; background: transparent; color: {TXT}; font: 15px Jost, sans-serif">
<button type="submit" style="height: 42px; padding: 0 14px; border: none; border-left: 1px solid {DIM}; background: transparent; color: {BRASS}; font: 500 14px Jost, sans-serif; letter-spacing: .06em">Search</button>
</form>'''
    return f'''<header style="border-bottom: 1px solid {DIM}; box-shadow: 0 3px 0 -2px {DIM}">
<div style="max-width: 1360px; margin: 0 auto; padding: 0 40px; min-height: 76px; display: flex; flex-wrap: wrap; align-items: center; gap: 12px 28px">
<a href="Main.dc.html" style="display: flex; align-items: center; gap: 12px; min-height: 44px; text-decoration: none; color: {BRASS}">{SUN}<span class="d" style="font-size: 23px">Deadlock Stats</span></a>
<nav aria-label="Primary" style="display: flex; flex-wrap: wrap">{links}</nav>
{s}
</div>
</header>'''


FOOT = f'''<footer style="border-top: 3px double {DIM}; margin-top: 72px">
<div style="max-width: 1360px; margin: 0 auto; padding: 28px 40px 40px; display: flex; flex-wrap: wrap; justify-content: space-between; gap: 12px; color: {MUT}; font-size: 14px">
<p style="margin: 0">Not affiliated with Valve. Data: <a href="https://deadlock-api.com">deadlock-api.com</a></p>
<p style="margin: 0">Unofficial fan project. Figures as fetched Dec 12, 2026.</p>
</div>
</footer>'''


def root(inner, h, cur, search=True):
    return f'''<div style="min-height: {h}px; background: {INK}; color: {TXT}; font-family: Jost, 'Futura', sans-serif; font-size: 16px; line-height: 1.45; font-variant-numeric: tabular-nums">
{nav(cur, search)}
<main style="max-width: 1360px; margin: 0 auto; padding: 48px 40px 0; display: flex; flex-direction: column; gap: 64px">
{inner}
</main>
{FOOT}
</div>'''


def hicon(name, size=30):
    k = 'h_' + slug(name)
    if k in U:
        return f'<img src="{U[k]}" alt="" width="{size}" height="{size}" style="width: {size}px; height: {size}px; flex: none; object-fit: contain">'
    return f'<span aria-hidden="true" class="mono" style="width: {size}px; height: {size}px">{initials(name)}</span>'


def iicon(it, size=32):
    k = 'i_' + slug(it['name'])
    if k in U:
        return f'<img src="{U[k]}" alt="" width="{size}" height="{size}" style="width: {size}px; height: {size}px; flex: none; border: 1px solid {DIM}">'
    return f'<span aria-hidden="true" class="mono" style="width: {size}px; height: {size}px">{initials(it["name"])}</span>'


# ---------------------------------------------------------------- HOME
def home():
    H = 2420
    def card(h):
        return f'''<div style="display: flex; flex-direction: column; gap: 10px; padding: 16px; background: {PANEL2}; border: 1px solid {RULE}; min-width: 0">
<div style="display: flex; align-items: center; gap: 12px">{hicon(h['name'], 52)}<span style="display: flex; flex-direction: column; min-width: 0"><b style="font-weight: 600; font-size: 16px; line-height: 1.2">{esc(h['name'])}</b><span style="color: {MUT}; font-size: 13px">No. {h['rank']} of 44</span></span></div>
<div style="display: flex; align-items: baseline; justify-content: space-between; gap: 8px"><span class="d" style="font-size: 30px; color: {BRASS}; line-height: 1">{pct(h['win_rate'])}</span><span style="color: {MUT}; font-size: 13px">win rate</span></div>
<div style="display: flex; justify-content: space-between; gap: 8px; font-size: 13px; color: {MUT}; border-top: 1px solid {RULE}; padding-top: 8px"><span>Pick <b style="color: {TXT}; font-weight: 500">{pct(h['pick_rate'])}</b></span><span>{short(h['matches'])} matches</span></div>
</div>'''
    s_html = ''.join(card(h) for h in TIERS['S'])
    a_html = ''.join(card(h) for h in TIERS['A'])

    def medal(t, sub):
        return f'''<div style="display: flex; align-items: center; gap: 16px"><span class="d" aria-hidden="true" style="width: 46px; height: 46px; display: grid; place-items: center; border: 1px solid {BRASS}; outline: 1px solid {DIM}; outline-offset: 3px; font-size: 26px; color: {BRASS}">{t}</span><h3 style="margin: 0; font-weight: 500; font-size: 18px">{t} tier <span style="color: {MUT}; font-weight: 400; font-size: 15px">{sub}</span></h3></div>'''

    def tier_table(t, label):
        rows = ''
        for h in TIERS[t]:
            name = esc(h['name'])
            cell = f'<a href="Hero.dc.html" style="color: {BRASS}; font-weight: 600">{name}</a>' if h['name'] == 'Mo & Krill' else name
            hl = f' style="background: {PANEL2}"' if h['name'] == 'Mo & Krill' else ''
            rows += f'<tr{hl}><th scope="row" class="rh">{cell}</th><td class="n">{pct(h["win_rate"])}</td><td class="n">{pct(h["pick_rate"])}</td><td class="n" style="color: {MUT}">{short(h["matches"])}</td></tr>'
        return f'''<div class="fr" style="padding: 22px 18px 10px; display: flex; flex-direction: column; gap: 12px; min-width: 0">
{medal(t, label)}
<table class="t tc"><thead><tr><th scope="col" style="width: 40%">Hero</th><th scope="col" class="n" style="width: 20%">Win</th><th scope="col" class="n" style="width: 20%">Pick</th><th scope="col" class="n" style="width: 20%">Matches</th></tr></thead><tbody>{rows}</tbody></table>
</div>'''

    lead = ''
    for l in LEAD:
        heroes = ', '.join(l['top_heroes']) or 'No hero data'
        lead += f'''<li style="display: grid; grid-template-columns: 40px minmax(0, 1fr); gap: 4px 12px; align-items: baseline; padding: 10px 0; border-bottom: 1px solid {RULE}"><span class="d" style="color: {BRASS}; font-size: 20px">{ROMAN[l['rank']]}</span><span style="display: flex; flex-direction: column"><b style="font-weight: 500">{esc(l['name'])}</b><span style="color: {MUT}; font-size: 13px">{esc(heroes)}</span></span></li>'''

    patches = ''.join(f'<li style="display: flex; justify-content: space-between; gap: 12px; padding: 8px 0; border-top: 1px solid {RULE}"><a href="{p["link"]}" style="color: {TXT}">{esc(p["title"])}</a><span style="color: {MUT}">{p["posted"]}</span></li>' for p in PATCHES[1:])
    p0 = PATCHES[0]
    inner = f'''<section aria-labelledby="h1" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(460px, 100%), 1fr)); gap: 40px; align-items: stretch">
<div style="display: flex; flex-direction: column; gap: 24px; justify-content: center">
<h1 id="h1" class="d" style="margin: 0; font-size: 48px; line-height: 1.1; color: {TXT}">Every hero, weighed across <span style="color: {BRASS}">85 million</span> matches.</h1>
<p style="margin: 0; font-size: 19px; color: {MUT}; max-width: 52ch">Win rate, pick rate and builds for all 44 heroes, read from public deadlock-api.com match data.</p>
<form role="search" style="display: flex; flex-direction: column; gap: 8px; max-width: 600px">
<label for="home-q" style="font-weight: 500; color: {BRASS}; letter-spacing: .06em">Find a player</label>
<div style="display: flex; border: 1px solid {BRASS}; outline: 1px solid {DIM}; outline-offset: 3px">
<input id="home-q" type="search" placeholder="Steam name or account ID" style="flex: 1; min-width: 0; height: 54px; padding: 0 16px; border: none; background: {PANEL}; color: {TXT}; font: 17px Jost, sans-serif">
<button type="submit" style="height: 54px; padding: 0 28px; border: none; background: {BRASS}; color: {INK}; font: 600 16px Jost, sans-serif; letter-spacing: .08em">Search</button>
</div>
</form>
<dl style="margin: 8px 0 0; display: flex; flex-wrap: wrap; gap: 32px">
<div><dt style="color: {MUT}; font-size: 13px; letter-spacing: .08em">Hero matches analysed</dt><dd class="d" style="margin: 0; font-size: 28px; color: {TXT}">{num(GLOBAL['total_hero_matches'])}</dd></div>
<div><dt style="color: {MUT}; font-size: 13px; letter-spacing: .08em">Heroes tracked</dt><dd class="d" style="margin: 0; font-size: 28px; color: {TXT}">{GLOBAL['heroes_count']}</dd></div>
</dl>
</div>
<aside class="fr" aria-labelledby="patch-h" style="padding: 36px 36px 28px; display: flex; flex-direction: column; gap: 14px; background-image: repeating-conic-gradient(from -90deg at 50% 100%, rgba(205,170,98,.10) 0deg 2deg, transparent 2deg 9deg); background-size: 100% 62%; background-repeat: no-repeat">
<span style="color: {BRASS}; letter-spacing: .14em; font-size: 13px; font-weight: 500">CURRENT PATCH</span>
<h2 id="patch-h" class="d" style="margin: 0; font-size: 52px; line-height: 1; color: {TXT}">{p0['title']}</h2>
<p style="margin: 0; color: {MUT}">Posted to the Deadlock forums {p0['posted']}.</p>
<a href="{p0['link']}" style="display: inline-flex; align-items: center; min-height: 44px; align-self: flex-start; font-weight: 500">Read the patch notes</a>
<h3 style="margin: 12px 0 0; font-size: 13px; font-weight: 500; letter-spacing: .14em; color: {MUT}">EARLIER</h3>
<ul style="list-style: none; margin: 0; padding: 0; font-size: 15px">{patches}</ul>
</aside>
</section>

<section aria-labelledby="tiers-h" style="display: flex; flex-direction: column; gap: 28px">
<h2 id="tiers-h" class="sh d">The Tier Ledger</h2>
<p style="margin: -12px 0 0; color: {MUT}">Tiers are set by win rate: S at 54% or more, A from 52%, B from 50%, C from 48%, D below. All ranks, all regions.</p>
<div style="display: flex; flex-wrap: wrap; gap: 32px; align-items: flex-start">
<div style="flex: 999 1 760px; display: flex; flex-direction: column; gap: 20px; min-width: 0">
{medal('S', '54% and up')}
<div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(min(200px, 100%), 1fr)); gap: 12px">{s_html}</div>
{medal('A', '52 to 54%')}
<div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(min(200px, 100%), 1fr)); gap: 12px">{a_html}</div>
</div>
<aside id="leaderboard" class="fr" aria-labelledby="lb-h" style="flex: 1 1 340px; padding: 28px 24px 16px; display: flex; flex-direction: column; gap: 6px">
<h2 id="lb-h" class="d" style="margin: 0 0 6px; font-size: 24px; color: {BRASS}">EU Leaderboard</h2>
<ol style="list-style: none; margin: 0; padding: 0">{lead}</ol>
<a href="Main.dc.html#leaderboard" style="display: inline-flex; align-items: center; min-height: 44px; font-weight: 500">Full leaderboard</a>
</aside>
</div>
<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(380px, 100%), 1fr)); gap: 24px; align-items: start">
{tier_table('B', '50 to 52%')}
{tier_table('C', '48 to 50%')}
{tier_table('D', 'below 48%')}
</div>
</section>'''
    return page('Deadlock Stats: Home', HELMET, root(inner, H, 'Home', search=False), 1440, H), H


# ---------------------------------------------------------------- HERO
def hero_header(cur_tab):
    tabs = [('Overview', 'Hero.dc.html'), ('Items &amp; builds', 'Items.dc.html')]
    t = ''.join(f'<a class="nl" href="{h}" style="padding: 0 18px"{" aria-current=" + chr(34) + "page" + chr(34) if n == cur_tab else ""}>{n}</a>' for n, h in tabs)
    return t


def hero():
    H = 2600
    s = MKS
    stats = [('Win rate', pct(s['win_rate'], 2), f'No. {MK_RANK} of 44'), ('Pick rate', pct(s['pick_rate'], 2), 'of all matches'),
             ('Matches', num(s['matches']), 'all ranks'), ('KDA', f"{s['kda']:.2f}", 'kills + assists per death'), ('Avg net worth', num(s['avg_net_worth']), 'souls at match end')]
    st = ''.join(f'<div style="display: flex; flex-direction: column; gap: 4px; padding: 0 24px; border-left: 1px solid {DIM}"><dt style="order: 1; font-size: 13px; letter-spacing: .1em; color: {MUT}">{a.upper()}</dt><dd class="d" style="order: 2; margin: 0; font-size: 34px; line-height: 1.1; color: {BRASS if i == 0 else TXT}">{b}</dd><dd style="order: 3; margin: 0; font-size: 13px; color: {MUT}">{c}</dd></div>' for i, (a, b, c) in enumerate(stats))

    core = ''
    for i in CORE:
        core += f'''<li style="display: flex; flex-direction: column; gap: 10px; padding: 16px; background: {PANEL2}; border: 1px solid {RULE}; min-width: 0">
<div style="display: flex; gap: 12px; align-items: center">{iicon(i, 48)}<span style="display: flex; flex-direction: column; min-width: 0"><b style="font-weight: 600; line-height: 1.2">{esc(i['name'])}</b><span style="color: {MUT}; font-size: 13px">{i['slot'].title()}, {num(i['cost'])} souls</span></span></div>
<div style="display: flex; justify-content: space-between; font-size: 14px; border-top: 1px solid {RULE}; padding-top: 8px"><span>Bought <b style="color: {BRASS}; font-weight: 600">{pct(i['pick_rate'], 0)}</b></span><span>Win {pct(i['win_rate'])}</span><span style="color: {MUT}">{i['avg_buy_min']} min</span></div>
</li>'''

    # ability grid, best order
    o = BEST_ORDER['order']
    n = len(o)
    head = ''.join(f'<th scope="col" class="n" style="width: {round(70/n,2)}%; text-align: center !important; padding: 8px 0">{k+1}</th>' for k in range(n))
    arows = ''
    for ab in ABIL:
        cells = ''
        for a in o:
            on = a['name'] == ab
            cells += (f'<td style="text-align: center; padding: 6px 0"><span role="img" aria-label="point" style="display: inline-block; width: 16px; height: 16px; background: {BRASS}; transform: rotate(45deg)"></span></td>' if on else f'<td style="text-align: center; padding: 6px 0"><span aria-hidden="true" style="color: #4A4436">·</span></td>')
        arows += f'<tr><th scope="row" class="rh"><span style="display: flex; align-items: center; gap: 10px"><img src="{U["ab_" + slug(ab)]}" alt="" width="30" height="30" style="width: 30px; height: 30px; background: {INK}; border: 1px solid {DIM}; padding: 3px; box-sizing: border-box">{ab}</span></th>{cells}</tr>'
    # number cells: mark with level number instead of empty diamond text
    alt = ''
    for idx, od in enumerate(sorted(ORDERS, key=lambda x: -x['win_rate'])):
        seq = ' / '.join(a['name'] for a in od['order'][:8])
        alt += f'<li style="display: grid; grid-template-columns: 90px 110px minmax(0, 1fr); gap: 16px; padding: 10px 0; border-top: 1px solid {RULE}; align-items: baseline"><b class="d" style="font-size: 22px; color: {BRASS if idx == 0 else TXT}">{pct(od["win_rate"])}</b><span style="color: {MUT}">{num(od["matches"])} matches</span><span style="font-size: 14px">{seq} ...</span></li>'

    def mu(lst, key, good):
        r = ''
        for h in lst:
            v = h[key]
            delta = (v - .5) * 100
            w = min(abs(delta) / 10 * 100, 100)
            bar = (f'<span aria-hidden="true" style="display: block; width: {w:.0f}%; height: 8px; background: {VER}"></span>' if good else
                   f'<span aria-hidden="true" style="display: block; width: {w:.0f}%; height: 8px; box-sizing: border-box; border: 1px solid {BRASS}; margin-left: auto"></span>')
            r += f'''<li style="display: grid; grid-template-columns: 40px minmax(0, 1fr) 96px; gap: 14px; align-items: center; padding: 10px 0; border-bottom: 1px solid {RULE}">{hicon(h['name'], 40)}<span style="display: flex; flex-direction: column; gap: 5px; min-width: 0"><span style="display: flex; justify-content: space-between; gap: 8px"><b style="font-weight: 500">{esc(h['name'])}</b><span style="color: {MUT}; font-size: 13px">{num(h['matches'])} matches</span></span>{bar}</span><span style="text-align: right"><b style="font-weight: 600; color: {VER if good else TXT}">{pct(v)}</b><br><span style="font-size: 13px; color: {MUT}">{"+" if delta > 0 else "−"}{abs(delta):.1f} pts</span></span></li>'''
        return r

    syn = ''.join(f'''<li style="display: flex; flex-direction: column; align-items: center; gap: 8px; padding: 18px 10px; background: {PANEL2}; border: 1px solid {RULE}; text-align: center">{hicon(h['name'], 56)}<b style="font-weight: 500">{esc(h['name'])}</b><span class="d" style="font-size: 24px; color: {BRASS}">{pct(h['win_rate'])}</span><span style="font-size: 13px; color: {MUT}">{num(h['matches'])} games together</span></li>''' for h in MK['best_synergies'])

    inner = f'''<nav aria-label="Breadcrumb" style="margin-bottom: -40px; font-size: 14px; color: {MUT}"><ol style="list-style: none; margin: 0; padding: 0; display: flex; gap: 10px"><li><a href="Main.dc.html">Heroes</a></li><li aria-hidden="true">/</li><li aria-current="page">Mo &amp; Krill</li></ol></nav>
<section aria-labelledby="h1" style="display: flex; flex-wrap: wrap; gap: 48px; align-items: center">
<div class="fr" style="padding: 24px; display: grid; place-items: center; background-image: repeating-conic-gradient(from -90deg at 50% 100%, rgba(205,170,98,.13) 0deg 2deg, transparent 2deg 9deg)">
<img src="{U['card_mo_krill']}" alt="Mo &amp; Krill hero portrait" width="250" height="339" style="width: 250px; height: 339px; object-fit: cover; display: block">
</div>
<div style="flex: 1 1 600px; display: flex; flex-direction: column; gap: 22px; min-width: 0">
<span style="color: {BRASS}; letter-spacing: .14em; font-size: 13px; font-weight: 500">C TIER, PATCH {PATCHES[0]['title']}</span>
<h1 id="h1" class="d" style="margin: 0; font-size: 76px; line-height: 1; color: {TXT}">Mo &amp; Krill</h1>
<dl style="margin: 0; display: flex; flex-wrap: wrap; gap: 18px 0; margin-left: -24px">{st}</dl>
<nav aria-label="Hero sections" style="display: flex; border-top: 1px solid {DIM}; border-bottom: 1px solid {DIM}">{hero_header('Overview')}</nav>
</div>
</section>

<section aria-labelledby="core-h" style="display: flex; flex-direction: column; gap: 24px">
<h2 id="core-h" class="sh d">Core items</h2>
<p style="margin: -10px 0 0; color: {MUT}">The six items most Mo &amp; Krill players buy, with average purchase minute.</p>
<ul style="list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(min(380px, 100%), 1fr)); gap: 12px">{core}</ul>
</section>

<section aria-labelledby="ab-h" style="display: flex; flex-direction: column; gap: 24px">
<h2 id="ab-h" class="sh d">Ability order</h2>
<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(520px, 100%), 1fr)); gap: 32px; align-items: start">
<div class="fr" style="padding: 26px 20px 14px; min-width: 0; overflow-x: auto">
<p style="margin: 0 0 12px; color: {MUT}; font-size: 14px">Highest win rate route: <b style="color: {BRASS}">{pct(BEST_ORDER['win_rate'], 2)}</b> over {num(BEST_ORDER['matches'])} matches. Diamonds mark each ability point, in order.</p>
<table class="t" style="min-width: 560px"><thead><tr><th scope="col" style="width: 30%">Ability</th>{head}</tr></thead><tbody>{arows}</tbody></table>
</div>
<div style="display: flex; flex-direction: column; gap: 8px; min-width: 0">
<h3 style="margin: 0 0 6px; font-weight: 500; font-size: 18px">Three most played routes</h3>
<ol style="list-style: none; margin: 0; padding: 0">{alt}</ol>
</div>
</div>
</section>

<section aria-labelledby="mu-h" style="display: flex; flex-direction: column; gap: 24px">
<h2 id="mu-h" class="sh d">Matchups</h2>
<p style="margin: -10px 0 0; color: {MUT}">Mo &amp; Krill's win rate against each enemy hero, and the gap from an even 50%.</p>
<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(480px, 100%), 1fr)); gap: 32px">
<div class="fr" style="padding: 26px 24px 12px"><h3 style="margin: 0 0 4px; font-weight: 500; font-size: 18px">Hard counters <span style="color: {MUT}; font-size: 14px; font-weight: 400">Mo &amp; Krill wins least</span></h3><ul style="list-style: none; margin: 0; padding: 0">{mu(MK['counters_hard'], 'mk_win_rate', False)}</ul></div>
<div class="fr" style="padding: 26px 24px 12px"><h3 style="margin: 0 0 4px; font-weight: 500; font-size: 18px">Favorable matchups <span style="color: {MUT}; font-size: 14px; font-weight: 400">Mo &amp; Krill wins most</span></h3><ul style="list-style: none; margin: 0; padding: 0">{mu(MK['favorable_matchups'], 'mk_win_rate', True)}</ul></div>
</div>
</section>

<section aria-labelledby="syn-h" style="display: flex; flex-direction: column; gap: 24px">
<h2 id="syn-h" class="sh d">Best synergies</h2>
<p style="margin: -10px 0 0; color: {MUT}">Team win rate when Mo &amp; Krill and this hero play on the same side.</p>
<ul style="list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(min(190px, 100%), 1fr)); gap: 12px">{syn}</ul>
</section>'''
    return page('Deadlock Stats: Mo & Krill', HELMET, root(inner, H, 'Heroes'), 1440, H), H


# ---------------------------------------------------------------- ITEMS
def items():
    H = 2860

    def best_tile(i):
        return f'''<li style="display: grid; grid-template-columns: 56px minmax(0, 1fr); gap: 6px 14px; padding: 16px; background: {PANEL2}; border: 1px solid {RULE}; align-items: center">{iicon(i, 56)}<span style="display: flex; flex-direction: column; min-width: 0"><b style="font-weight: 600; line-height: 1.2">{esc(i['name'])}</b><span style="font-size: 13px; color: {MUT}">{i['slot'].title()}, tier {i['tier']}, {num(i['cost'])}</span></span><span style="grid-column: 1 / -1; display: flex; justify-content: space-between; align-items: baseline; border-top: 1px solid {RULE}; padding-top: 8px; font-size: 14px"><b class="d" style="font-size: 26px; color: {BRASS}">{pct(i['win_rate'])}</b><span>picked {pct(i['pick_rate'])}</span><span style="color: {MUT}">{i['avg_buy_min']} min</span></span></li>'''

    def table(rows, cap):
        r = ''
        for i in rows:
            r += f'<tr><th scope="row" class="rh"><span style="display: flex; align-items: center; gap: 10px">{iicon(i, 30)}{esc(i["name"])}</span></th><td class="n">{i["tier"]}</td><td class="n">{num(i["cost"])}</td><td class="n">{pct(i["pick_rate"])}</td><td class="n" style="color: {VER if i["win_rate"] >= .5 else TXT}; font-weight: {600 if i["win_rate"] >= .5 else 400}">{pct(i["win_rate"])}</td><td class="n" style="color: {MUT}">{i["avg_buy_min"]}</td></tr>'
        return f'''<table class="t tc"><caption class="sr">{cap}</caption><thead><tr><th scope="col" style="width: 40%">Item</th><th scope="col" class="n" style="width: 9%">Tier</th><th scope="col" class="n" style="width: 12%">Cost</th><th scope="col" class="n" style="width: 13%">Pick</th><th scope="col" class="n" style="width: 13%">Win</th><th scope="col" class="n" style="width: 13%">Buy min</th></tr></thead><tbody>{r}</tbody></table>'''

    builds = ''
    for b in BUILDS:
        lang = ' lang="ru"' if any('Ѐ' <= c <= 'ӿ' for c in b['name']) else ''
        chips = ''.join(f'<li{lang} style="padding: 4px 10px; border: 1px solid {DIM}; font-size: 13px; color: {TXT}">{esc(c)}</li>' for c in b['cats'])
        builds += f'''<li class="fr" style="padding: 24px 24px 20px; display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 12px 24px; align-items: start">
<div style="display: flex; flex-direction: column; gap: 10px; min-width: 0"><h3{lang} style="margin: 0; font-size: 19px; font-weight: 600">{esc(b['name'])}</h3><ul aria-label="Build sections" style="list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; gap: 8px">{chips}</ul><span style="font-size: 13px; color: {MUT}">{b['sections']} sections, {b['items']} items. Version {b['version']}, updated {b['updated']}.</span></div>
<div style="display: flex; flex-direction: column; align-items: flex-end; gap: 6px"><span class="d" style="font-size: 28px; color: {BRASS}; line-height: 1">{num(b['favorites'])}</span><span style="font-size: 13px; color: {MUT}">favorites</span><a href="Items.dc.html#builds" style="display: inline-flex; align-items: center; min-height: 44px; font-weight: 500">Open build</a></div>
</li>'''

    tabs = hero_header('Items &amp; builds')
    inner = f'''<section aria-labelledby="h1" style="display: flex; flex-wrap: wrap; align-items: center; gap: 20px 28px; border-bottom: 1px solid {DIM}; padding-bottom: 0">
<span style="display: grid; place-items: center; width: 72px; height: 72px; border: 1px solid {BRASS}; outline: 1px solid {DIM}; outline-offset: 3px; background: {PANEL}">{hicon('Mo & Krill', 60)}</span>
<div style="display: flex; flex-direction: column; gap: 2px"><h1 id="h1" class="d" style="margin: 0; font-size: 48px; line-height: 1.05">Mo &amp; Krill <span style="color: {BRASS}">Items &amp; builds</span></h1><span style="color: {MUT}">{num(MKS['matches'])} matches, patch {PATCHES[0]['title']}</span></div>
<nav aria-label="Hero sections" style="display: flex; margin-left: auto; align-self: flex-end">{tabs}</nav>
</section>

<section aria-labelledby="best-h" style="display: flex; flex-direction: column; gap: 24px">
<h2 id="best-h" class="sh d">Highest win rate items</h2>
<p style="margin: -10px 0 0; color: {MUT}">Ranked by win rate in matches where Mo &amp; Krill owned the item. All twelve are late, tier 4 buys at 6,400 souls.</p>
<ul style="list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(min(300px, 100%), 1fr)); gap: 12px">{''.join(best_tile(i) for i in BEST)}</ul>
</section>

<section aria-labelledby="slot-h" style="display: flex; flex-direction: column; gap: 24px">
<h2 id="slot-h" class="sh d">Popular items by slot</h2>
<p style="margin: -10px 0 0; color: {MUT}">The 24 most bought items, plus the four most bought weapon items. Win rates of 50% or more are marked in green and bold.</p>
<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(560px, 100%), 1fr)); gap: 32px; align-items: start">
<div class="fr" style="padding: 26px 20px 10px; min-width: 0"><h3 style="margin: 0 0 8px; font-weight: 500; font-size: 20px; display: flex; justify-content: space-between">Spirit <span style="color: {MUT}; font-size: 14px; font-weight: 400">{len(SPIRIT)} items</span></h3>{table(SPIRIT, 'Spirit items')}</div>
<div style="display: flex; flex-direction: column; gap: 32px; min-width: 0">
<div class="fr" style="padding: 26px 20px 10px"><h3 style="margin: 0 0 8px; font-weight: 500; font-size: 20px; display: flex; justify-content: space-between">Vitality <span style="color: {MUT}; font-size: 14px; font-weight: 400">{len(VITAL)} items</span></h3>{table(VITAL, 'Vitality items')}</div>
<div class="fr" style="padding: 26px 20px 10px"><h3 style="margin: 0 0 8px; font-weight: 500; font-size: 20px; display: flex; justify-content: space-between">Weapon <span style="color: {MUT}; font-size: 14px; font-weight: 400">rarely bought on this hero</span></h3>{table(WEAPON, 'Weapon items')}</div>
</div>
</div>
</section>

<section id="builds" aria-labelledby="b-h" style="display: flex; flex-direction: column; gap: 24px">
<h2 id="b-h" class="sh d">Community builds</h2>
<p style="margin: -10px 0 0; color: {MUT}">Most favorited published builds for Mo &amp; Krill. Chips show each build's own section names.</p>
<ul style="list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(min(560px, 100%), 1fr)); gap: 24px">{builds}</ul>
</section>'''
    return page('Deadlock Stats: Mo & Krill items and builds', HELMET, root(inner, H, 'Items'), 1440, H), H


# ---------------------------------------------------------------- PLAYER
def player():
    H = 1900
    rows = ''
    for m in MATCHES:
        res = (f'<span style="display: inline-flex; align-items: center; gap: 6px; color: {VER}; font-weight: 600"><span aria-hidden="true">◆</span>Win</span>' if m['won'] else
               f'<span style="display: inline-flex; align-items: center; gap: 6px; color: {MUT}"><span aria-hidden="true">◇</span>Loss</span>')
        rows += f'<tr><td>{res}</td><th scope="row" class="rh"><span style="display: flex; align-items: center; gap: 10px">{hicon(m["hero"]["name"], 30)}{esc(m["hero"]["name"])}</span></th><td class="n">{m["player_kills"]} / {m["player_deaths"]} / {m["player_assists"]}</td><td class="n">{m["kda"]:.1f}</td><td class="n">{num(m["net_worth"])}</td><td class="n">{m["dur"]}</td><td class="n" style="color: {MUT}">{m["date"]}, {m["time"]}</td></tr>'

    hs = ''
    for h in HSTATS:
        hs += f'<tr><th scope="row" class="rh"><span style="display: flex; align-items: center; gap: 10px">{hicon(h["name"], 30)}{esc(h["name"])}</span></th><td class="n">{num(h["matches_played"])}</td><td class="n" style="color: {VER if h["wr"] >= .5 else TXT}; font-weight: {600 if h["wr"] >= .5 else 400}">{pct(h["wr"])}</td><td class="n">{h["kda"]:.2f}</td><td class="n" style="color: {MUT}">{round(h["networth_per_min"]):,}</td></tr>'

    mates = ''
    for t in MATES:
        mates += f'<tr><th scope="row" class="rh">{esc(t["name"])}</th><td class="n">{t["matches"]}</td><td class="n">{t["wins"]}</td><td class="n" style="color: {VER if t["wr"] >= .5 else TXT}; font-weight: {600 if t["wr"] >= .5 else 400}">{pct(t["wr"])}</td></tr>'

    form = ''.join(f'<span title="{"Win" if m["won"] else "Loss"}" style="width: 14px; height: 14px; box-sizing: border-box; transform: rotate(45deg); {"background: " + VER if m["won"] else "border: 1px solid " + MUT}"></span>' for m in reversed(MATCHES))
    inner = f'''<section aria-labelledby="h1" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(420px, 100%), 1fr)); gap: 40px; align-items: center">
<div style="display: flex; align-items: center; gap: 32px">
<div class="fr" style="width: 168px; height: 168px; flex: none; display: grid; place-items: center; background-image: repeating-conic-gradient(from 0deg at 50% 50%, rgba(205,170,98,.12) 0deg 3deg, transparent 3deg 12deg)"><img src="{U['rank_10_5']}" alt="Rank badge: {P_RANK_NAME}" width="140" height="110" style="width: 140px; height: 110px; object-fit: contain"></div>
<div style="display: flex; flex-direction: column; gap: 10px; min-width: 0">
<h1 id="h1" class="d" style="margin: 0; font-size: 54px; line-height: 1.05">{esc(P['name'])}</h1>
<span style="font-size: 20px; color: {BRASS}; font-weight: 500">{P_RANK_NAME}</span>
<span style="color: {MUT}">Rose from {RANK_FROM} over the last 20 matches. Entered the latest one on a {STREAK} win streak.</span>
</div>
</div>
<dl style="margin: 0; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 0">
<div style="padding: 0 16px; border-left: 1px solid {DIM}"><dt style="font-size: 13px; letter-spacing: .1em; color: {MUT}">LAST 20</dt><dd class="d" style="margin: 0; font-size: 30px">{WINS}<span style="color: {VER}; font-size: 20px">W</span> {LOSSES}<span style="color: {MUT}; font-size: 20px">L</span></dd><dd style="margin: 0; font-size: 13px; color: {MUT}">{pct(WINS/20, 0)} wins</dd></div>
<div style="padding: 0 16px; border-left: 1px solid {DIM}"><dt style="font-size: 13px; letter-spacing: .1em; color: {MUT}">KDA</dt><dd class="d" style="margin: 0; font-size: 30px">{AVG_KDA:.2f}</dd><dd style="margin: 0; font-size: 13px; color: {MUT}">{AVG_K:.1f} / {AVG_D:.1f} / {AVG_A:.1f}</dd></div>
<div style="padding: 0 16px; border-left: 1px solid {DIM}"><dt style="font-size: 13px; letter-spacing: .1em; color: {MUT}">NET WORTH</dt><dd class="d" style="margin: 0; font-size: 30px">{short(round(AVG_NW))}</dd><dd style="margin: 0; font-size: 13px; color: {MUT}">average souls</dd></div>
<div style="padding: 0 16px; border-left: 1px solid {DIM}"><dt style="font-size: 13px; letter-spacing: .1em; color: {MUT}">MAIN</dt><dd class="d" style="margin: 0; font-size: 30px">Yamato</dd><dd style="margin: 0; font-size: 13px; color: {MUT}">{sum(1 for m in MATCHES if m['hero']['name'] == 'Yamato')} of 20 matches</dd></div>
</dl>
</section>

<aside aria-label="Data coverage" class="fr" style="padding: 20px 26px; display: flex; gap: 16px; align-items: baseline; flex-wrap: wrap">
<b style="color: {BRASS}; font-weight: 600; letter-spacing: .08em">NOTE</b>
<p style="margin: 0; flex: 1 1 600px">Match history may be incomplete. deadlock-api.com only records every match for accounts it tracks; untracked players show the matches it happened to collect.</p>
</aside>

<div style="display: flex; flex-wrap: wrap; gap: 40px; align-items: flex-start">
<section aria-labelledby="m-h" style="flex: 999 1 760px; display: flex; flex-direction: column; gap: 20px; min-width: 0">
<h2 id="m-h" class="sh d">Recent matches</h2>
<div style="display: flex; align-items: center; gap: 14px; flex-wrap: wrap"><span style="font-size: 14px; color: {MUT}">Oldest to newest</span><div aria-hidden="true" style="display: flex; gap: 8px; padding: 4px">{form}</div><span style="font-size: 14px; color: {MUT}">filled diamond = win, outline = loss</span></div>
<div class="fr" style="padding: 18px 16px 8px; overflow-x: auto">
<table class="t" style="min-width: 760px"><thead><tr><th scope="col" style="width: 11%">Result</th><th scope="col" style="width: 19%">Hero</th><th scope="col" class="n" style="width: 17%">K / D / A</th><th scope="col" class="n" style="width: 8%">KDA</th><th scope="col" class="n" style="width: 13%">Net worth</th><th scope="col" class="n" style="width: 11%">Length</th><th scope="col" class="n" style="width: 21%">Date (UTC)</th></tr></thead><tbody>{rows}</tbody></table>
</div>
</section>
<div style="flex: 1 1 440px; display: flex; flex-direction: column; gap: 40px; min-width: 0">
<section aria-labelledby="hs-h" style="display: flex; flex-direction: column; gap: 20px">
<h2 id="hs-h" class="sh d" style="font-size: 26px">Heroes</h2>
<div class="fr" style="padding: 18px 12px 8px"><table class="t tc"><thead><tr><th scope="col" style="width: 36%">Hero</th><th scope="col" class="n" style="width: 16%">Games</th><th scope="col" class="n" style="width: 16%">Win</th><th scope="col" class="n" style="width: 14%">KDA</th><th scope="col" class="n" style="width: 18%">NW/min</th></tr></thead><tbody>{hs}</tbody></table></div>
</section>
<section aria-labelledby="tm-h" style="display: flex; flex-direction: column; gap: 20px">
<h2 id="tm-h" class="sh d" style="font-size: 26px">Frequent teammates</h2>
<div class="fr" style="padding: 18px 12px 8px"><table class="t tc"><thead><tr><th scope="col" style="width: 46%">Player</th><th scope="col" class="n" style="width: 18%">Games</th><th scope="col" class="n" style="width: 18%">Wins</th><th scope="col" class="n" style="width: 18%">Win</th></tr></thead><tbody>{mates}</tbody></table></div>
</section>
</div>
</div>'''
    return page('Deadlock Stats: Player profile', HELMET, root(inner, H, 'Players'), 1440, H), H


FILES = {'Main.dc.html': home, 'Hero.dc.html': hero, 'Items.dc.html': items, 'Player.dc.html': player}
TITLES = {'Main.dc.html': 'Home', 'Hero.dc.html': 'Hero: Mo & Krill', 'Items.dc.html': 'Hero items & builds: Mo & Krill', 'Player.dc.html': 'Player profile'}

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    which = sys.argv[1]
    if which == 'index':
        hs = {k: f()[1] for k, f in FILES.items()}
        boards, x = {}, 0
        for k in FILES:
            boards[k] = {'x': x, 'y': 0, 'w': 1440, 'h': hs[k], 'title': TITLES[k], 'expand': 'fill', 'is_interactive': True}
            x += 1440 + 80
        idx = {'v': 3, 'createdOnFiles': {'v': 1, 'at': '2026-12-12T19:30:00Z'}, 'title': 'Deadlock Stats — Occult Deco: Brass & Ink',
               'launch': {'view': 'canvas'}, 'pages': [], 'boards': boards, 'order': list(FILES),
               'notes': {'heading': {'x': 0, 'y': -320, 'text': 'Occult Deco: Brass & Ink', 'kind': 'title1', 'maxW': x - 80},
                         'palette': {'x': x, 'y': 0, 'w': 360, 'fill': 'gray', 'size': 's',
                                     'text': 'Palette: ink #0C0D10, panel #14151A, brass #CDAA62, rule #5E4E2E, text #EDE7D8, muted #A8A090, verdigris accent #5DB39B (wins, gains).\nType: Limelight for display and big figures, Jost (Futura lineage) with tabular numbers for data.\nMotifs: stepped brass corners, keystone diamonds, double rules, sunburst fans.'}},
               'designSystems': []}
        json.dump(idx, open(OUT + 'canvas.json', 'w'), ensure_ascii=False)
        print(hs)
    else:
        html_, h = FILES[which]()
        open(OUT + which, 'w').write(html_)
        print(which, h, len(html_))
