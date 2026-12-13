"""Canvas C: Data Terminal (dense dark analyst dashboard)."""
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from data import *

U = json.load(open(os.path.join(os.path.dirname(__file__), 'urls_C.json')))
OUT = '/tmp/claude-1000/s/404402901355/scratchpad/C/project/'

PG, PANEL, PANEL2, INK, MUT, BD, ACC, BAR = '#101315', '#161A1D', '#1C2125', '#EEF1F2', '#A9B3B8', '#2B3236', '#5EEAD4', '#6B7880'

HELMET = f'''<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&amp;family=Geist+Mono:wght@400;500;600&amp;display=swap">
<style>
body{{margin:0;background:{PG}}}
a{{color:{ACC}}}a:hover{{color:#A7F3E6}}
:focus-visible{{outline:2px solid {ACC};outline-offset:2px}}
.m{{font-family:'Geist Mono',ui-monospace,monospace;font-variant-numeric:tabular-nums}}
.p{{border:1px solid {BD};background:{PANEL};min-width:0;display:flex;flex-direction:column}}
.ph{{display:flex;align-items:center;justify-content:space-between;gap:8px;min-height:36px;padding:0 10px;border-bottom:1px solid {BD};font-size:12px;letter-spacing:.06em;color:{MUT};text-transform:uppercase}}
.ph h2,.ph h3{{margin:0;font-size:12px;font-weight:600;color:{INK}}}
.t{{width:100%;border-collapse:separate;border-spacing:0;overflow:clip;font-size:13px}}
.t th{{font-size:11px;font-weight:500;letter-spacing:.05em;text-transform:uppercase;color:{MUT};text-align:left;padding:6px 8px;border-bottom:1px solid {BD};white-space:nowrap}}
.t td,.t .rh{{padding:5px 8px;border-bottom:1px solid #22282C;white-space:nowrap}}
.t .rh{{text-align:left;font-size:13px;font-weight:500;color:{INK};text-transform:none;letter-spacing:0}}
.t tbody tr:last-child td,.t tbody tr:last-child th{{border-bottom:none}}
.n{{text-align:right !important;font-family:'Geist Mono',ui-monospace,monospace;font-variant-numeric:tabular-nums}}
.nl{{display:flex;align-items:center;min-height:44px;padding:0 10px;color:{INK};text-decoration:none;font-size:14px}}
.nl[aria-current]{{color:{ACC};box-shadow:inset 0 -2px 0 {ACC}}}
.ck{{min-height:44px;padding:0 12px;border:1px solid {BD};background:transparent;color:{INK};font:500 13px Geist,sans-serif}}
.ck[aria-pressed=true]{{background:{ACC};border-color:{ACC};color:{PG}}}
::placeholder{{color:#8A949A}}
.sr{{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}}
</style>'''


def nav(cur):
    links = ''.join(f'<a class="nl" href="{h}"' + (' aria-current="page"' if n == cur else '') + f'>{n}</a>' for n, h in NAV)
    return f'''<header style="border-bottom: 1px solid {BD}; background: {PANEL}">
<div style="max-width: 1400px; margin: 0 auto; padding: 0 20px; display: flex; flex-wrap: wrap; align-items: center; gap: 4px 20px">
<a href="Main.dc.html" class="m" style="display: flex; align-items: center; min-height: 44px; font-weight: 600; font-size: 15px; color: {INK}; text-decoration: none; letter-spacing: .04em">DEADLOCK<span style="color: {ACC}">/STATS</span></a>
<nav aria-label="Primary" style="display: flex; flex-wrap: wrap">{links}</nav>
<form role="search" style="display: flex; align-items: center; margin-left: auto; border: 1px solid {BD}; background: {PG}">
<label for="q-{cur}" class="sr">Search players</label>
<span aria-hidden="true" class="m" style="padding: 0 8px; color: {ACC}">&gt;</span>
<input id="q-{cur}" type="search" placeholder="player name or account id" style="width: 220px; height: 42px; border: none; background: transparent; color: {INK}; font: 13px 'Geist Mono', monospace">
<button type="submit" style="height: 42px; padding: 0 14px; border: none; border-left: 1px solid {BD}; background: transparent; color: {ACC}; font: 600 13px Geist, sans-serif">Search</button>
</form>
<span class="m" style="font-size: 12px; color: {MUT}">patch {PATCHES[0]['title']}</span>
</div>
</header>'''


FOOT = f'''<footer style="border-top: 1px solid {BD}; margin-top: 24px">
<div style="max-width: 1400px; margin: 0 auto; padding: 14px 20px 20px; display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px; font-size: 12px; color: {MUT}">
<p style="margin: 0">Not affiliated with Valve. Data: <a href="https://deadlock-api.com">deadlock-api.com</a></p>
<p class="m" style="margin: 0">snapshot 2026-12-12</p>
</div>
</footer>'''


