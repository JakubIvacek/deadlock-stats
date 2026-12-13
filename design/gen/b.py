"""Canvas B: Occult Deco, Seance Paper (light, editorial almanac)."""
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from data import *

U = json.load(open(os.path.join(os.path.dirname(__file__), 'urls_B.json')))
OUT = '/tmp/claude-1000/s/404402901355/scratchpad/B/project/'

PAPER, LEAF, INK, MUT, HAIR, TEAL = '#E8E0CB', '#F2ECDD', '#1C1B17', '#55503F', '#B5AA8E', '#1D5C58'

HELMET = f'''<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IM+Fell+English:ital@0;1&amp;family=IM+Fell+English+SC&amp;family=Archivo:wght@400;500;600;700&amp;display=swap">
<style>
body{{margin:0;background:{PAPER}}}
a{{color:{TEAL}}}a:hover{{color:{INK}}}
:focus-visible{{outline:2px solid {TEAL};outline-offset:3px}}
.fe{{font-family:'IM Fell English',Georgia,serif;font-weight:400}}
.sc{{font-family:'IM Fell English SC',Georgia,serif;font-weight:400;letter-spacing:.05em}}
.tarot{{background:{LEAF};border:1px solid {INK};outline:1px solid {INK};outline-offset:-7px;padding:18px 14px 16px;display:flex;flex-direction:column;align-items:center;gap:8px;text-align:center;min-width:0}}
.arch{{border:1px solid {INK};border-radius:999px 999px 0 0;background:#DDD3B9;display:grid;place-items:center;overflow:hidden}}
.hd{{display:flex;flex-direction:column;align-items:center;gap:6px;margin:0;text-align:center}}
.hd::after{{content:"";width:220px;height:5px;border-top:1px solid {INK};border-bottom:1px solid {INK}}}
.t{{width:100%;border-collapse:separate;border-spacing:0;overflow:clip;font-variant-numeric:tabular-nums lining-nums}}
.t th{{font:600 12px Archivo,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:{INK};text-align:left;padding:10px 8px;border-bottom:3px double {INK}}}
.t td,.t .rh{{padding:8px;border-bottom:1px dotted #8C8268;font-size:15px}}
.t .rh{{text-align:left;font:500 15px Archivo,sans-serif;text-transform:none;letter-spacing:0}}
.t tbody tr:last-child td,.t tbody tr:last-child th{{border-bottom:1px solid {INK}}}
.n{{text-align:right !important}}
.nl{{display:flex;align-items:center;min-height:44px;padding:0 12px;color:{INK};text-decoration:none;font-size:19px}}
.nl[aria-current]{{color:{TEAL};text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:6px}}
::placeholder{{color:#6B6552}}
.sr{{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}}
</style>'''


def nav(cur, search=True):
    links = ''.join(f'<a class="nl sc" href="{h}"' + (' aria-current="page"' if n == cur else '') + f'>{n}</a>' for n, h in NAV)
    s = ''
    if search:
        s = f'''<form role="search" style="display: flex; align-items: center; gap: 0; margin-left: auto; border-bottom: 1px solid {INK}">
<label for="q-{cur}" class="sr">Search players</label>
<input id="q-{cur}" type="search" placeholder="Player name or ID" style="width: 190px; height: 44px; border: none; background: transparent; color: {INK}; font: 15px Archivo, sans-serif">
<button type="submit" class="sc" style="height: 44px; padding: 0 6px 0 12px; border: none; background: transparent; color: {TEAL}; font-size: 18px">Search</button>
</form>'''
    return f'''<header style="border-bottom: 1px solid {INK}">
<div style="max-width: 1360px; margin: 0 auto; padding: 0 40px; min-height: 72px; display: flex; flex-wrap: wrap; align-items: center; gap: 8px 28px">
<a href="Main.dc.html" class="fe" style="font-size: 28px; color: {INK}; text-decoration: none; display: flex; align-items: center; min-height: 44px; font-style: italic">Deadlock Stats</a>
<nav aria-label="Primary" style="display: flex; flex-wrap: wrap">{links}</nav>
{s}
</div>
</header>'''


FOOT = f'''<footer style="margin-top: 80px; border-top: 3px double {INK}">
<div style="max-width: 1360px; margin: 0 auto; padding: 28px 40px 44px; display: flex; flex-wrap: wrap; justify-content: space-between; gap: 12px; font-size: 14px; color: {MUT}">
<p style="margin: 0">Not affiliated with Valve. Data: <a href="https://deadlock-api.com">deadlock-api.com</a></p>
<p class="fe" style="margin: 0; font-style: italic; font-size: 16px">An unofficial almanac. Figures as fetched December 12, 2026.</p>
</div>
</footer>'''


def root(inner, h, cur, search=True):
    return f'''<div style="min-height: {h}px; background: {PAPER}; color: {INK}; font-family: Archivo, 'Helvetica Neue', sans-serif; font-size: 16px; line-height: 1.5; font-variant-numeric: tabular-nums lining-nums">
{nav(cur, search)}
<main style="max-width: 1360px; margin: 0 auto; padding: 40px 40px 0; display: flex; flex-direction: column; gap: 72px">
{inner}
</main>
{FOOT}
</div>'''


