"""Canvas D: Terminal Deco (C structure + A identity + one B callout row).

Usage: python3 d.py index | Main.dc.html | Hero.dc.html | Items.dc.html | Player.dc.html | MainPhone.dc.html | PlayerPhone.dc.html
Images: dl_d.py downloads them; urls_D.json maps image key -> uploaded /_blob url.
"""
import json, os, re, sys, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import *

U = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'urls_D.json')))
OUT = '/tmp/claude-1000/s/404402901355/scratchpad/D/project/'

# tokens: A's identity
PG, PANEL, PANEL2 = '#0C0D10', '#14151A', '#1B1C22'
BRASS, DIM, LINE, ROW = '#CDAA62', '#5E4E2E', '#2A2B31', '#202127'
TXT, MUT, VER, BAR = '#EDE7D8', '#A8A090', '#5DB39B', '#5A5648'

# sample-size thresholds (stated on the pages)
MIN_HERO = 100_000      # hero callouts
MIN_PAIR = 10_000       # matchups, synergies, ability routes
MIN_PICK = 0.05         # items shown at all
CORE_PICK = 0.20        # items allowed in "win rate leaders"; 5-20% = situational

# ---------------------------------------------------------------- data fixes
for p in PATCHES:  # date from the patch TITLE, not the forum pub_date
    mo, d_, y = re.match(r'(\d\d)-(\d\d)-(\d{4})', p['title']).groups()
    p['day'] = dt.date(int(y), int(mo), int(d_)).strftime('%b %d, %Y').replace(' 0', ' ')
PATCH = PATCHES[0]