def root(inner, h, cur):
    return f'''<div style="min-height: {h}px; background: {PG}; color: {INK}; font-family: Geist, 'Inter', system-ui, sans-serif; font-size: 14px; line-height: 1.4">
{nav(cur)}
<main style="max-width: 1400px; margin: 0 auto; padding: 16px 20px 0; display: flex; flex-direction: column; gap: 16px">
{inner}
</main>
{FOOT}
</div>'''


def hicon(name, size=20):
    k = 'h_' + slug(name)
    if k in U:
        return f'<img src="{U[k]}" alt="" width="{size}" height="{size}" style="width: {size}px; height: {size}px; flex: none; object-fit: contain">'
    return f'<span aria-hidden="true" class="m" style="width: {size}px; height: {size}px; flex: none; box-sizing: border-box; border: 1px solid {BD}; display: grid; place-items: center; font-size: 9px; color: {MUT}">{initials(name)}</span>'


def iicon(it, size=22):
    k = 'i_' + slug(it['name'])
    if k in U:
        return f'<img src="{U[k]}" alt="" width="{size}" height="{size}" style="width: {size}px; height: {size}px; flex: none">'
    return f'<span aria-hidden="true" class="m" style="width: {size}px; height: {size}px; flex: none; box-sizing: border-box; border: 1px solid {BD}; display: grid; place-items: center; font-size: 9px; color: {MUT}">{initials(it["name"])}</span>'


def dbar(delta, scale=10, w=44):
    """Diverging bar around 50%: solid accent right for gains, outlined grey left for losses."""
    half = w // 2
    L = min(abs(delta) / scale, 1) * half
    if delta >= 0:
        return f'<span aria-hidden="true" style="display: inline-flex; width: {w}px; height: 8px; vertical-align: middle"><span style="width: {half}px; border-right: 1px solid {MUT}"></span><span style="width: {L:.0f}px; background: {ACC}"></span></span>'
    return f'<span aria-hidden="true" style="display: inline-flex; width: {w}px; height: 8px; vertical-align: middle"><span style="width: {half}px; display: flex; justify-content: flex-end; border-right: 1px solid {MUT}"><span style="width: {L:.0f}px; box-sizing: border-box; border: 1px solid {MUT}"></span></span></span>'


def hbar(frac, w=44, color=BAR):
    return f'<span aria-hidden="true" style="display: inline-block; width: {max(1, frac * w):.0f}px; height: 8px; background: {color}; vertical-align: middle"></span>'


def kpi(label, value, sub=''):
    s = f'<span style="font-size: 12px; color: {MUT}">{sub}</span>' if sub else ''
    return f'<div style="display: flex; flex-direction: column; gap: 2px; padding: 10px 14px; border-left: 1px solid {BD}; min-width: 0"><span style="font-size: 11px; letter-spacing: .06em; text-transform: uppercase; color: {MUT}">{label}</span><span class="m" style="font-size: 20px; font-weight: 500; white-space: nowrap">{value}</span>{s}</div>'


def sgn(d, nd=2):
    return ('+' if d >= 0 else '−') + f'{abs(d):.{nd}f}'