def hicon(name, size=30):
    k = 'h_' + slug(name)
    if k in U:
        return f'<img src="{U[k]}" alt="" width="{size}" height="{size}" style="width: {size}px; height: {size}px; flex: none; object-fit: contain">'
    return f'<span aria-hidden="true" class="sc" style="width: {size}px; height: {size}px; flex: none; display: grid; place-items: center; border: 1px solid {INK}; border-radius: 999px 999px 0 0; font-size: {max(12, size // 2.4):.0f}px">{initials(name)}</span>'


def iicon(it, size=32):
    k = 'i_' + slug(it['name'])
    if k in U:
        return f'<img src="{U[k]}" alt="" width="{size}" height="{size}" style="width: {size}px; height: {size}px; flex: none; border: 1px solid {INK}">'
    return f'<span aria-hidden="true" class="sc" style="width: {size}px; height: {size}px; flex: none; display: grid; place-items: center; border: 1px solid {INK}; background: {LEAF}; font-size: 13px">{initials(it["name"])}</span>'


def heading(id_, text, sub=None, level=2, size=46):
    s = f'<p style="margin: 0; max-width: 64ch; color: {MUT}; font-size: 16px">{sub}</p>' if sub else ''
    return f'<div class="hd"><h{level} id="{id_}" class="fe" style="margin: 0; font-size: {size}px; line-height: 1.1">{text}</h{level}>{s}</div>'


def tabs(cur):
    t = [('Overview', 'Hero.dc.html'), ('Items &amp; builds', 'Items.dc.html')]
    return ''.join(f'<a class="nl sc" href="{h}"' + (' aria-current="page"' if n == cur else '') + f'>{n}</a>' for n, h in t)