def rank_of(badge):
    """ranked_display_badge: tier = badge // 10, subrank = badge % 10 (105 = Ascendant 5)."""
    return RANKS[badge // 10]['name'], badge % 10, U.get(f'rank_{badge // 10}_{badge % 10}')


P_RNAME, P_SUB, P_RIMG = rank_of(P['rank']['badge'])
F_RNAME, F_SUB, _ = rank_of(MATCHES[-1]['badge'])

ITEMS_ALL = {}
for i in POP + WEAPON + BEST:
    ITEMS_ALL.setdefault(i['name'], i)
SHOWN = sorted([i for i in ITEMS_ALL.values() if i['pick_rate'] >= MIN_PICK], key=lambda i: -i['pick_rate'])
HIDDEN = sorted([i for i in ITEMS_ALL.values() if i['pick_rate'] < MIN_PICK], key=lambda i: -i['pick_rate'])
LEADERS = sorted([i for i in SHOWN if i['pick_rate'] >= CORE_PICK], key=lambda i: -i['win_rate'])[:6]
SITUATIONAL = sorted([i for i in SHOWN if i['pick_rate'] < CORE_PICK], key=lambda i: -i['win_rate'])
ROUTES = sorted([o for o in ORDERS if o['matches'] >= MIN_PAIR], key=lambda o: -o['matches'])
ROUTE = ROUTES[0]  # default: most played


def ok(lst):
    return [h for h in lst if h['matches'] >= MIN_PAIR]


def top(cands, key, high=True):
    """All candidates tied at 2-decimal percent with the leader (ties shown, not hidden)."""
    s = sorted(cands, key=lambda h: (-h[key] if high else h[key], -h['matches']))
    lead = round(s[0][key] * 100, 2)
    return [h for h in s if round(h[key] * 100, 2) == lead]


HELMET = f'''<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Limelight&amp;family=Geist:wght@400;500;600&amp;family=Geist+Mono:wght@400;500;600&amp;display=swap">
<style>
body{{margin:0;background:{PG}}} a{{color:{BRASS}}}a:hover{{color:#E8CD8E}} :focus-visible{{outline:2px solid {BRASS};outline-offset:2px}} ::placeholder{{color:#8F887A}}
.m,.n{{font-family:'Geist Mono',ui-monospace,monospace;font-variant-numeric:tabular-nums}} .n{{text-align:right !important}} .d{{font-family:Limelight,serif;font-weight:400;letter-spacing:.02em}}
.sh{{display:flex;align-items:center;gap:16px;margin:0;font:400 24px Limelight,serif;color:{BRASS}}} .sh::after{{content:"";flex:1;height:3px;border-top:1px solid {DIM};border-bottom:1px solid {DIM}}}
.fr{{position:relative;border:1px solid {DIM};box-shadow:inset 0 0 0 5px {PANEL},inset 0 0 0 6px #3A311F;background:linear-gradient({BRASS},{BRASS}) 0 0/7px 7px no-repeat border-box,linear-gradient({BRASS},{BRASS}) 100% 0/7px 7px no-repeat border-box,linear-gradient({BRASS},{BRASS}) 0 100%/7px 7px no-repeat border-box,linear-gradient({BRASS},{BRASS}) 100% 100%/7px 7px no-repeat border-box,{PANEL}}}
.fr::before{{content:"";position:absolute;top:-5px;left:50%;width:8px;height:8px;background:{BRASS};transform:translateX(-50%) rotate(45deg)}}
.p{{border:1px solid {LINE};background:{PANEL};min-width:0;display:flex;flex-direction:column}}
.ph{{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:4px 10px;min-height:38px;padding:4px 12px;border-bottom:1px solid {LINE};font-size:12px;color:{MUT}}} .ph h3{{margin:0;font-size:13px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:{TXT}}}
.t{{width:100%;border-collapse:separate;border-spacing:0;font-size:13px}} .t th{{font-size:12px;font-weight:500;letter-spacing:.04em;text-transform:uppercase;color:{MUT};text-align:left;padding:6px 8px;border-bottom:1px solid {DIM};white-space:nowrap;background:{PANEL}}}
.t td,.t .rh{{padding:5px 8px;border-bottom:1px solid {ROW};white-space:nowrap}} .t .rh{{text-align:left;font-size:13px;font-weight:500;color:{TXT};text-transform:none;letter-spacing:0}} .t tbody tr:last-child>*{{border-bottom:none}}
.st thead th{{position:sticky;top:0;z-index:1}} .st thead th[aria-sort]{{color:{BRASS}}} .sb{{all:unset;box-sizing:border-box;display:inline-flex;align-items:center;gap:4px;min-height:40px;cursor:pointer;color:inherit;font:inherit;text-transform:inherit;letter-spacing:inherit}}
.ck{{min-height:44px;padding:0 12px;border:1px solid {LINE};background:transparent;color:{TXT};font:500 13px Geist,sans-serif}} .ck[aria-pressed=true]{{background:{BRASS};border-color:{BRASS};color:{PG}}}
.nl{{display:flex;align-items:center;min-height:44px;padding:0 10px;color:{TXT};text-decoration:none;font-size:14px}} .nl[aria-current]{{color:{BRASS};box-shadow:inset 0 -2px 0 {BRASS}}}
.tag{{display:inline-block;margin-left:6px;padding:1px 6px;border:1px solid {DIM};font-size:12px;font-weight:400;color:{MUT}}} .sr{{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}}
@container pg (max-width:639px){{.rt thead{{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}} .rt,.rt tbody{{display:block}} .rt tr{{display:flex;flex-wrap:wrap;align-items:center;gap:4px 12px;padding:8px 12px;border-bottom:1px solid {ROW}}} .rt tr::after{{content:"";order:1;flex-basis:100%}} }}
@container pg (max-width:639px){{.rt td,.rt th{{display:block;padding:0 !important;border:none !important}} .rt .rh{{flex:1 1 0;min-width:0}} .rt .x{{order:2;font-size:12px;color:{MUT}}} .rt .x::before{{content:attr(data-l) " ";font-family:Geist,sans-serif}} .rt .x .bar,.rt .hm{{display:none}} .wide{{overflow:visible !important}} .wide>table{{min-width:0 !important}} }}
</style>'''


def nav(cur):
    links = ''.join(f'<a class="nl" href="{h}"' + (' aria-current="page"' if n == cur else '') + f'>{n}</a>' for n, h in NAV)
    return f'''<header style="border-bottom: 1px solid {DIM}; background: {PANEL}">
<div style="max-width: 1400px; margin: 0 auto; padding: 0 20px; display: flex; flex-wrap: wrap; align-items: center; gap: 4px 20px">
<a href="Main.dc.html" class="d" style="display: flex; align-items: center; min-height: 48px; font-size: 24px; color: {BRASS}; text-decoration: none">Deadlock Stats</a>
<nav aria-label="Primary" style="display: flex; flex-wrap: wrap">{links}</nav>
<form role="search" style="display: flex; align-items: center; flex: 0 1 340px; margin-left: auto; border: 1px solid {DIM}; background: {PG}">
<label for="q-{slug(cur)}" class="sr">Search players</label>
<input id="q-{slug(cur)}" type="search" placeholder="Player name or account ID" style="flex: 1; min-width: 0; height: 42px; padding: 0 10px; border: none; background: transparent; color: {TXT}; font: 13px Geist, sans-serif">
<button type="submit" style="height: 42px; padding: 0 14px; border: none; background: {BRASS}; color: {PG}; font: 600 13px Geist, sans-serif">Search</button>
</form>
<span style="font-size: 12px; color: {MUT}">Patch <span class="m" style="color: {TXT}">{PATCH['day']}</span></span>
</div>
</header>'''


FOOT = f'''<footer style="border-top: 1px solid {DIM}; margin-top: 24px">
<div style="max-width: 1400px; margin: 0 auto; padding: 14px 20px 20px; display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px; font-size: 12px; color: {MUT}">
<p style="margin: 0">Not affiliated with Valve. Data: <a href="https://deadlock-api.com">deadlock-api.com</a></p>
<p class="m" style="margin: 0">snapshot Dec 12, 2026</p>
</div>
</footer>'''


def root(inner, h, cur):
    return f'''<div style="container: pg / inline-size; min-height: {h}px; background: {PG}; color: {TXT}; font-family: Geist, system-ui, sans-serif; font-size: 14px; line-height: 1.4">
{nav(cur)}
<main style="max-width: 1400px; margin: 0 auto; padding: 20px 20px 0; display: flex; flex-direction: column; gap: 20px">
{inner}
</main>
{FOOT}
</div>'''


def img(key, size, alt=''):
    return f'<img src="{U[key]}" alt="{esc(alt)}" width="{size}" height="{size}" style="width: {size}px; height: {size}px; flex: none; object-fit: contain">'


def hicon(name, size=22, alt=''):
    return img('h_' + slug(name), size, alt)


def iicon(name, size=22):
    return img('i_' + slug(name), size)


def who(name, size=22):
    return f'<span style="display: flex; align-items: center; gap: 8px">{hicon(name, size)}{esc(name)}</span>'


def dbar(wr, scale=10, w=44):
    """Diverging bar from 50%: solid brass above, outline below; full half = 10 points."""
    half, delta = w // 2, (wr - .5) * 100
    L = max(1, round(min(abs(delta) / scale, 1) * half))
    if delta >= 0:
        return f'<span aria-hidden="true" class="bar" style="display: inline-flex; width: {w}px; height: 8px; vertical-align: middle"><span style="width: {half}px; border-right: 1px solid {MUT}"></span><span style="width: {L}px; background: {BRASS}"></span></span>'
    return f'<span aria-hidden="true" class="bar" style="display: inline-flex; width: {w}px; height: 8px; vertical-align: middle"><span style="width: {half}px; display: flex; justify-content: flex-end; border-right: 1px solid {MUT}"><span style="width: {L}px; box-sizing: border-box; border: 1px solid {MUT}"></span></span></span>'


def hbar(frac, w=40):
    return f'<span aria-hidden="true" class="bar" style="display: inline-block; width: {max(1, round(frac * w))}px; height: 8px; background: {BAR}; vertical-align: middle"></span>'


def withbar(txt, bar):
    return f'<span style="display: inline-flex; align-items: center; gap: 6px">{txt}{bar}</span>'


def delta(wr):
    d = (wr - .5) * 100
    return f'<span class="m" style="color: {VER if d >= 0 else MUT}">{"+" if d >= 0 else "−"}{abs(d):.1f}</span>'


def wl(won, size=24):
    """A's diamond (filled = win, outline = loss) with C's letter and screen-reader text."""
    dia = f'background: {BRASS}' if won else f'border: 1px solid {MUT}'
    return (f'<span style="position: relative; display: inline-grid; place-items: center; width: {size}px; height: {size}px; flex: none">'
            f'<span aria-hidden="true" style="position: absolute; inset: 4px; box-sizing: border-box; transform: rotate(45deg); {dia}"></span>'
            f'<span aria-hidden="true" class="m" style="position: relative; font-size: 12px; font-weight: 600; color: {PG if won else TXT}">{"W" if won else "L"}</span>'
            f'<span class="sr">{"Win" if won else "Loss"}</span></span>')


def kpi(label, value, sub=''):
    s = f'<span style="font-size: 12px; color: {MUT}">{sub}</span>' if sub else ''
    return f'<div style="display: flex; flex-direction: column; gap: 2px; padding: 10px 14px; border-left: 1px solid {LINE}; min-width: 0"><span style="font-size: 12px; letter-spacing: .06em; text-transform: uppercase; color: {MUT}">{label}</span><span class="m" style="font-size: 20px; font-weight: 500; white-space: nowrap">{value}</span>{s}</div>'


def strip(kpis, extra=''):
    return f'<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); {extra}">{"".join(kpis)}</div>'


def sb(label, sort=None):
    """Sortable column header: a <button> inside <th>, aria-sort only on the active column."""
    arrow = '<path d="M2 4l4 4 4-4"/>' if sort else '<path d="M3 5l3-3 3 3M3 7l3 3 3-3"/>'
    return f'<button type="button" class="sb">{label}<svg aria-hidden="true" width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.5">{arrow}</svg></button>'


def callouts(cards, note):
    """B's one element: a row of data-derived callouts. card = (label, metric, heroes, value, sample)."""
    out = ''
    for label, metric, heroes, value, sample in cards:
        icons = ''.join(hicon(h, 32) for h in heroes if 'h_' + slug(h) in U)
        names = ' and '.join(heroes)
        tie = '<span class="tag">Tie</span>' if len(heroes) > 1 else ''
        out += (f'<li style="display: flex; flex-direction: column; gap: 6px; padding: 12px 14px; background: {PANEL}; min-width: 0">'
                f'<span style="font-size: 12px; letter-spacing: .06em; text-transform: uppercase; color: {BRASS}">{label}</span>'
                f'<span style="display: flex; align-items: center; gap: 10px">{icons}<b style="font-size: 15px; font-weight: 600">{esc(names)}</b>{tie}</span>'
                f'<span style="display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 8px"><span class="m" style="font-size: 20px">{value}</span><span style="font-size: 12px; color: {MUT}">{metric}</span></span>'
                f'<span class="m" style="font-size: 12px; color: {MUT}">{sample}</span></li>')
    return f'''<section aria-label="Callouts" style="display: flex; flex-direction: column; gap: 6px">
<ul style="list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 1px; background: {LINE}; border: 1px solid {LINE}">{out}</ul>
<p style="margin: 0; font-size: 12px; color: {MUT}">{note}</p>
</section>'''


def sec(id_, title, inner, aside=''):
    a = f'<span style="font-size: 12px; color: {MUT}">{aside}</span>' if aside else ''
    return f'<section aria-labelledby="{id_}" style="display: flex; flex-direction: column; gap: 10px; min-width: 0"><div style="display: flex; flex-direction: column; gap: 4px"><h2 id="{id_}" class="sh">{title}</h2>{a}</div>{inner}</section>'


# ------------------------------------------------------------------ HOME
def home_callouts():
    pool = [h for h in TIER if h['matches'] >= MIN_HERO]
    lead, pick, low = top(pool, 'win_rate'), top(pool, 'pick_rate'), top(pool, 'win_rate', high=False)
    rare = sorted(pool, key=lambda h: h['pick_rate'])[:10]
    sleeper = top(rare, 'win_rate')
    c = lambda hs, k, nd=2: (pct(hs[0][k], nd), ', '.join(f'{num(h["matches"])} matches' for h in hs))
    cards = [('Patch leader', 'win rate, highest of 44', [h['name'] for h in lead], *c(lead, 'win_rate')),
             ('Most picked', 'pick rate, highest of 44', [h['name'] for h in pick], *c(pick, 'pick_rate')),
             ('Sleeper pick', 'win rate, best of the 10 least-picked', [h['name'] for h in sleeper], *c(sleeper, 'win_rate')),
             ('Long odds', 'win rate, lowest of 44', [h['name'] for h in low], *c(low, 'win_rate'))]
    return callouts(cards, f'Every hero has at least {num(MIN_HERO)} matches this patch, the minimum for a callout. Ties at two decimals are shown as ties; the list then runs by more matches.')


def home():
    H = 2220
    maxp = max(h['pick_rate'] for h in TIER)
    rows = ''
    for h in TIER:
        nm = f'<a href="Hero.dc.html" style="color: {BRASS}">{esc(h["name"])}</a>' if h['name'] == 'Mo & Krill' else esc(h['name'])
        rows += (f'<tr><td class="n" style="color: {MUT}">{h["rank"]}</td>'
                 f'<th scope="row" class="rh"><span style="display: flex; align-items: center; gap: 8px">{hicon(h["name"])}{nm}</span></th>'
                 f'<td class="m" style="text-align: center; font-weight: 600; color: {BRASS if h["tier"] in "SA" else TXT}"><span class="sr">Tier </span>{h["tier"]}</td>'
                 f'<td class="n">{withbar(pct(h["win_rate"], 2), dbar(h["win_rate"]))}</td>'
                 f'<td class="n x" data-l="Matches">{short(h["matches"])}</td>'
                 f'<td class="n x" data-l="Pick">{withbar(pct(h["pick_rate"], 1), hbar(h["pick_rate"] / maxp, 36))}</td>'
                 f'<td class="n x" data-l="KDA">{h["kda"]:.2f}</td>'
                 f'<td class="n x hm">{num(h["avg_net_worth"])}</td></tr>')
    tier = f'''<div class="p">
<div class="ph"><h3>All 44 heroes</h3><span>Tier by win rate: S 54%+, A 52%+, B 50%+, C 48%+, D below. Bar: points from 50%, full at ±10, solid above, outline below.</span></div>
<table class="t st rt"><caption class="sr">Hero tier list, sorted by win rate, highest first</caption><thead><tr>
<th scope="col" class="n" style="width: 5%">#</th><th scope="col" style="width: 25%">{sb('Hero')}</th><th scope="col" style="width: 6%; text-align: center">{sb('Tier')}</th>
<th scope="col" class="n" style="width: 18%" aria-sort="descending">{sb('Win rate', True)}</th><th scope="col" class="n" style="width: 11%">{sb('Matches')}</th>
<th scope="col" class="n" style="width: 15%">{sb('Pick rate')}</th><th scope="col" class="n" style="width: 9%">{sb('KDA')}</th><th scope="col" class="n" style="width: 11%">{sb('Avg souls')}</th>
</tr></thead><tbody>{rows}</tbody></table></div>'''
    lead = ''.join(f'<tr><td class="n" style="color: {BRASS if l["rank"] <= 3 else MUT}">{l["rank"]}</td><th scope="row" class="rh">{esc(l["name"])}</th>'
                   f'<td><span style="display: flex; gap: 4px">{"".join(hicon(n, 24, n) for n in l["top_heroes"]) or f"<span style=\"color: {MUT}\">none listed</span>"}</span></td></tr>' for l in LEAD)
    pts = ''.join(f'<tr><th scope="row" class="rh"><a href="{p["link"]}">{esc(p["title"])}</a></th><td class="n">{p["day"]}</td></tr>' for p in PATCHES)
    gl = GLOBAL
    med = sorted(h['win_rate'] for h in TIER)
    med = (med[21] + med[22]) / 2
    days = (dt.date(2026, 12, 12) - dt.datetime.strptime(PATCH['title'][:10], '%m-%d-%Y').date()).days
    k2 = lambda label, value, sub: (f'<div style="display: flex; flex-direction: column; gap: 2px; min-width: 0"><span style="font-size: 12px; letter-spacing: .06em; text-transform: uppercase; color: {MUT}">{label}</span>'
                                    f'<span class="m" style="font-size: 20px; font-weight: 500; white-space: nowrap">{value}</span><span style="font-size: 12px; color: {MUT}">{sub}</span></div>')
    patch = f'''<section aria-labelledby="pc-h" class="fr" style="flex: 1 1 300px; padding: 20px 22px; display: flex; flex-direction: column; gap: 14px">
<div style="display: flex; flex-direction: column; gap: 4px">
<span style="font-size: 12px; letter-spacing: .08em; text-transform: uppercase; color: {MUT}">Current patch · day {days}</span>
<h2 id="pc-h" class="d" style="margin: 0; font-size: 32px; line-height: 1.1; color: {BRASS}">{PATCH['day']}</h2>
<p style="margin: 0; font-size: 13px; color: {MUT}">Update {esc(PATCH['title'])}. All stats on this site cover this patch.</p>
</div>
<div style="display: grid; grid-template-columns: 1fr 1fr; gap: 14px 16px; padding-top: 14px; border-top: 1px solid {DIM}">
{k2('Hero matches', short(gl['total_hero_matches']), 'this patch')}{k2('Median win', pct(med, 2), 'of 44 heroes')}
{k2('52%+ win', len(TIERS['S']) + len(TIERS['A']), 'heroes, tiers S and A')}{k2('Below 48%', len(TIERS['D']), 'heroes, tier D')}
</div>
<a href="{PATCH['link']}" style="display: inline-flex; align-items: center; min-height: 44px; font-weight: 500">Read the patch notes</a>
</section>'''

    def board(id_, title, sub, heroes, val, bar):
        rows = ''.join(f'<li style="display: grid; grid-template-columns: 18px 28px 1fr auto; align-items: center; gap: 10px; min-height: 44px; padding: 4px 14px; border-top: 1px solid {ROW}">'
                       f'<span class="m" style="font-size: 12px; color: {BRASS if n == 1 else MUT}">{n}</span>{hicon(h["name"], 28)}'
                       f'<span style="display: flex; flex-direction: column; min-width: 0"><span style="font-weight: 500; overflow: hidden; text-overflow: ellipsis; white-space: nowrap">{esc(h["name"])}</span>'
                       f'<span class="m" style="font-size: 12px; color: {MUT}">{short(h["matches"])} matches</span></span>'
                       f'{withbar(f"<span class=m>{val(h)}</span>", bar(h))}</li>' for n, h in enumerate(heroes, 1))
        return (f'<section aria-labelledby="{id_}" class="p" style="flex: 1 1 260px"><div class="ph"><h3 id="{id_}">{title}</h3><span>{sub}</span></div>'
                f'<ol style="list-style: none; margin: 0; padding: 0">{rows}</ol></section>')

    maxp = max(h['pick_rate'] for h in TIER)
    wr5 = sorted(TIER, key=lambda h: (-h['win_rate'], -h['matches']))[:5]
    pk5 = sorted(TIER, key=lambda h: (-h['pick_rate'], -h['matches']))[:5]
    rare = sorted(TIER, key=lambda h: h['pick_rate'])[:10]
    sleeper = top(rare, 'win_rate')[0]
    low = top(TIER, 'win_rate', high=False)[0]

    def spot(label, h, metric):
        return (f'<div style="display: flex; flex-direction: column; gap: 6px; padding: 12px 14px; border-top: 1px solid {ROW}">'
                f'<span style="font-size: 12px; letter-spacing: .06em; text-transform: uppercase; color: {BRASS}">{label}</span>'
                f'<span style="display: flex; align-items: center; gap: 10px">{hicon(h["name"], 32)}<b style="font-size: 15px; font-weight: 600">{esc(h["name"])}</b></span>'
                f'<span style="display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 8px"><span class="m" style="font-size: 20px">{pct(h["win_rate"], 2)}</span><span style="font-size: 12px; color: {MUT}">{metric}</span></span>'
                f'<span class="m" style="font-size: 12px; color: {MUT}">{num(h["matches"])} matches</span></div>')
    spots = (f'<section aria-labelledby="sp-h" class="p" style="flex: 1 1 240px"><div class="ph"><h3 id="sp-h">Worth a look</h3></div>'
             f'{spot("Sleeper pick", sleeper, "win rate, best of the 10 least-picked")}{spot("Long odds", low, "win rate, lowest of 44")}</section>')
    band = (f'<div style="display: flex; flex-wrap: wrap; gap: 20px; align-items: flex-start">{patch}'
            f'{board("wl-h", "Win-rate leaders", "top 5 of 44", wr5, lambda h: pct(h["win_rate"], 2), lambda h: dbar(h["win_rate"]))}'
            f'{board("mp-h", "Most picked", "share of matches", pk5, lambda h: pct(h["pick_rate"], 1), lambda h: hbar(h["pick_rate"] / maxp, 36))}'
            f'{spots}</div>')
    inner = f'''<h1 class="sr">Deadlock hero tier list and stats</h1>
{band}
<p style="margin: -8px 0 0; font-size: 12px; color: {MUT}">Every hero has at least {num(MIN_HERO)} matches this patch. Ties at two decimals run by more matches.</p>
<div style="display: flex; flex-wrap: wrap; gap: 20px; align-items: flex-start">
<div style="flex: 999 1 820px; min-width: 0">{sec('tl-h', 'Hero tier list', tier, 'Sort with the column headers.')}</div>
<div style="flex: 1 1 320px; min-width: 0; display: flex; flex-direction: column; gap: 20px">
{sec('lb-h', 'Leaderboard', f'<div id="leaderboard" class="p"><div class="ph"><h3>Europe, top 10</h3><a href="Main.dc.html#leaderboard" style="display: inline-flex; align-items: center; min-height: 36px">Full board</a></div><table class="t"><thead><tr><th scope="col" class="n" style="width: 12%">#</th><th scope="col" style="width: 40%">Player</th><th scope="col" style="width: 48%">Top heroes</th></tr></thead><tbody>{lead}</tbody></table></div>')}
{sec('pt-h', 'Patches', f'<div class="p"><table class="t"><thead><tr><th scope="col" style="width: 55%">Update</th><th scope="col" class="n" style="width: 45%">Date</th></tr></thead><tbody>{pts}</tbody></table></div>', 'Dated by the update title.')}
</div>
</div>'''
    return inner, H


# ------------------------------------------------------------------ HERO
def hero_head(cur_tab):
    s = MKS
    tabs = ''.join(f'<a class="nl" href="{h}"' + (' aria-current="page"' if n == cur_tab else '') + f'>{n}</a>' for n, h in [('Overview', 'Hero.dc.html'), ('Items &amp; builds', 'Items.dc.html')])
    k = strip([kpi('Win rate', pct(s['win_rate'], 2), f'{delta(s["win_rate"])} pts vs 50%'), kpi('Matches', num(s['matches'])), kpi('Pick rate', pct(s['pick_rate'], 2)),
               kpi('KDA', f"{s['kda']:.2f}"), kpi('Avg souls', num(s['avg_net_worth']))], 'flex: 999 1 700px')
    return f'''<section aria-labelledby="h1" class="fr" style="padding: 8px 8px 0">
<div style="display: flex; flex-wrap: wrap; align-items: center">
<div style="display: flex; align-items: center; gap: 16px; padding: 12px 16px; flex: 1 1 340px">
<span style="display: grid; place-items: center; width: 72px; height: 72px; border: 1px solid {BRASS}; outline: 1px solid {DIM}; outline-offset: 3px; flex: none">{hicon('Mo & Krill', 60)}</span>
<div style="display: flex; flex-direction: column; gap: 4px"><h1 id="h1" class="d" style="margin: 0; font-size: 36px; line-height: 1.1; color: {BRASS}">Mo &amp; Krill</h1>
<span style="font-size: 13px; color: {MUT}">Tier <b class="m" style="color: {TXT}">C</b>, #<span class="m" style="color: {TXT}">{MK_RANK}</span> of 44 by win rate</span></div>
</div>{k}
</div>
<nav aria-label="Hero sections" style="display: flex; border-top: 1px solid {LINE}; margin-top: 6px; padding: 0 8px">{tabs}</nav>
</section>'''


def matchup(lst, key, cap, col):
    shown = ok(lst)
    gone = [h['name'] for h in lst if h['matches'] < MIN_PAIR]
    r = ''.join(f'<tr><th scope="row" class="rh">{who(h["name"])}</th><td class="n">{withbar(pct(h[key], 2), dbar(h[key]))}</td>'
                f'<td class="n x" data-l="Matches">{num(h["matches"])}</td><td class="n x" data-l="vs 50%">{delta(h[key])}</td></tr>' for h in shown)
    foot = f'<p style="margin: 0; padding: 8px 12px; border-top: 1px solid {LINE}; font-size: 12px; color: {MUT}">Hidden, under {num(MIN_PAIR)} matches: {esc(", ".join(gone))}</p>' if gone else ''
    return (f'<div class="p"><div class="ph"><h3>{cap}</h3><span>{col}</span></div><table class="t rt"><caption class="sr">{cap}</caption><thead><tr>'
            f'<th scope="col" style="width: 38%">Hero</th><th scope="col" class="n" style="width: 30%">{col}</th><th scope="col" class="n" style="width: 18%">Matches</th><th scope="col" class="n" style="width: 14%">vs 50%</th>'
            f'</tr></thead><tbody>{r}</tbody></table>{foot}</div>')


def hero():
    H = 1400
    ch, fm, sy = ok(MK['counters_hard']), ok(MK['favorable_matchups']), ok(MK['best_synergies'])
    hc, ep, ks = top(ch, 'mk_win_rate', high=False), top(fm, 'mk_win_rate'), top(sy, 'win_rate')
    cards = [('Hard counter', 'Mo &amp; Krill win rate against', [h['name'] for h in hc], pct(hc[0]['mk_win_rate'], 2), f'{num(hc[0]["matches"])} matches'),
             ('Easy prey', 'Mo &amp; Krill win rate against', [h['name'] for h in ep], pct(ep[0]['mk_win_rate'], 2), f'{num(ep[0]["matches"])} matches'),
             ('Kindred spirit', 'win rate on the same team', [h['name'] for h in ks], pct(ks[0]['win_rate'], 2), f'{num(ks[0]["matches"])} matches'),
             ('Most played route', 'win rate, ability order', ['Route 1'], pct(ROUTE['win_rate'], 2), f'{num(ROUTE["matches"])} matches')]
    co = callouts(cards, f'Picked from matchups and routes with at least {num(MIN_PAIR)} matches. Ties at two decimals are shown as ties.')

    maxp = max(i['pick_rate'] for i in CORE)
    core = ''.join(f'<tr><th scope="row" class="rh"><span style="display: flex; align-items: center; gap: 8px">{iicon(i["name"])}{esc(i["name"])}</span></th>'
                   f'<td class="n">{withbar(pct(i["pick_rate"], 1), hbar(i["pick_rate"] / maxp))}</td><td class="n">{pct(i["win_rate"], 2)}</td>'
                   f'<td class="n x" data-l="Matches">{num(i["matches"])}</td><td class="n x" data-l="Cost">{num(i["cost"])}</td><td class="n x" data-l="Buy min">{i["avg_buy_min"]:.1f}</td></tr>' for i in CORE)
    core = (f'<div class="p"><div class="ph"><h3>Core items</h3><span>top 6 by pick rate</span></div><table class="t rt"><thead><tr>'
            f'<th scope="col" style="width: 32%">Item</th><th scope="col" class="n" style="width: 18%">Pick</th><th scope="col" class="n" style="width: 13%">Win rate</th>'
            f'<th scope="col" class="n" style="width: 15%">Matches</th><th scope="col" class="n" style="width: 10%">Cost</th><th scope="col" class="n" style="width: 12%">Buy min</th></tr></thead><tbody>{core}</tbody></table></div>')

    o = ROUTE['order']
    n = len(o)
    head = ''.join(f'<th scope="col" class="n" style="width: {round(74 / n, 2)}%; text-align: center !important; padding: 6px 0">{k + 1}</th>' for k in range(n))
    mat = ''
    for ab in ABIL:
        cnt, cells = 0, ''
        for a in o:
            if a['name'] == ab:
                cnt += 1
                cells += f'<td class="m" style="text-align: center; padding: 3px 1px"><span style="display: grid; place-items: center; height: 24px; background: {BRASS}; color: {PG}; font-weight: 600; font-size: 12px">{cnt}</span></td>'
            else:
                cells += f'<td style="padding: 3px 1px"><span aria-hidden="true" style="display: block; height: 24px; background: {PANEL2}"></span></td>'
        mat += f'<tr><th scope="row" class="rh"><span style="display: flex; align-items: center; gap: 8px"><img src="{U["ab_" + slug(ab)]}" alt="" width="22" height="22" style="width: 22px; height: 22px">{ab}</span></th>{cells}</tr>'
    abbr = lambda a: 'SB' if a == 'Sand Blast' else a[0]
    chips = ''.join(f'<button type="button" class="ck" aria-pressed="{"true" if r is ROUTE else "false"}">Route {k + 1}</button>' for k, r in enumerate(ROUTES))
    routes = ''.join(f'<tr><th scope="row" class="rh">Route {k + 1}{" <span class=\"tag\">default</span>" if r is ROUTE else ""}</th><td class="n">{pct(r["win_rate"], 2)}</td><td class="n">{num(r["matches"])}</td>'
                     f'<td class="n">{len(r["order"])}</td><td class="m" style="color: {MUT}">{" ".join(abbr(a["name"]) for a in r["order"])}</td></tr>' for k, r in enumerate(ROUTES))
    long_route = [k + 1 for k, r in enumerate(ROUTES) if len(r['order']) > min(len(x['order']) for x in ROUTES)]
    note = f' Route {", ".join(map(str, long_route))} lists 16 points, so it only counts matches long enough to reach them.' if long_route else ''
    ability = f'''<div class="p"><div class="ph"><h3>Ability order</h3><span>Route 1, the most played: <b class="m" style="color: {TXT}">{pct(ROUTE['win_rate'], 2)}</b> over <b class="m" style="color: {TXT}">{num(ROUTE['matches'])}</b> matches</span></div>
<div role="group" aria-label="Choose a route" style="display: flex; flex-wrap: wrap; gap: 6px; padding: 8px 12px; border-bottom: 1px solid {LINE}">{chips}</div>
<div class="wide" style="overflow-x: auto"><table class="t" style="min-width: 560px"><caption class="sr">Route 1 point order; numbers count points put into each ability.</caption><thead><tr><th scope="col" style="width: 26%">Ability</th>{head}</tr></thead><tbody>{mat}</tbody></table></div>
<div style="border-top: 1px solid {LINE}; overflow-x: auto"><table class="t"><caption class="sr">Routes sorted by matches</caption><thead><tr><th scope="col" style="width: 26%">Route</th><th scope="col" class="n" style="width: 14%">Win rate</th><th scope="col" class="n" style="width: 15%">Matches</th><th scope="col" class="n" style="width: 9%">Points</th><th scope="col" style="width: 36%">Order</th></tr></thead><tbody>{routes}</tbody></table></div>
<p style="margin: 0; padding: 8px 12px; border-top: 1px solid {LINE}; font-size: 12px; color: {MUT}">Order key: S Scorn, SB Sand Blast, B Burrow, C Combo. Sorted by matches. Routes under {num(MIN_PAIR)} matches are hidden.{note}</p></div>'''

    inner = f'''{hero_head('Overview')}
{co}
<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(600px, 100%), 1fr)); gap: 20px; align-items: start">
{sec('core-h', 'Core items', core)}
{sec('ab-h', 'Ability order', ability)}
</div>
{sec('mu-h', 'Matchups', f'<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(400px, 100%), 1fr)); gap: 20px; align-items: start">{matchup(MK["counters_hard"], "mk_win_rate", "Hard counters", "M&amp;K win rate")}{matchup(MK["favorable_matchups"], "mk_win_rate", "Favorable matchups", "M&amp;K win rate")}{matchup(MK["best_synergies"], "win_rate", "Best synergies", "Duo win rate")}</div>', f'Minimum {num(MIN_PAIR)} matches per pairing.')}'''
    return inner, H


# ------------------------------------------------------------------ ITEMS
def items():
    H = 1880
    maxp = SHOWN[0]['pick_rate']
    rows = ''
    for i in SHOWN:
        sit = '<span class="tag">situational</span>' if i['pick_rate'] < CORE_PICK else ''
        pos = round(min(i['avg_buy_min'] / 40, 1) * 60)
        rows += (f'<tr><th scope="row" class="rh"><span style="display: flex; align-items: center; gap: 8px">{iicon(i["name"])}<span>{esc(i["name"])}{sit}</span></span></th>'
                 f'<td class="n">{withbar(pct(i["win_rate"], 2), dbar(i["win_rate"]))}</td>'
                 f'<td class="n x" data-l="Matches">{num(i["matches"])}</td>'
                 f'<td class="n x" data-l="Pick">{withbar(pct(i["pick_rate"], 1), hbar(i["pick_rate"] / maxp))}</td>'
                 f'<td class="x" data-l="Slot" style="color: {MUT}">{i["slot"]}</td><td class="n x hm">{i["tier"]}</td><td class="n x hm">{num(i["cost"])}</td>'
                 f'<td class="n x" data-l="Buy min"><span style="display: inline-flex; align-items: center; gap: 6px">{i["avg_buy_min"]:.1f}<span aria-hidden="true" class="bar" style="position: relative; width: 60px; height: 8px; border-bottom: 1px solid {LINE}"><span style="position: absolute; left: {pos}px; top: 0; width: 2px; height: 8px; background: {TXT}"></span></span></span></td></tr>')
    table = f'''<div class="p"><div class="ph"><h3>Item stats</h3><span>{len(SHOWN)} items at {pct(MIN_PICK, 0)}+ pick rate, by pick rate</span></div>
<div class="wide" style="overflow-x: auto"><table class="t st rt" style="min-width: 860px"><caption class="sr">Mo and Krill item stats</caption><thead><tr>
<th scope="col" style="width: 27%">{sb('Item')}</th><th scope="col" class="n" style="width: 15%">{sb('Win rate')}</th><th scope="col" class="n" style="width: 11%">{sb('Matches')}</th>
<th scope="col" class="n" style="width: 15%" aria-sort="descending">{sb('Pick', True)}</th><th scope="col" style="width: 8%">Slot</th><th scope="col" class="n" style="width: 4%">T</th><th scope="col" class="n" style="width: 7%">{sb('Cost')}</th><th scope="col" class="n" style="width: 13%">{sb('Buy min')}</th>
</tr></thead><tbody>{rows}</tbody></table></div></div>'''

    def mini(lst, cap):
        r = ''.join(f'<tr><th scope="row" class="rh" style="white-space: normal"><span style="display: flex; align-items: center; gap: 8px">{iicon(i["name"])}{esc(i["name"])}</span></th><td class="n">{pct(i["win_rate"], 2)}</td>'
                    f'<td class="n">{num(i["matches"])}</td><td class="n">{pct(i["pick_rate"], 1)}</td></tr>' for i in lst)
        return f'<table class="t"><caption class="sr">{cap}</caption><thead><tr><th scope="col" style="width: 46%">Item</th><th scope="col" class="n" style="width: 18%">Win rate</th><th scope="col" class="n" style="width: 20%">Matches</th><th scope="col" class="n" style="width: 16%">Pick</th></tr></thead><tbody>{r}</tbody></table>'
    rail = f'''<div class="p"><div class="ph"><h3>Win rate leaders</h3><span>pick rate {pct(CORE_PICK, 0)}+</span></div>{mini(LEADERS, 'Highest win rate among items picked in at least 20 percent of matches')}</div>
<div class="p"><div class="ph"><h3>Situational, smaller sample</h3><span>pick rate {pct(MIN_PICK, 0)} to {pct(CORE_PICK, 0)}</span></div>{mini(SITUATIONAL, 'Situational items')}
<p style="margin: 0; padding: 8px 12px; border-top: 1px solid {LINE}; font-size: 12px; color: {MUT}">Bought late or in special cases, so the win rate leans on fewer, often already-winning, matches. Not a core recommendation.</p></div>
<p style="margin: 0; font-size: 12px; color: {MUT}">Hidden, under {pct(MIN_PICK, 0)} pick rate: {esc(", ".join(i["name"] for i in HIDDEN))}.</p>'''

    maxf = BUILDS[0]['favorites']
    builds = ''
    for b in BUILDS:
        lang = ' lang="ru"' if any('Ѐ' <= c <= 'ӿ' for c in b['name']) else ''
        builds += (f'<tr><th scope="row" class="rh"{lang} style="white-space: normal">{esc(b["name"])}</th><td class="n">{withbar(num(b["favorites"]), hbar(b["favorites"] / maxf, 60))}</td>'
                   f'<td class="x" data-l="Sections"{lang} style="color: {MUT}; white-space: normal">{esc(", ".join(b["cats"]))}</td><td class="n x" data-l="Items">{b["items"]}</td>'
                   f'<td class="n x hm">v{b["version"]}</td><td class="n x" data-l="Updated">{b["updated"]}</td><td class="x hm"><a href="Items.dc.html#builds" style="display: inline-flex; align-items: center; min-height: 32px">Open</a></td></tr>')
    btable = f'''<div id="builds" class="p"><div class="wide" style="overflow-x: auto"><table class="t rt" style="min-width: 900px"><caption class="sr">Community builds by favorites</caption><thead><tr>
<th scope="col" style="width: 27%">Build</th><th scope="col" class="n" style="width: 15%">Favorites</th><th scope="col" style="width: 28%">Sections</th><th scope="col" class="n" style="width: 6%">Items</th><th scope="col" class="n" style="width: 6%">Ver</th><th scope="col" class="n" style="width: 12%">Updated</th><th scope="col" style="width: 6%">Link</th>
</tr></thead><tbody>{builds}</tbody></table></div></div>'''

    slot = ''.join(f'<button type="button" class="ck" aria-pressed="{"true" if k == 0 else "false"}">{s}</button>' for k, s in enumerate(['All', 'Weapon', 'Vitality', 'Spirit']))
    tier = ''.join(f'<button type="button" class="ck" aria-pressed="{"true" if k == 0 else "false"}">{s}</button>' for k, s in enumerate(['All', '1', '2', '3', '4']))
    bar = f'''<div role="toolbar" aria-label="Item filters" class="p" style="flex-direction: row; flex-wrap: wrap; align-items: center; gap: 8px; padding: 8px 12px">
<span style="font-size: 12px; color: {MUT}">Slot</span>{slot}<span style="width: 8px"></span><span style="font-size: 12px; color: {MUT}">Tier</span>{tier}
<label for="minp" style="margin-left: auto; font-size: 12px; color: {MUT}">Min pick rate</label><select id="minp" style="height: 44px; padding: 0 10px; background: {PG}; color: {TXT}; border: 1px solid {LINE}; font: 13px Geist, sans-serif"><option>5%</option><option>10%</option><option>20%</option></select>
</div>'''
    inner = f'''{hero_head('Items &amp; builds')}
{bar}
<div style="display: flex; flex-wrap: wrap; gap: 20px; align-items: flex-start">
<div style="flex: 999 1 860px; min-width: 0">{sec('it-h', 'Items', table, f'Items under {pct(MIN_PICK, 0)} pick rate are hidden. 5 to 20% pick is marked situational.')}</div>
<div style="flex: 1 1 360px; min-width: 0">{sec('bw-h', 'Best by win rate', rail)}</div>
</div>
{sec('cb-h', 'Community builds', btable, 'By favorites. Section names shown, since build tags are unlabelled ids.')}'''
    return inner, H


# ------------------------------------------------------------------ PLAYER
def player():
    H = 1260
    maxnw = max(m['net_worth'] for m in MATCHES)
    rows = ''
    for m in MATCHES:
        rn, rs, ri = rank_of(m['badge'])
        rows += (f'<tr><td class="x" data-l="" style="color: {MUT}"><span class="m">{m["date"]}</span><span class="m hm"> {m["time"]}</span></td><td>{wl(m["won"])}</td>'
                 f'<th scope="row" class="rh">{who(m["hero"]["name"])}</th>'
                 f'<td class="n">{m["player_kills"]} / {m["player_deaths"]} / {m["player_assists"]}</td><td class="n x" data-l="KDA">{m["kda"]:.2f}</td>'
                 f'<td class="n x" data-l="Souls">{withbar(num(m["net_worth"]), hbar(m["net_worth"] / maxnw, 44))}</td>'
                 f'<td class="n x hm">{m["last_hits"]}</td><td class="n x hm">{m["hero_level"]}</td><td class="n x" data-l="Dur">{m["dur"]}</td>'
                 f'<td class="x hm"><span style="display: flex; align-items: center; gap: 6px"><img src="{ri}" alt="" width="22" height="22" style="width: 22px; height: 22px">{rn} {rs}</span></td></tr>')
    form = ''.join(f'<li>{wl(m["won"])}</li>' for m in reversed(MATCHES))
    table = f'''<div class="p"><div class="ph"><h3>Last 20 matches</h3><span>newest first, times UTC</span></div>
<div style="display: flex; align-items: center; gap: 10px; flex-wrap: wrap; padding: 8px 12px; border-bottom: 1px solid {LINE}"><span style="font-size: 12px; color: {MUT}">Form, oldest to newest</span><ol aria-label="Results, oldest to newest" style="list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; gap: 2px">{form}</ol></div>
<div class="wide" style="overflow-x: auto"><table class="t rt" style="min-width: 880px"><caption class="sr">Last 20 matches</caption><thead><tr>
<th scope="col" style="width: 12%">Date</th><th scope="col" style="width: 5%">Result</th><th scope="col" style="width: 15%">Hero</th><th scope="col" class="n" style="width: 11%">K / D / A</th><th scope="col" class="n" style="width: 7%">KDA</th>
<th scope="col" class="n" style="width: 14%">Souls</th><th scope="col" class="n" style="width: 5%">LH</th><th scope="col" class="n" style="width: 5%">Lvl</th><th scope="col" class="n" style="width: 7%">Dur</th><th scope="col" style="width: 19%">Rank</th>
</tr></thead><tbody>{rows}</tbody></table></div></div>'''
    hs = ''.join(f'<tr><th scope="row" class="rh">{who(h["name"])}</th><td class="n">{pct(h["wr"], 1)}</td><td class="n">{num(h["matches_played"])}</td><td class="n">{h["kda"]:.2f}</td></tr>' for h in HSTATS)
    mates = ''.join(f'<tr><th scope="row" class="rh">{esc(t["name"])}</th><td class="n">{pct(t["wr"], 1)}</td><td class="n">{t["matches"]}</td><td class="n">{t["wins"]}</td></tr>' for t in MATES)
    main_n = sum(1 for m in MATCHES if m['hero']['name'] == 'Yamato')
    k = strip([kpi('Last 20', f'{WINS}W {LOSSES}L', pct(WINS / 20, 0) + ' win rate'), kpi('KDA', f'{AVG_KDA:.2f}', f'{AVG_K:.1f} / {AVG_D:.1f} / {AVG_A:.1f}'),
               kpi('Avg souls', num(round(AVG_NW))), kpi('Win streak', STREAK, 'before last match'), kpi('Main', 'Yamato', f'{main_n} of 20 matches')], 'flex: 999 1 640px')
    head = f'''<section aria-labelledby="h1" class="p" style="flex-direction: row; flex-wrap: wrap; align-items: center">
<div style="display: flex; align-items: center; gap: 14px; padding: 14px 16px; flex: 1 1 340px">
<img src="{P_RIMG}" alt="Rank badge: {P_RNAME} {P_SUB}" width="72" height="72" style="width: 72px; height: 72px; object-fit: contain; flex: none">
<div style="display: flex; flex-direction: column; gap: 4px"><h1 id="h1" class="d" style="margin: 0; font-size: 32px; line-height: 1.1; color: {BRASS}">{esc(P['name'])}</h1>
<span style="font-size: 14px">{P_RNAME} <span class="m">{P_SUB}</span></span><span style="font-size: 12px; color: {MUT}">up from {F_RNAME} {F_SUB} over the last 20 matches</span></div>
</div>{k}
</section>'''
    inner = f'''{head}
<aside aria-label="Data coverage" style="display: flex; flex-wrap: wrap; gap: 6px 12px; align-items: baseline; padding: 10px 14px; border: 1px dashed {DIM}; font-size: 13px">
<b style="color: {BRASS}; font-size: 12px; letter-spacing: .08em">COVERAGE</b><span style="flex: 1 1 300px">Match history may be incomplete. deadlock-api.com records every match only for tracked accounts; others show what it happened to collect.</span>
</aside>
<div style="display: flex; flex-wrap: wrap; gap: 20px; align-items: flex-start">
<div style="flex: 999 1 880px; min-width: 0">{sec('m-h', 'Matches', table)}</div>
<div style="flex: 1 1 340px; min-width: 0; display: flex; flex-direction: column; gap: 20px">
{sec('hs-h', 'Heroes', f'<div class="p"><table class="t"><caption class="sr">Hero stats, all time</caption><thead><tr><th scope="col" style="width: 40%">Hero</th><th scope="col" class="n" style="width: 20%">Win rate</th><th scope="col" class="n" style="width: 22%">Matches</th><th scope="col" class="n" style="width: 18%">KDA</th></tr></thead><tbody>{hs}</tbody></table></div>', 'All time')}
{sec('tm-h', 'Teammates', f'<div class="p"><table class="t"><caption class="sr">Frequent teammates</caption><thead><tr><th scope="col" style="width: 40%">Player</th><th scope="col" class="n" style="width: 22%">Win rate</th><th scope="col" class="n" style="width: 20%">Matches</th><th scope="col" class="n" style="width: 18%">Wins</th></tr></thead><tbody>{mates}</tbody></table></div>', 'Most matches together')}
</div>
</div>'''
    return inner, H


SCREENS = {
    'Main.dc.html': (home, 'Home', 'Deadlock Stats: Home', 1440, None),
    'Hero.dc.html': (hero, 'Heroes', 'Deadlock Stats: Mo & Krill', 1440, None),
    'Items.dc.html': (items, 'Items', 'Deadlock Stats: Mo & Krill items and builds', 1440, None),
    'Player.dc.html': (player, 'Players', 'Deadlock Stats: Player profile', 1440, None),
    'MainPhone.dc.html': (home, 'Home', 'Deadlock Stats: Home, phone', 390, 5300),
    'PlayerPhone.dc.html': (player, 'Players', 'Deadlock Stats: Player profile, phone', 390, 2800),
}
TITLES = {'Main.dc.html': 'Home', 'Hero.dc.html': 'Hero: Mo & Krill', 'Items.dc.html': 'Hero items & builds: Mo & Krill', 'Player.dc.html': 'Player profile',
          'MainPhone.dc.html': 'Home (phone)', 'PlayerPhone.dc.html': 'Player profile (phone)'}


def build(name):
    fn, cur, title, w, ph = SCREENS[name]
    inner, h = fn()
    h = ph or h
    return page(title, HELMET, root(inner, h, cur), w, h), w, h


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    which = sys.argv[1]
    if which == 'index':
        boards, x = {}, 0
        for k in SCREENS:
            _, w, h = build(k)
            boards[k] = {'x': x, 'y': 0, 'w': w, 'h': h, 'title': TITLES[k], 'expand': 'fill', 'is_interactive': True}
            x += w + 80
        idx = {'v': 3, 'createdOnFiles': {'v': 1, 'at': '2026-12-12T21:00:00Z'}, 'title': 'Deadlock Stats — Terminal Deco (C + A)',
               'launch': {'view': 'canvas'}, 'pages': [], 'boards': boards, 'order': list(SCREENS),
               'notes': {'heading': {'x': 0, 'y': -320, 'text': 'Terminal Deco', 'kind': 'title1', 'maxW': x - 80},
                         'palette': {'x': x, 'y': 0, 'w': 380, 'fill': 'gray', 'size': 's',
                                     'text': 'Tokens: page #0C0D10, panel #14151A, panel 2 #1B1C22, line #2A2B31, rule #5E4E2E, text #EDE7D8, muted #A8A090.\nAccent: brass #CDAA62 only. Verdigris #5DB39B only for positive deltas.\nType: Limelight for wordmark, h1 and 24px+ section heads; Geist UI; Geist Mono tabular numbers. Min text 12px.\nSamples: callout heroes 100k+ matches; matchups, synergies, routes 10k+; items 5%+ pick, 5 to 20% marked situational, leaders need 20%+.\nBelow 640px (container query) table rows become two-line cards.'}},
               'designSystems': []}
        json.dump(idx, open(OUT + 'canvas.json', 'w'), ensure_ascii=False)
        print({k: (v['w'], v['h']) for k, v in boards.items()})
    else:
        html_, w, h = build(which)
        open(OUT + which, 'w').write(html_)
        print(which, w, h, len(html_))