# ------------------------------------------------------------------ HOME
def home():
    H = 1140
    g, haze, mir = BYNAME['Graves'], BYNAME['Haze'], BYNAME['Mirage']
    kp = ''.join([kpi('Hero matches', num(GLOBAL['total_hero_matches']), 'all ranks, all regions'), kpi('Heroes', GLOBAL['heroes_count'], '10 at 52% win or better'),
                  kpi('Patch', PATCHES[0]['title'], 'posted ' + PATCHES[0]['posted']), kpi('Top win rate', pct(g['win_rate'], 2), 'Graves'),
                  kpi('Top pick rate', pct(haze['pick_rate'], 2), 'Haze'), kpi('Lowest win rate', pct(mir['win_rate'], 2), 'Mirage')])
    maxp = max(h['pick_rate'] for h in TIER)

    def tl(rows, cap):
        r = ''
        for h in rows:
            nm = esc(h['name'])
            name = f'<a href="Hero.dc.html" style="color: {ACC}; font-weight: 600">{nm}</a>' if h['name'] == 'Mo & Krill' else nm
            d = (h['win_rate'] - .5) * 100
            r += f'<tr><td class="n" style="color: {MUT}">{h["rank"]}</td><th scope="row" class="rh"><span style="display: flex; align-items: center; gap: 8px">{hicon(h["name"])}{name}</span></th><td class="m" style="text-align: center; color: {ACC if h["tier"] in "SA" else INK}; font-weight: 600">{h["tier"]}</td><td class="n"><span style="display: inline-flex; align-items: center; gap: 6px">{pct(h["win_rate"], 2)}{dbar(d)}</span></td><td class="n"><span style="display: inline-flex; align-items: center; gap: 6px">{pct(h["pick_rate"], 1)}{hbar(h["pick_rate"] / maxp, 36)}</span></td><td class="n" style="color: {MUT}">{short(h["matches"])}</td><td class="n">{h["kda"]:.2f}</td></tr>'
        return f'<table class="t"><caption class="sr">{cap}</caption><thead><tr><th scope="col" class="n" style="width: 6%">#</th><th scope="col" style="width: 27%">Hero</th><th scope="col" style="width: 5%; text-align: center">T</th><th scope="col" class="n" style="width: 21%">Win</th><th scope="col" class="n" style="width: 17%">Pick</th><th scope="col" class="n" style="width: 12%">Matches</th><th scope="col" class="n" style="width: 12%">KDA</th></tr></thead><tbody>{r}</tbody></table>'

    lead = ''.join(f'<tr><td class="n" style="color: {ACC if l["rank"] <= 3 else MUT}">{l["rank"]}</td><th scope="row" class="rh">{esc(l["name"])}</th><td style="color: {MUT}; white-space: normal">{esc(", ".join(l["top_heroes"]) or "none listed")}</td></tr>' for l in LEAD)
    pt = ''.join(f'<tr><th scope="row" class="rh"><a href="{p["link"]}">{esc(p["title"])}</a></th><td class="n" style="color: {MUT}">{p["posted"]}</td></tr>' for p in PATCHES)
    sorts = ''.join(f'<button type="button" class="ck" aria-pressed="{"true" if i == 0 else "false"}">{s}</button>' for i, s in enumerate(['Win rate', 'Pick rate', 'Matches']))
    inner = f'''<h1 class="sr">Deadlock hero tier list</h1>
<section aria-label="Overview" class="p" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(200px, 100%), 1fr)); margin-left: 0">{kp}</section>
<div style="display: flex; flex-wrap: wrap; gap: 16px; align-items: flex-start">
<section aria-labelledby="tl-h" class="p" style="flex: 999 1 900px">
<div class="ph"><h2 id="tl-h">Hero tier list</h2><span>T: S ≥54% A ≥52% B ≥50% C ≥48% D &lt;48%</span></div>
<div style="display: flex; flex-wrap: wrap; gap: 8px; align-items: center; padding: 8px 10px; border-bottom: 1px solid {BD}"><span style="font-size: 12px; color: {MUT}">Sort</span>{sorts}<span style="margin-left: auto; font-size: 12px; color: {MUT}">Win bar: gap from 50%, ±10 pts full width. Solid = above, outline = below.</span></div>
<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(460px, 100%), 1fr)); column-gap: 1px; background: {BD}">
<div style="background: {PANEL}; min-width: 0; overflow-x: auto">{tl(TIER[:22], 'Heroes ranked 1 to 22')}</div>
<div style="background: {PANEL}; min-width: 0; overflow-x: auto">{tl(TIER[22:], 'Heroes ranked 23 to 44')}</div>
</div>
</section>
<aside style="flex: 1 1 300px; display: flex; flex-direction: column; gap: 16px; min-width: 0">
<section aria-labelledby="ps-h" class="p"><div class="ph"><h2 id="ps-h">Player lookup</h2></div>
<form role="search" style="display: flex; flex-direction: column; gap: 6px; padding: 12px 10px">
<label for="home-q" style="font-size: 13px">Steam name or account ID</label>
<div style="display: flex; border: 1px solid {ACC}"><input id="home-q" type="search" placeholder="e.g. 12345678" style="flex: 1; min-width: 0; height: 42px; padding: 0 10px; border: none; background: {PG}; color: {INK}; font: 14px 'Geist Mono', monospace"><button type="submit" style="height: 42px; padding: 0 16px; border: none; background: {ACC}; color: {PG}; font: 600 14px Geist, sans-serif">Search</button></div>
</form></section>
<section id="leaderboard" aria-labelledby="lb-h" class="p"><div class="ph"><h2 id="lb-h">EU leaderboard</h2><a href="Main.dc.html#leaderboard" style="display: inline-flex; align-items: center; min-height: 36px">Top 10</a></div>
<table class="t"><thead><tr><th scope="col" class="n" style="width: 12%">#</th><th scope="col" style="width: 38%">Player</th><th scope="col" style="width: 50%">Top heroes</th></tr></thead><tbody>{lead}</tbody></table></section>
<section aria-labelledby="pt-h" class="p"><div class="ph"><h2 id="pt-h">Patches</h2></div>
<table class="t"><thead><tr><th scope="col" style="width: 50%">Title</th><th scope="col" class="n" style="width: 50%">Posted</th></tr></thead><tbody>{pt}</tbody></table></section>
</aside>
</div>'''
    return page('Deadlock Stats: Home', HELMET, root(inner, H, 'Home'), 1440, H), H