# ------------------------------------------------------------------ HOME
def home():
    H = 3200
    g, baba, haze, mir = BYNAME['Graves'], BYNAME['Baba'], BYNAME['Haze'], BYNAME['Mirage']
    stories = [
        ('Patch leader', g, pct(g['win_rate']), f"Graves wins {pct(g['win_rate'])} of {num(g['matches'])} matches and is picked in {pct(g['pick_rate'])} of them."),
        ('Sleeper pick', baba, pct(baba['win_rate']), f"Baba sits sixth by win rate, yet appears in only {pct(baba["pick_rate"])} of matches."),
        ('Most picked', haze, pct(haze['pick_rate']), f"Haze appears in {pct(haze['pick_rate'])} of matches, more than any hero, and still wins {pct(haze['win_rate'])}."),
        ('Long odds', mir, pct(mir['win_rate']), f"Mirage has the lowest win rate of all 44 heroes, picked in {pct(mir['pick_rate'])} of matches."),
    ]
    st = ''
    for i, (lab, h, big, line) in enumerate(stories):
        st += f'''<article style="display: flex; flex-direction: column; gap: 10px; padding: 0 28px; {"border-left: 1px solid " + INK if i else ""}; min-width: 0">
<span class="sc" style="color: {TEAL}; font-size: 19px">{lab}</span>
<div style="display: flex; align-items: center; gap: 14px">{hicon(h['name'], 60)}<h3 class="fe" style="margin: 0; font-size: 34px; line-height: 1.05">{esc(h['name'])}</h3></div>
<span class="fe" style="font-size: 52px; line-height: 1">{big}</span>
<p style="margin: 0; font-size: 15px; color: {MUT}">{line}</p>
</article>'''

    def tarot(h):
        return f'''<li class="tarot">
<span class="sc" style="font-size: 17px">{ROMAN[h['rank']]}</span>
<span class="arch" style="width: 100px; height: 118px">{hicon(h['name'], 88)}</span>
<b class="fe" style="font-size: 22px; font-weight: 400; line-height: 1.1">{esc(h['name'])}</b>
<span style="font-weight: 700; font-size: 20px">{pct(h['win_rate'])}</span>
<span style="font-size: 13px; color: {MUT}">picked {pct(h['pick_rate'])}</span>
</li>'''

    rest = TIER[10:]
    half = (len(rest) + 1) // 2

    def ledger(rows, cap):
        r = ''
        for h in rows:
            nm = esc(h['name'])
            cell = f'<a href="Hero.dc.html" style="font-weight: 700">{nm}</a>' if h['name'] == 'Mo & Krill' else nm
            r += f'<tr><td class="sc" style="color: {MUT}">{ROMAN[h["rank"]]}</td><th scope="row" class="rh">{cell}</th><td class="sc" style="text-align: center">{h["tier"]}</td><td class="n" style="font-weight: 600">{pct(h["win_rate"])}</td><td class="n">{pct(h["pick_rate"])}</td><td class="n" style="color: {MUT}">{num(h["matches"])}</td></tr>'
        return f'<table class="t"><caption class="sr">{cap}</caption><thead><tr><th scope="col" style="width: 15%">No.</th><th scope="col" style="width: 27%">Hero</th><th scope="col" style="width: 10%; text-align: center">Tier</th><th scope="col" class="n" style="width: 15%">Win</th><th scope="col" class="n" style="width: 15%">Pick</th><th scope="col" class="n" style="width: 18%">Matches</th></tr></thead><tbody>{r}</tbody></table>'

    lead = ''.join(f'<li style="display: grid; grid-template-columns: 44px minmax(0, 1fr); gap: 0 10px; padding: 9px 0; border-bottom: 1px dotted #8C8268"><span class="sc" style="font-size: 20px; color: {TEAL}">{ROMAN[l["rank"]]}</span><span><b style="font-weight: 600">{esc(l["name"])}</b><br><span style="font-size: 14px; color: {MUT}">{esc(", ".join(l["top_heroes"]) or "No hero data")}</span></span></li>' for l in LEAD)
    p0 = PATCHES[0]
    earlier = ''.join(f'<li style="display: flex; justify-content: space-between; gap: 12px; padding: 6px 0; border-top: 1px dotted #8C8268"><a href="{p["link"]}">{esc(p["title"])}</a><span style="color: {MUT}">{p["posted"]}</span></li>' for p in PATCHES[1:])

    inner = f'''<section aria-labelledby="h1" style="display: flex; flex-direction: column; align-items: center; gap: 18px; text-align: center; padding-top: 8px">
<p class="sc" style="margin: 0; font-size: 18px; padding: 6px 0; border-top: 1px solid {INK}; border-bottom: 1px solid {INK}; width: 100%">Patch {p0['title']} edition</p>
<h1 id="h1" class="fe" style="margin: 0; font-size: 104px; line-height: 1; letter-spacing: -.01em">The Hero Almanac</h1>
<p class="fe" style="margin: 0; font-size: 26px; font-style: italic; max-width: 40ch; line-height: 1.3">Every one of the {GLOBAL['heroes_count']} heroes, read from {num(GLOBAL['total_hero_matches'])} hero matches.</p>
<form role="search" style="display: flex; flex-direction: column; align-items: center; gap: 8px; width: 100%; max-width: 620px; margin-top: 10px">
<label for="home-q" class="sc" style="font-size: 19px">Look up a player</label>
<div style="display: flex; width: 100%; border: 1px solid {INK}; outline: 1px solid {INK}; outline-offset: 3px; background: {LEAF}">
<input id="home-q" type="search" placeholder="Steam name or account ID" style="flex: 1; min-width: 0; height: 54px; padding: 0 16px; border: none; background: transparent; color: {INK}; font: 17px Archivo, sans-serif">
<button type="submit" style="height: 54px; padding: 0 28px; border: none; background: {INK}; color: {LEAF}; font: 600 16px Archivo, sans-serif; letter-spacing: .04em">Search</button>
</div>
</form>
</section>

<section aria-label="This patch in brief" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(280px, 100%), 1fr)); gap: 32px 0; padding: 28px 0; border-top: 3px double {INK}; border-bottom: 3px double {INK}; margin: 0 -28px">{st}</section>

<div style="display: flex; flex-wrap: wrap; gap: 48px; align-items: flex-start">
<section aria-labelledby="arc-h" style="flex: 999 1 800px; display: flex; flex-direction: column; gap: 28px; min-width: 0">
{heading('arc-h', 'The Major Arcana', 'The ten heroes winning 52% or more of their matches. Numerals give each hero’s place among all 44 by win rate.')}
<ol style="list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(min(150px, 100%), 1fr)); gap: 16px">{''.join(tarot(h) for h in TIER[:10])}</ol>
</section>
<aside style="flex: 1 1 340px; display: flex; flex-direction: column; gap: 32px; min-width: 0">
<section aria-labelledby="patch-h" style="background: {LEAF}; border: 1px solid {INK}; outline: 1px solid {INK}; outline-offset: -7px; padding: 28px 26px; display: flex; flex-direction: column; gap: 8px">
<span class="sc" style="color: {TEAL}; font-size: 18px">Current patch</span>
<h2 id="patch-h" class="fe" style="margin: 0; font-size: 46px; line-height: 1">{p0['title']}</h2>
<p style="margin: 0; color: {MUT}">Posted {p0['posted']}.</p>
<a href="{p0['link']}" style="display: inline-flex; align-items: center; min-height: 44px; font-weight: 600">Read the patch notes</a>
<ul style="list-style: none; margin: 4px 0 0; padding: 0; font-size: 15px">{earlier}</ul>
</section>
<section id="leaderboard" aria-labelledby="lb-h" style="display: flex; flex-direction: column; gap: 6px">
<h2 id="lb-h" class="fe" style="margin: 0; font-size: 32px; border-bottom: 3px double {INK}; padding-bottom: 6px">The European top ten</h2>
<ol style="list-style: none; margin: 0; padding: 0">{lead}</ol>
<a href="Main.dc.html#leaderboard" style="display: inline-flex; align-items: center; min-height: 44px; font-weight: 600">Full leaderboard</a>
</section>
</aside>
</div>

<section aria-labelledby="led-h" style="display: flex; flex-direction: column; gap: 28px">
{heading('led-h', 'The Lesser Arcana', 'The other 34 heroes in order of win rate. Tier S starts at 54%, A at 52%, B at 50%, C at 48%; D is everything below.')}
<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(560px, 100%), 1fr)); gap: 24px 48px; align-items: start">
{ledger(rest[:half], 'Heroes ranked 11 to 27')}
{ledger(rest[half:], 'Heroes ranked 28 to 44')}
</div>
</section>'''
    return page('Deadlock Stats: Home', HELMET, root(inner, H, 'Home', search=False), 1440, H), H


