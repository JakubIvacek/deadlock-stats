"""Download every hero, item, ability and rank image canvas D shows (into the scratchpad)."""
import json, os, shutil, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import *
OUT = '/tmp/claude-1000/s/404402901355/scratchpad/imgD'
OLD = '/tmp/claude-1000/s/404402901355/scratchpad/img'
jobs = {}
for h in TIER:
    jobs['h_' + slug(h['name'])] = h['icon']
for o in ORDERS:
    for a in o['order']:
        jobs['ab_' + slug(a['name'])] = a['image']
for b in sorted(set(m['badge'] for m in MATCHES) | {P['rank']['badge']}):
    jobs[f'rank_{b // 10}_{b % 10}'] = f'https://api.deadlock-api.com/v1/assets/ranks/{b // 10}/{b % 10}/image?format=webp'
_raw = {i['name']: i for i in json.load(open(RAW + 'items.json')) if i.get('shopable')}
for i in POP + BEST + WEAPON:
    jobs['i_' + slug(i['name'])] = i.get('image') or _raw[i['name']]['shop_image_webp']
os.makedirs(OUT, exist_ok=True)
for k, url in jobs.items():
    p = os.path.join(OUT, k + '.webp')
    if os.path.exists(p):
        continue
    if os.path.exists(os.path.join(OLD, k + '.webp')):
        shutil.copy(os.path.join(OLD, k + '.webp'), p)
        continue
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (design-mockup)'})
    try:
        open(p, 'wb').write(urllib.request.urlopen(req, timeout=30).read())
    except Exception as e:
        print('FAIL', k, url, e)
print(len(jobs))