def hero_head(cur_tab):
    s = MKS
    tabs = ''.join(f'<a class="nl" href="{h}"' + (' aria-current="page"' if n == cur_tab else '') + f'>{n}</a>' for n, h in [('Overview', 'Hero.dc.html'), ('Items &amp; builds', 'Items.dc.html')])
    d = (s['win_rate'] - .5) * 100
    kp = ''.join([kpi('Win rate', pct(s['win_rate'], 2), sgn(d) + ' vs 50%'), kpi('Pick rate', pct(s['pick_rate'], 2), 'of all matches'), kpi('Matches', num(s['matches'])),
                  kpi('KDA', f"{s['kda']:.2f}"), kpi('Avg net worth', num(s['avg_net_worth']), 'souls')])
    return f'''<section aria-labelledby="h1" class="p">
<div style="display: flex; flex-wrap: wrap; align-items: stretch">
<div style="display: flex; align-items: center; gap: 14px; padding: 10px 16px 10px 12px; flex: 1 1 320px">
{hicon('Mo & Krill', 56)}
<div style="display: flex; flex-direction: column; gap: 2px"><h1 id="h1" style="margin: 0; font-size: 26px; font-weight: 600; letter-spacing: -.01em">Mo &amp; Krill</h1>
<span style="display: flex; gap: 12px; font-size: 13px; color: {MUT}"><span>Tier <b class="m" style="color: {INK}">C</b></span><span>Rank <b class="m" style="color: {INK}">{MK_RANK}/44</b></span><span>Patch <b class="m" style="color: {INK}">{PATCHES[0]['title']}</b></span></span></div>
</div>
<div style="display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); flex: 999 1 760px">{kp}</div>
</div>
<nav aria-label="Hero sections" style="display: flex; border-top: 1px solid {BD}; padding: 0 6px">{tabs}</nav>
</section>'''