# ------------------------------------------------------------------ HERO
def hero():
    H = 3080
    s = MKS
    seven = MK['counters_hard'][0]
    graves = MK['best_synergies'][0]
    pocket = MK['favorable_matchups'][0]
    figs = [('Win rate', pct(s['win_rate'], 2)), ('Pick rate', pct(s['pick_rate'], 2)), ('Matches', num(s['matches'])), ('KDA', f"{s['kda']:.2f}"), ('Net worth', num(s['avg_net_worth']))]
    fg = ''.join(f'<div style="display: flex; flex-direction: column; padding: 0 22px; {"border-left: 1px solid " + INK if i else ""}"><dt class="sc" style="order: 2; font-size: 16px; color: {MUT}">{a}</dt><dd class="fe" style="order: 1; margin: 0; font-size: 40px; line-height: 1.1">{b}</dd></div>' for i, (a, b) in enumerate(figs))

    calls = [
        ('Hard counter', seven['name'], pct(seven['mk_win_rate']), f"Mo &amp; Krill win only {pct(seven['mk_win_rate'])} of {num(seven['matches'])} matches against Seven."),
        ('Kindred spirit', graves['name'], pct(graves['win_rate']), f"Paired with Graves, the team wins {pct(graves['win_rate'])} across {num(graves['matches'])} matches."),
        ('Easy prey', pocket['name'], pct(pocket['mk_win_rate']), f"Against Pocket, Mo &amp; Krill win {pct(pocket['mk_win_rate'])} of {num(pocket['matches'])} matches."),
    ]
    cl = ''.join(f'''<article style="display: grid; grid-template-columns: 64px minmax(0, 1fr); gap: 4px 16px; align-items: center; padding: 0 28px; {"border-left: 1px solid " + INK if i else ""}">
<span class="sc" style="grid-column: 1 / -1; color: {TEAL}; font-size: 19px">{lab}</span>
{hicon(n, 64)}<span><b class="fe" style="display: block; font-size: 32px; font-weight: 400; line-height: 1.05">{esc(n)}</b><span class="fe" style="font-size: 24px">{big}</span></span>
<p style="grid-column: 1 / -1; margin: 6px 0 0; color: {MUT}; font-size: 15px">{line}</p>
</article>''' for i, (lab, n, big, line) in enumerate(calls))

    core = ''.join(f'''<li style="display: flex; flex-direction: column; align-items: center; gap: 8px; text-align: center; padding: 0 10px; {"border-left: 1px dotted #8C8268" if k else ""}">
<span class="sc" style="font-size: 16px; color: {MUT}">{ROMAN[k+1]}</span>{iicon(i, 64)}<b style="font-weight: 600; line-height: 1.25">{esc(i['name'])}</b>
<span style="font-size: 14px; color: {MUT}">{pct(i['pick_rate'], 0)} buy it, near minute {i['avg_buy_min']}</span><span style="font-size: 14px">wins {pct(i['win_rate'])}</span></li>''' for k, i in enumerate(CORE))

    o = BEST_ORDER['order']
    steps = ''.join(f'''<li style="display: flex; flex-direction: column; align-items: center; gap: 6px; min-width: 0"><span style="font-size: 12px; color: {MUT}; font-weight: 600">{k+1}</span><img src="{U['ab_' + slug(a['name'])]}" alt="{a['name']}" width="44" height="44" style="width: 44px; height: 44px; box-sizing: border-box; padding: 6px; background: {INK if a['name'] != 'Combo' else TEAL}"><span class="sc" style="font-size: 13px; line-height: 1.1">{a['name'].split()[0]}</span></li>''' for k, a in enumerate(o))
    routes = ''
    for od in sorted(ORDERS, key=lambda x: -x['win_rate']):
        first = ', '.join(a['name'] for a in od['order'][:6])
        routes += f'<tr><th scope="row" class="rh">{first} ...</th><td class="n" style="font-weight: 700; color: {TEAL if od is BEST_ORDER else INK}">{pct(od["win_rate"], 2)}</td><td class="n">{num(od["matches"])}</td></tr>'

    def mu(lst, cap):
        r = ''
        for h in lst:
            d = (h['mk_win_rate'] - .5) * 100
            r += f'<tr><th scope="row" class="rh"><span style="display: flex; align-items: center; gap: 10px">{hicon(h["name"], 34)}{esc(h["name"])}</span></th><td class="n" style="font-weight: 700">{pct(h["mk_win_rate"])}</td><td class="n">{"+" if d > 0 else "−"}{abs(d):.1f}</td><td class="n" style="color: {MUT}">{num(h["matches"])}</td></tr>'
        return f'<table class="t"><caption class="sr">{cap}</caption><thead><tr><th scope="col" style="width: 40%">Enemy hero</th><th scope="col" class="n" style="width: 20%">M&amp;K win</th><th scope="col" class="n" style="width: 18%">vs 50%</th><th scope="col" class="n" style="width: 22%">Matches</th></tr></thead><tbody>{r}</tbody></table>'

    syn = ''.join(f'''<li class="tarot" style="padding-top: 16px"><span class="arch" style="width: 76px; height: 90px">{hicon(h['name'], 68)}</span><b class="fe" style="font-size: 20px; font-weight: 400">{esc(h['name'])}</b><span style="font-weight: 700; font-size: 19px">{pct(h['win_rate'])}</span><span style="font-size: 13px; color: {MUT}">{num(h['matches'])} together</span></li>''' for h in MK['best_synergies'])

    inner = f'''<nav aria-label="Breadcrumb" style="margin-bottom: -48px; font-size: 14px"><ol style="list-style: none; margin: 0; padding: 0; display: flex; gap: 10px; color: {MUT}"><li><a href="Main.dc.html">Heroes</a></li><li aria-hidden="true">/</li><li aria-current="page">Mo &amp; Krill</li></ol></nav>
<section aria-labelledby="h1" style="display: flex; flex-wrap: wrap; gap: 56px; align-items: center">
<figure class="tarot" style="margin: 0; padding: 22px 22px 18px; flex: none; gap: 12px">
<span class="sc" style="font-size: 22px">{ROMAN[MK_RANK]}</span>
<span class="arch" style="width: 260px; height: 330px"><img src="{U['card_mo_krill']}" alt="Mo &amp; Krill hero portrait" width="260" height="353" style="width: 260px; height: 353px; object-fit: cover; margin-top: 20px"></span>
<figcaption class="sc" style="font-size: 22px">Mo &amp; Krill</figcaption>
</figure>
<div style="flex: 1 1 640px; display: flex; flex-direction: column; gap: 20px; min-width: 0">
<span class="sc" style="color: {TEAL}; font-size: 20px">Hero {ROMAN[MK_RANK]} of XLIV, tier C</span>
<h1 id="h1" class="fe" style="margin: 0; font-size: 112px; line-height: .95; font-style: italic; padding-bottom: 6px">Mo &amp; Krill</h1>
<p class="fe" style="margin: 0; font-size: 25px; line-height: 1.35; max-width: 46ch">A middling patch for the pair: they win {pct(s['win_rate'], 2)} of their matches, 25th of 44 heroes, and appear in {pct(s['pick_rate'], 2)} of games.</p>
<dl style="margin: 8px 0 0 -22px; display: flex; flex-wrap: wrap; gap: 16px 0">{fg}</dl>
<nav aria-label="Hero sections" style="display: flex; gap: 8px; border-top: 1px solid {INK}; border-bottom: 1px solid {INK}; margin-top: 6px">{tabs('Overview')}</nav>
</div>
</section>

<section aria-label="Matchup notes" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(340px, 100%), 1fr)); gap: 28px 0; padding: 28px 0; border-top: 3px double {INK}; border-bottom: 3px double {INK}; margin: 0 -28px">{cl}</section>

<section aria-labelledby="core-h" style="display: flex; flex-direction: column; gap: 28px">
{heading('core-h', 'The core purchases', 'The six items most Mo &amp; Krill players buy, in order of popularity.')}
<ol style="list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(min(180px, 100%), 1fr)); gap: 24px 0">{core}</ol>
</section>

<section aria-labelledby="ab-h" style="display: flex; flex-direction: column; gap: 28px">
{heading('ab-h', 'The order of the rite', f'Ability points in the highest win rate route, {pct(BEST_ORDER["win_rate"], 2)} over {num(BEST_ORDER["matches"])} matches. The ultimate, Combo, is in teal.')}
<div style="overflow-x: auto; background: {LEAF}; border: 1px solid {INK}; padding: 20px 18px">
<ol style="list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat({len(o)}, minmax(52px, 1fr)); gap: 8px; min-width: 900px">{steps}</ol>
</div>
<table class="t" style="max-width: 980px; align-self: center"><caption class="sr">Three most played ability routes</caption><thead><tr><th scope="col" style="width: 64%">Route, first six points</th><th scope="col" class="n" style="width: 18%">Win rate</th><th scope="col" class="n" style="width: 18%">Matches</th></tr></thead><tbody>{routes}</tbody></table>
</section>

<section aria-labelledby="mu-h" style="display: flex; flex-direction: column; gap: 28px">
{heading('mu-h', 'Friends and foes', 'Mo &amp; Krill’s win rate against each enemy, and its distance from an even 50%.')}
<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(520px, 100%), 1fr)); gap: 32px 56px">
<div style="display: flex; flex-direction: column; gap: 10px"><h3 class="fe" style="margin: 0; font-size: 28px">Hard counters</h3>{mu(MK['counters_hard'], 'Hard counters')}</div>
<div style="display: flex; flex-direction: column; gap: 10px"><h3 class="fe" style="margin: 0; font-size: 28px">Favorable matchups</h3>{mu(MK['favorable_matchups'], 'Favorable matchups')}</div>
</div>
</section>

<section aria-labelledby="syn-h" style="display: flex; flex-direction: column; gap: 28px">
{heading('syn-h', 'Best synergies', 'Team win rate when Mo &amp; Krill share a side with each hero.')}
<ul style="list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(min(180px, 100%), 1fr)); gap: 16px">{syn}</ul>
</section>'''
    return page('Deadlock Stats: Mo & Krill', HELMET, root(inner, H, 'Heroes'), 1440, H), H


