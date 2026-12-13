import json, re, urllib.request, os, sys
d = json.load(open('/home/keno/Documents/Github/Deadlock_app/design/digest.json'))
out = '/tmp/claude-1000/s/404402901355/scratchpad/img'
tl = {h['name']: h for h in d['tier_list']}
heroes = [h['name'] for h in d['tier_list'][:10]] + ['Mo & Krill','Pocket','Mina','Mirage','Sinclair','The Doorman','Viscous','Yamato','Dynamo','Celeste']
mk = d['mo_and_krill']
jobs = {}
def slug(s): return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
for n in heroes: jobs['h_'+slug(n)+'.webp'] = tl[n]['icon']
jobs['card_mo_krill.webp'] = mk['summary']['card']
for o in mk['ability_orders']:
    for a in o['order']: jobs['ab_'+slug(a['name'])+'.webp'] = a['image']
jobs['rank_10_5.webp'] = 'https://api.deadlock-api.com/v1/assets/ranks/10/5/image?format=webp'
for i in mk['popular_items'][:6] + mk['best_items']: jobs['i_'+slug(i['name'])+'.webp'] = i['image']
print(len(jobs))
for fn, url in jobs.items():
    p = os.path.join(out, fn)
    if os.path.exists(p): continue
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (design-mockup)'})
    try:
        data = urllib.request.urlopen(req, timeout=30).read()
        open(p, 'wb').write(data)
    except Exception as e: print('FAIL', fn, url, e)
json.dump(jobs, open('/tmp/claude-1000/s/404402901355/scratchpad/gen/jobs.json','w'), indent=1)