# ------------------------------------------------------------------ HERO
def hero():
    H = 960
    maxp = max(i['pick_rate'] for i in CORE)
    core = ''.join(f'<tr><th scope="row" class="rh"><span style="display: flex; align-items: center; gap: 8px">{iicon(i)}{esc(i["name"])}</span></th><td style="color: {MUT}">{i["slot"]}</td><td class="n">{num(i["cost"])}</td><td class="n"><span style="display: inline-flex; align-items: center; gap: 6px">{pct(i["pick_rate"], 1)}{hbar(i["pick_rate"] / maxp, 40)}</span></td><td class="n">{pct(i["win_rate"], 2)}</td><td class="n">{i["avg_buy_min"]:.1f}</td></tr>' for i in CORE)

    o = BEST_ORDER['order']
    n = len(o)
    head = ''.join(f'<th scope="col" class="n" style="width: {round(76/n, 2)}%; text-align: center !important; padding: 6px 0">{k+1}</th>' for k in range(n))
    mat = ''
    for ab in ABIL:
        cnt = 0
        cells = ''
        for a in o:
            if a['name'] == ab:
                cnt += 1
                cells += f'<td class="m" style="text-align: center; padding: 3px 1px"><span style="display: grid; place-items: center; height: 24px; background: {ACC}; color: {PG}; font-weight: 600; font-size: 12px">{cnt}</span></td>'
            else:
                cells += f'<td style="padding: 3px 1px"><span aria-hidden="true" style="display: block; height: 24px; background: {PANEL2}"></span></td>'
        mat += f'<tr><th scope="row" class="rh"><span style="display: flex; align-items: center; gap: 8px"><img src="{U["ab_" + slug(ab)]}" alt="" width="22" height="22" style="width: 22px; height: 22px">{ab}</span></th>{cells}</tr>'
    routes = ''.join(f'<tr><th scope="row" class="rh m" style="font-weight: 400; color: {MUT}">{" ".join(a["name"][0] if a["name"] != "Sand Blast" else "SB" for a in od["order"])}</th><td class="n" style="color: {ACC if od is BEST_ORDER else INK}; font-weight: 600">{pct(od["win_rate"], 2)}</td><td class="n">{num(od["matches"])}</td></tr>' for od in sorted(ORDERS, key=lambda x: -x['win_rate']))

    def mt(lst, key, cap, lab='M&amp;K win'):
        r = ''
        for h in lst:
            d = (h[key] - .5) * 100
            r += f'<tr><th scope="row" class="rh"><span style="display: flex; align-items: center; gap: 8px">{hicon(h["name"], 22)}{esc(h["name"])}</span></th><td class="n"><span style="display: inline-flex; align-items: center; gap: 6px">{pct(h[key], 2)}{dbar(d)}</span></td><td class="n" style="color: {ACC if d >= 0 else MUT}">{sgn(d, 1)}</td><td class="n" style="color: {MUT}">{short(h["matches"])}</td></tr>'
        return f'<table class="t"><caption class="sr">{cap}</caption><thead><tr><th scope="col" style="width: 38%">Hero</th><th scope="col" class="n" style="width: 30%">{lab}</th><th scope="col" class="n" style="width: 14%">Δ pts</th><th scope="col" class="n" style="width: 18%">Matches</th></tr></thead><tbody>{r}</tbody></table>'

    inner = f'''{hero_head('Overview')}
<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(600px, 100%), 1fr)); gap: 16px; align-items: start">
<section aria-labelledby="core-h" class="p"><div class="ph"><h2 id="core-h">Core items</h2><span>top 6 by pick rate</span></div>
<div style="overflow-x: auto"><table class="t"><thead><tr><th scope="col" style="width: 36%">Item</th><th scope="col" style="width: 12%">Slot</th><th scope="col" class="n" style="width: 11%">Cost</th><th scope="col" class="n" style="width: 19%">Pick</th><th scope="col" class="n" style="width: 11%">Win</th><th scope="col" class="n" style="width: 11%">Buy min</th></tr></thead><tbody>{core}</tbody></table></div>
</section>
<section aria-labelledby="ab-h" class="p"><div class="ph"><h2 id="ab-h">Ability order</h2><span>best route <b class="m" style="color: {ACC}">{pct(BEST_ORDER['win_rate'], 2)}</b>, {num(BEST_ORDER['matches'])} matches</span></div>
<div style="overflow-x: auto"><table class="t" style="min-width: 560px"><caption class="sr">Ability point order, highest win rate route. Numbers count points in each ability.</caption><thead><tr><th scope="col" style="width: 24%">Ability</th>{head}</tr></thead><tbody>{mat}</tbody></table></div>
<div style="border-top: 1px solid {BD}"><table class="t"><caption class="sr">Three most played routes</caption><thead><tr><th scope="col" style="width: 64%">Route (S Scorn, SB Sand Blast, B Burrow, C Combo)</th><th scope="col" class="n" style="width: 18%">Win</th><th scope="col" class="n" style="width: 18%">Matches</th></tr></thead><tbody>{routes}</tbody></table></div>
</section>
</div>
<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(420px, 100%), 1fr)); gap: 16px; align-items: start">
<section aria-labelledby="hc-h" class="p"><div class="ph"><h2 id="hc-h">Hard counters</h2><span>lowest M&amp;K win</span></div>{mt(MK['counters_hard'], 'mk_win_rate', 'Hard counters')}</section>
<section aria-labelledby="fm-h" class="p"><div class="ph"><h2 id="fm-h">Favorable matchups</h2><span>highest M&amp;K win</span></div>{mt(MK['favorable_matchups'], 'mk_win_rate', 'Favorable matchups')}</section>
<section aria-labelledby="sy-h" class="p"><div class="ph"><h2 id="sy-h">Best synergies</h2><span>same team</span></div>{mt(MK['best_synergies'], 'win_rate', 'Best synergies', 'Duo win')}</section>
</div>'''
    return page('Deadlock Stats: Mo & Krill', HELMET, root(inner, H, 'Heroes'), 1440, H), H