# ------------------------------------------------------------------ ITEMS
def items():
    H = 3640
    top = BEST[0]
    ranked = ''.join(f'<li style="display: grid; grid-template-columns: 34px 40px minmax(0, 1fr) 70px 64px; gap: 12px; align-items: center; padding: 8px 0; border-bottom: 1px dotted #8C8268"><span class="sc" style="color: {MUT}">{ROMAN[k+2]}</span>{iicon(i, 40)}<span><b style="font-weight: 600">{esc(i["name"])}</b><br><span style="font-size: 13px; color: {MUT}">{i["slot"].title()}, picked {pct(i["pick_rate"])}</span></span><span style="text-align: right; font-weight: 700">{pct(i["win_rate"])}</span><span style="text-align: right; font-size: 14px; color: {MUT}">{i["avg_buy_min"]} min</span></li>' for k, i in enumerate(BEST[1:]))

    allpop = POP + WEAPON
    tiers = [(1, 800), (2, 1600), (3, 3200), (4, 6400)]

    def tt(t, cost):
        rows = [i for i in allpop if i['tier'] == t]
        rows.sort(key=lambda i: -i['pick_rate'])
        r = ''
        for i in rows:
            r += f'<tr><th scope="row" class="rh"><span style="display: flex; align-items: center; gap: 10px">{iicon(i, 30)}{esc(i["name"])}</span></th><td class="sc">{i["slot"].title()}</td><td class="n">{pct(i["pick_rate"])}</td><td class="n" style="font-weight: {700 if i["win_rate"] >= .5 else 400}">{pct(i["win_rate"])}</td><td class="n" style="color: {MUT}">{i["avg_buy_min"]}</td></tr>'
        return f'''<div style="display: flex; flex-direction: column; gap: 10px; min-width: 0">
<h3 class="fe" style="margin: 0; font-size: 30px; display: flex; justify-content: space-between; align-items: baseline">Tier {ROMAN[t]}<span class="sc" style="font-size: 18px; color: {MUT}">{num(cost)} souls, {len(rows)} items</span></h3>
<table class="t"><caption class="sr">Tier {t} items</caption><thead><tr><th scope="col" style="width: 42%">Item</th><th scope="col" style="width: 15%">Slot</th><th scope="col" class="n" style="width: 14%">Pick</th><th scope="col" class="n" style="width: 14%">Win</th><th scope="col" class="n" style="width: 15%">Buy min</th></tr></thead><tbody>{r}</tbody></table>
</div>'''

    builds = ''
    for k, b in enumerate(BUILDS):
        lang = ' lang="ru"' if any('Ѐ' <= c <= 'ӿ' for c in b['name']) else ''
        chips = ''.join(f'<li{lang} style="padding: 3px 10px; border: 1px solid {INK}; font-size: 13px">{esc(c)}</li>' for c in b['cats'])
        builds += f'''<li style="display: grid; grid-template-columns: 70px minmax(0, 1fr) 150px; gap: 20px; align-items: start; padding: 22px 0; border-bottom: 1px dotted #8C8268">
<span class="fe" style="font-size: 44px; line-height: 1">{ROMAN[k+1]}</span>
<div style="display: flex; flex-direction: column; gap: 10px; min-width: 0"><h3{lang} class="fe" style="margin: 0; font-size: 27px; line-height: 1.15">{esc(b['name'])}</h3><ul aria-label="Build sections" style="list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; gap: 8px">{chips}</ul><span style="font-size: 14px; color: {MUT}">{b['sections']} sections and {b['items']} items. Version {b['version']}, updated {b['updated']}.</span></div>
<div style="display: flex; flex-direction: column; align-items: flex-end"><span class="fe" style="font-size: 34px; line-height: 1.1">{num(b['favorites'])}</span><span class="sc" style="color: {MUT}">favorites</span><a href="Items.dc.html#builds" style="display: inline-flex; align-items: center; min-height: 44px; font-weight: 600">Open build</a></div>
</li>'''

    inner = f'''<section aria-labelledby="h1" style="display: flex; flex-direction: column; align-items: center; gap: 14px; text-align: center">
<span style="display: flex; align-items: center; gap: 14px"><span class="arch" style="width: 64px; height: 76px">{hicon('Mo & Krill', 58)}</span><span class="sc" style="font-size: 22px; color: {TEAL}">Mo &amp; Krill</span></span>
<h1 id="h1" class="fe" style="margin: 0; font-size: 88px; line-height: 1">The Armory</h1>
<p class="fe" style="margin: 0; font-size: 23px; font-style: italic">Items and community builds, from {num(MKS['matches'])} matches.</p>
<nav aria-label="Hero sections" style="display: flex; gap: 8px; border-top: 1px solid {INK}; border-bottom: 1px solid {INK}">{tabs('Items &amp; builds')}</nav>
</section>

<section aria-labelledby="best-h" style="display: flex; flex-wrap: wrap; gap: 48px; align-items: flex-start">
<article style="flex: 1 1 380px; background: {LEAF}; border: 1px solid {INK}; outline: 1px solid {INK}; outline-offset: -7px; padding: 32px 30px; display: flex; flex-direction: column; align-items: center; gap: 12px; text-align: center">
<span class="sc" style="color: {TEAL}; font-size: 20px">Best late buy</span>
{iicon(top, 132)}
<h2 id="best-h" class="fe" style="margin: 0; font-size: 44px; line-height: 1">{top['name']}</h2>
<span class="fe" style="font-size: 72px; line-height: 1">{pct(top['win_rate'])}</span>
<p style="margin: 0; color: {MUT}; max-width: 34ch">The highest win rate of any Mo &amp; Krill item. Picked in {pct(top['pick_rate'])} of matches, usually near minute {top['avg_buy_min']}.</p>
</article>
<div style="flex: 999 1 640px; display: flex; flex-direction: column; gap: 6px; min-width: 0">
<h2 class="fe" style="margin: 0 0 6px; font-size: 32px; border-bottom: 3px double {INK}; padding-bottom: 6px">The rest of the highest win rates</h2>
<ol style="list-style: none; margin: 0; padding: 0">{ranked}</ol>
</div>
</section>

<section aria-labelledby="tier-h" style="display: flex; flex-direction: column; gap: 28px">
{heading('tier-h', 'By tier and cost', 'The 24 most bought items plus the four most bought weapon items. Win rates of 50% or more are set in bold.')}
<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(560px, 100%), 1fr)); gap: 44px 56px; align-items: start">{''.join(tt(t, c) for t, c in tiers)}</div>
</section>

<section id="builds" aria-labelledby="b-h" style="display: flex; flex-direction: column; gap: 20px">
{heading('b-h', 'Readers’ favorites', 'The most favorited community builds. Tags show each build’s own section names.')}
<ol style="list-style: none; margin: 0; padding: 0; max-width: 1040px; width: 100%; align-self: center">{builds}</ol>
</section>'''
    return page('Deadlock Stats: Mo & Krill items and builds', HELMET, root(inner, H, 'Items'), 1440, H), H