# ------------------------------------------------------------------ ITEMS
def items():
    H = 1720
    allit = sorted(POP + WEAPON, key=lambda i: -i['pick_rate'])
    maxp = allit[0]['pick_rate']
    rows = ''
    for i in allit:
        d = (i['win_rate'] - .5) * 100
        pos = min(i['avg_buy_min'] / 40, 1) * 60
        rows += f'<tr><th scope="row" class="rh"><span style="display: flex; align-items: center; gap: 8px">{iicon(i)}{esc(i["name"])}</span></th><td style="color: {MUT}">{i["slot"]}</td><td class="n">{i["tier"]}</td><td class="n">{num(i["cost"])}</td><td class="n"><span style="display: inline-flex; align-items: center; gap: 6px">{pct(i["pick_rate"], 1)}{hbar(i["pick_rate"] / maxp, 40)}</span></td><td class="n"><span style="display: inline-flex; align-items: center; gap: 6px">{pct(i["win_rate"], 2)}{dbar(d)}</span></td><td class="n" style="color: {MUT}">{short(i["matches"])}</td><td class="n"><span style="display: inline-flex; align-items: center; gap: 6px">{i["avg_buy_min"]:.1f}<span aria-hidden="true" style="position: relative; width: 60px; height: 8px; border-bottom: 1px solid {BD}"><span style="position: absolute; left: {pos:.0f}px; top: 0; width: 2px; height: 8px; background: {INK}"></span></span></span></td></tr>'
    best = ''.join(f'<tr><td class="n" style="color: {MUT}">{k+1}</td><th scope="row" class="rh"><span style="display: flex; align-items: center; gap: 8px">{iicon(i)}{esc(i["name"])}</span></th><td class="n" style="color: {ACC}; font-weight: 600">{pct(i["win_rate"], 2)}</td><td class="n">{pct(i["pick_rate"], 1)}</td><td class="n" style="color: {MUT}">{i["avg_buy_min"]:.1f}</td></tr>' for k, i in enumerate(BEST))
    maxf = BUILDS[0]['favorites']
    builds = ''
    for b in BUILDS:
        lang = ' lang="ru"' if any('Ѐ' <= c <= 'ӿ' for c in b['name']) else ''
        builds += f'<tr><th scope="row" class="rh"{lang} style="white-space: normal">{esc(b["name"])}</th><td class="n"><span style="display: inline-flex; align-items: center; gap: 6px">{num(b["favorites"])}{hbar(b["favorites"] / maxf, 60, ACC)}</span></td><td{lang} style="color: {MUT}; white-space: normal">{esc(", ".join(b["cats"]))}</td><td class="n">{b["sections"]}</td><td class="n">{b["items"]}</td><td class="n">v{b["version"]}</td><td class="n" style="color: {MUT}">{b["updated"]}</td><td><a href="Items.dc.html#builds" style="display: inline-flex; align-items: center; min-height: 32px">Open</a></td></tr>'
    slot = ''.join(f'<button type="button" class="ck" aria-pressed="{"true" if k == 0 else "false"}">{s}</button>' for k, s in enumerate(['All', 'Weapon', 'Vitality', 'Spirit']))
    tier = ''.join(f'<button type="button" class="ck" aria-pressed="{"true" if k == 0 else "false"}">{s}</button>' for k, s in enumerate(['All', '1', '2', '3', '4']))
    inner = f'''{hero_head('Items &amp; builds')}
<div role="toolbar" aria-label="Item filters" class="p" style="flex-direction: row; flex-wrap: wrap; align-items: center; gap: 8px; padding: 8px 10px">
<span style="font-size: 12px; color: {MUT}">Slot</span>{slot}<span style="width: 12px"></span><span style="font-size: 12px; color: {MUT}">Tier</span>{tier}
<label for="sort" style="margin-left: auto; font-size: 12px; color: {MUT}">Sort by</label><select id="sort" style="height: 44px; padding: 0 10px; background: {PG}; color: {INK}; border: 1px solid {BD}; font: 13px Geist, sans-serif"><option>Pick rate</option><option>Win rate</option><option>Buy minute</option></select>
</div>
<div style="display: flex; flex-wrap: wrap; gap: 16px; align-items: flex-start">
<section aria-labelledby="it-h" class="p" style="flex: 999 1 880px"><div class="ph"><h2 id="it-h">Item stats</h2><span>top 24 bought + top 4 weapon</span></div>
<div style="overflow-x: auto"><table class="t" style="min-width: 860px"><thead><tr><th scope="col" style="width: 25%">Item</th><th scope="col" style="width: 8%">Slot</th><th scope="col" class="n" style="width: 5%">T</th><th scope="col" class="n" style="width: 7%">Cost</th><th scope="col" class="n" style="width: 15%">Pick</th><th scope="col" class="n" style="width: 16%">Win</th><th scope="col" class="n" style="width: 9%">Matches</th><th scope="col" class="n" style="width: 15%">Buy min, 0 to 40</th></tr></thead><tbody>{rows}</tbody></table></div>
</section>
<section aria-labelledby="bw-h" class="p" style="flex: 1 1 380px"><div class="ph"><h2 id="bw-h">Highest win rate</h2><span>all tier 4</span></div>
<table class="t"><thead><tr><th scope="col" class="n" style="width: 8%">#</th><th scope="col" style="width: 46%">Item</th><th scope="col" class="n" style="width: 16%">Win</th><th scope="col" class="n" style="width: 15%">Pick</th><th scope="col" class="n" style="width: 15%">Min</th></tr></thead><tbody>{best}</tbody></table>
</section>
</div>
<section id="builds" aria-labelledby="cb-h" class="p"><div class="ph"><h2 id="cb-h">Community builds</h2><span>by favorites</span></div>
<div style="overflow-x: auto"><table class="t" style="min-width: 980px"><thead><tr><th scope="col" style="width: 26%">Build</th><th scope="col" class="n" style="width: 14%">Favorites</th><th scope="col" style="width: 26%">Sections</th><th scope="col" class="n" style="width: 6%">Sect.</th><th scope="col" class="n" style="width: 6%">Items</th><th scope="col" class="n" style="width: 5%">Ver</th><th scope="col" class="n" style="width: 11%">Updated</th><th scope="col" style="width: 6%">Link</th></tr></thead><tbody>{builds}</tbody></table></div>
</section>'''
    return page('Deadlock Stats: Mo & Krill items and builds', HELMET, root(inner, H, 'Items'), 1440, H), H