# ------------------------------------------------------------------ PLAYER
def player():
    H = 2100
    rows = ''
    for m in MATCHES:
        res = (f'<span style="display: inline-flex; align-items: center; gap: 6px; color: {TEAL}; font-weight: 700"><span aria-hidden="true">■</span>Win</span>' if m['won'] else
               f'<span style="display: inline-flex; align-items: center; gap: 6px"><span aria-hidden="true">□</span>Loss</span>')
        rows += f'<tr><td style="color: {MUT}">{m["date"]}, {m["time"]}</td><td>{res}</td><th scope="row" class="rh"><span style="display: flex; align-items: center; gap: 10px">{hicon(m["hero"]["name"], 30)}{esc(m["hero"]["name"])}</span></th><td class="n">{m["player_kills"]} / {m["player_deaths"]} / {m["player_assists"]}</td><td class="n">{m["kda"]:.1f}</td><td class="n">{num(m["net_worth"])}</td><td class="n">{m["dur"]}</td></tr>'
    hs = ''.join(f'<tr><th scope="row" class="rh"><span style="display: flex; align-items: center; gap: 10px">{hicon(h["name"], 30)}{esc(h["name"])}</span></th><td class="n">{num(h["matches_played"])}</td><td class="n" style="font-weight: {700 if h["wr"] >= .5 else 400}">{pct(h["wr"])}</td><td class="n">{h["kda"]:.2f}</td></tr>' for h in HSTATS)
    mates = ''.join(f'<tr><th scope="row" class="rh">{esc(t["name"])}</th><td class="n">{t["matches"]}</td><td class="n" style="font-weight: {700 if t["wr"] >= .5 else 400}">{pct(t["wr"])}</td></tr>' for t in MATES)
    yam = sum(1 for m in MATCHES if m['hero']['name'] == 'Yamato')
    figs = [('Record', f'{WINS} W, {LOSSES} L'), ('KDA', f'{AVG_KDA:.2f}'), ('Per match', f'{AVG_K:.1f} / {AVG_D:.1f} / {AVG_A:.1f}'), ('Net worth', num(round(AVG_NW))), ('Most played', f'Yamato, {yam}')]
    fg = ''.join(f'<div style="display: flex; flex-direction: column; padding: 0 22px; {"border-left: 1px solid " + INK if i else ""}"><dt class="sc" style="order: 2; font-size: 16px; color: {MUT}">{a}</dt><dd class="fe" style="order: 1; margin: 0; font-size: 36px; line-height: 1.15">{b}</dd></div>' for i, (a, b) in enumerate(figs))

    inner = f'''<section aria-labelledby="h1" style="display: flex; flex-wrap: wrap; gap: 48px; align-items: center">
<figure class="tarot" style="margin: 0; flex: none; padding: 22px 22px 16px">
<span class="arch" style="width: 190px; height: 210px; background: #D3C9AD"><img src="{U['rank_10_5']}" alt="Rank badge: {P_RANK_NAME}" width="170" height="134" style="width: 170px; height: 134px; object-fit: contain; margin-top: 30px"></span>
<figcaption class="sc" style="font-size: 22px; color: {TEAL}">{P_RANK_NAME}</figcaption>
</figure>
<div style="flex: 1 1 640px; display: flex; flex-direction: column; gap: 16px; min-width: 0">
<span class="sc" style="font-size: 20px; color: {TEAL}">The player’s record</span>
<h1 id="h1" class="fe" style="margin: 0; font-size: 88px; line-height: 1">{esc(P['name'])}</h1>
<p class="fe" style="margin: 0; font-size: 25px; line-height: 1.35; max-width: 42ch">{WINS} wins and {LOSSES} losses in the last 20 matches, rising from {RANK_FROM} to {P_RANK_NAME}.<a href="#coverage" aria-label="Coverage note" style="text-decoration: none; padding: 0 4px">*</a></p>
<dl style="margin: 6px 0 0 -22px; display: flex; flex-wrap: wrap; gap: 16px 0">{fg}</dl>
</div>
</section>

<aside id="coverage" aria-label="Data coverage" style="display: flex; gap: 14px; align-items: baseline; padding: 16px 0; border-top: 1px solid {INK}; border-bottom: 1px solid {INK}">
<span class="fe" style="font-size: 30px; line-height: 1; color: {TEAL}">*</span>
<p class="fe" style="margin: 0; font-size: 19px; font-style: italic">Match history may be incomplete. deadlock-api.com keeps a full record only for accounts it tracks; for others it shows the matches it happened to collect.</p>
</aside>

<div style="display: flex; flex-wrap: wrap; gap: 56px; align-items: flex-start">
<section aria-labelledby="m-h" style="flex: 999 1 780px; display: flex; flex-direction: column; gap: 20px; min-width: 0">
<h2 id="m-h" class="fe" style="margin: 0; font-size: 40px">The last twenty matches</h2>
<div style="overflow-x: auto">
<table class="t" style="min-width: 760px"><thead><tr><th scope="col" style="width: 17%">Date (UTC)</th><th scope="col" style="width: 11%">Result</th><th scope="col" style="width: 22%">Hero</th><th scope="col" class="n" style="width: 16%">K / D / A</th><th scope="col" class="n" style="width: 9%">KDA</th><th scope="col" class="n" style="width: 14%">Net worth</th><th scope="col" class="n" style="width: 11%">Length</th></tr></thead><tbody>{rows}</tbody></table>
</div>
</section>
<div style="flex: 1 1 400px; display: flex; flex-direction: column; gap: 48px; min-width: 0">
<section aria-labelledby="hs-h" style="display: flex; flex-direction: column; gap: 14px">
<h2 id="hs-h" class="fe" style="margin: 0; font-size: 32px">Heroes of record</h2>
<table class="t"><thead><tr><th scope="col" style="width: 44%">Hero</th><th scope="col" class="n" style="width: 20%">Games</th><th scope="col" class="n" style="width: 18%">Win</th><th scope="col" class="n" style="width: 18%">KDA</th></tr></thead><tbody>{hs}</tbody></table>
</section>
<section aria-labelledby="tm-h" style="display: flex; flex-direction: column; gap: 14px">
<h2 id="tm-h" class="fe" style="margin: 0; font-size: 32px">Frequent companions</h2>
<table class="t"><thead><tr><th scope="col" style="width: 52%">Player</th><th scope="col" class="n" style="width: 24%">Games</th><th scope="col" class="n" style="width: 24%">Win</th></tr></thead><tbody>{mates}</tbody></table>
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
            x += 1520
        idx = {'v': 3, 'createdOnFiles': {'v': 1, 'at': '2026-12-12T19:35:00Z'}, 'title': 'Deadlock Stats — Occult Deco: Séance Paper',
               'launch': {'view': 'canvas'}, 'pages': [], 'boards': boards, 'order': list(FILES),
               'notes': {'heading': {'x': 0, 'y': -320, 'text': 'Occult Deco: Séance Paper', 'kind': 'title1', 'maxW': x - 80},
                         'palette': {'x': x, 'y': 0, 'w': 360, 'fill': 'gray', 'size': 's',
                                     'text': 'Palette: aged paper #E8E0CB, leaf #F2ECDD, ink #1C1B17, muted #55503F, ritual teal accent #1D5C58 (wins, labels, links).\nType: IM Fell English and IM Fell English SC (almanac display), Archivo with tabular figures for data.\nMotifs: tarot cards with arched portrait windows and Roman numerals, double rules, story callouts built from the real numbers.'}},
               'designSystems': []}
        json.dump(idx, open(OUT + 'canvas.json', 'w'), ensure_ascii=False)
        print(hs)
    else:
        html_, h = FILES[which]()
        open(OUT + which, 'w').write(html_)
        print(which, h, len(html_))