# ------------------------------------------------------------------ PLAYER
def player():
    H = 1100
    maxnw = max(m['net_worth'] for m in MATCHES)
    rows = ''
    for m in MATCHES:
        res = (f'<span class="m" style="display: inline-grid; place-items: center; width: 22px; height: 20px; background: {ACC}; color: {PG}; font-weight: 600">W</span><span class="sr">Win</span>' if m['won'] else
               f'<span class="m" style="display: inline-grid; place-items: center; width: 22px; height: 20px; box-sizing: border-box; border: 1px solid {MUT}; color: {MUT}">L</span><span class="sr">Loss</span>')
        rows += f'<tr><td class="m" style="color: {MUT}">{date(m["start_time"], "%m-%d %H:%M")}</td><td>{res}</td><th scope="row" class="rh"><span style="display: flex; align-items: center; gap: 8px">{hicon(m["hero"]["name"])}{esc(m["hero"]["name"])}</span></th><td class="n">{m["player_kills"]}</td><td class="n">{m["player_deaths"]}</td><td class="n">{m["player_assists"]}</td><td class="n">{m["kda"]:.2f}</td><td class="n"><span style="display: inline-flex; align-items: center; gap: 6px">{num(m["net_worth"])}{hbar(m["net_worth"] / maxnw, 44)}</span></td><td class="n">{m["last_hits"]}</td><td class="n">{m["hero_level"]}</td><td class="n">{m["dur"]}</td><td style="color: {MUT}">{m["rank_name"]}</td></tr>'
    hs = ''.join(f'<tr><th scope="row" class="rh"><span style="display: flex; align-items: center; gap: 8px">{hicon(h["name"])}{esc(h["name"])}</span></th><td class="n">{num(h["matches_played"])}</td><td class="n" style="color: {ACC if h["wr"] >= .5 else MUT}">{pct(h["wr"], 1)}</td><td class="n">{h["kda"]:.2f}</td><td class="n">{round(h["networth_per_min"]):,}</td></tr>' for h in HSTATS)
    mates = ''.join(f'<tr><th scope="row" class="rh">{esc(t["name"])}</th><td class="n">{t["matches"]}</td><td class="n">{t["wins"]}</td><td class="n" style="color: {ACC if t["wr"] >= .5 else MUT}">{pct(t["wr"], 1)}</td></tr>' for t in MATES)
    form = ''.join(f'<li class="m" style="display: grid; place-items: center; width: 24px; height: 24px; box-sizing: border-box; font-size: 12px; font-weight: 600; {"background: " + ACC + "; color: " + PG if m["won"] else "border: 1px solid " + MUT + "; color: " + MUT}">{"W" if m["won"] else "L"}</li>' for m in reversed(MATCHES))
    kp = ''.join([kpi('Last 20', f'{WINS}W {LOSSES}L', pct(WINS / 20, 0) + ' win rate'), kpi('KDA', f'{AVG_KDA:.2f}', f'{AVG_K:.1f} / {AVG_D:.1f} / {AVG_A:.1f} avg'),
                  kpi('Net worth', num(round(AVG_NW)), 'average'), kpi('Rank move', 'Asc 3 → 5', 'over 20 matches'), kpi('Win streak', STREAK, 'entering last match')])
    inner = f'''<section aria-labelledby="h1" class="p" style="flex-direction: row; flex-wrap: wrap; align-items: stretch">
<div style="display: flex; align-items: center; gap: 14px; padding: 10px 16px 10px 12px; flex: 1 1 360px">
<img src="{U['rank_10_5']}" alt="Rank badge: {P_RANK_NAME}" width="76" height="60" style="width: 76px; height: 60px; object-fit: contain">
<div style="display: flex; flex-direction: column; gap: 2px"><h1 id="h1" style="margin: 0; font-size: 26px; font-weight: 600">{esc(P['name'])}</h1><span style="font-size: 13px; color: {MUT}">Rank <b style="color: {INK}">{P_RANK_NAME}</b>, badge <span class="m">{P['rank']['badge']}</span></span></div>
</div>
<div style="display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); flex: 999 1 760px">{kp}</div>
</section>
<aside aria-label="Data coverage" style="display: flex; flex-wrap: wrap; gap: 8px 12px; align-items: center; padding: 8px 12px; border: 1px dashed {MUT}; font-size: 13px">
<b class="m" style="color: {ACC}">COVERAGE</b><span>Match history may be incomplete. deadlock-api.com records every match only for tracked accounts; others show what it happened to collect.</span>
</aside>
<div style="display: flex; flex-wrap: wrap; gap: 16px; align-items: flex-start">
<section aria-labelledby="m-h" class="p" style="flex: 999 1 900px"><div class="ph"><h2 id="m-h">Recent matches</h2><span>20 most recent, UTC</span></div>
<div style="display: flex; align-items: center; gap: 10px; padding: 8px 10px; border-bottom: 1px solid {BD}; flex-wrap: wrap"><span style="font-size: 12px; color: {MUT}">Form, oldest to newest</span><ol aria-label="Results, oldest to newest" style="list-style: none; margin: 0; padding: 0; display: flex; gap: 3px">{form}</ol></div>
<div style="overflow-x: auto"><table class="t" style="min-width: 880px"><thead><tr><th scope="col" style="width: 11%">Date</th><th scope="col" style="width: 5%">Res</th><th scope="col" style="width: 15%">Hero</th><th scope="col" class="n" style="width: 5%">K</th><th scope="col" class="n" style="width: 5%">D</th><th scope="col" class="n" style="width: 5%">A</th><th scope="col" class="n" style="width: 7%">KDA</th><th scope="col" class="n" style="width: 14%">Net worth</th><th scope="col" class="n" style="width: 6%">LH</th><th scope="col" class="n" style="width: 5%">Lvl</th><th scope="col" class="n" style="width: 7%">Dur</th><th scope="col" style="width: 15%">Rank</th></tr></thead><tbody>{rows}</tbody></table></div>
</section>
<div style="flex: 1 1 360px; display: flex; flex-direction: column; gap: 16px; min-width: 0">
<section aria-labelledby="hs-h" class="p"><div class="ph"><h2 id="hs-h">Hero stats</h2><span>all time</span></div>
<table class="t"><thead><tr><th scope="col" style="width: 34%">Hero</th><th scope="col" class="n" style="width: 16%">Games</th><th scope="col" class="n" style="width: 16%">Win</th><th scope="col" class="n" style="width: 14%">KDA</th><th scope="col" class="n" style="width: 20%">NW/min</th></tr></thead><tbody>{hs}</tbody></table></section>
<section aria-labelledby="tm-h" class="p"><div class="ph"><h2 id="tm-h">Frequent teammates</h2></div>
<table class="t"><thead><tr><th scope="col" style="width: 46%">Player</th><th scope="col" class="n" style="width: 18%">Games</th><th scope="col" class="n" style="width: 18%">Wins</th><th scope="col" class="n" style="width: 18%">Win</th></tr></thead><tbody>{mates}</tbody></table></section>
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
            x += 1520
        idx = {'v': 3, 'createdOnFiles': {'v': 1, 'at': '2026-12-12T19:40:00Z'}, 'title': 'Deadlock Stats — Data Terminal',
               'launch': {'view': 'canvas'}, 'pages': [], 'boards': boards, 'order': list(FILES),
               'notes': {'heading': {'x': 0, 'y': -320, 'text': 'Data Terminal', 'kind': 'title1', 'maxW': x - 80},
                         'palette': {'x': x, 'y': 0, 'w': 360, 'fill': 'gray', 'size': 's',
                                     'text': 'Palette (Dota_app tokens): page #101315, panel #161A1D, ink #EEF1F2, muted #A9B3B8, border #2B3236. Deadlock accent: spectral mint #5EEAD4.\nType: Geist for UI, Geist Mono with tabular figures for every number.\nMotifs: 1px panel grid, diverging win bars around 50% (solid above, outline below), no decoration.'}},
               'designSystems': []}
        json.dump(idx, open(OUT + 'canvas.json', 'w'), ensure_ascii=False)
        print(hs)
    else:
        html_, h = FILES[which]()
        open(OUT + which, 'w').write(html_)
        print(which, h, len(html_))
