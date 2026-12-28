"""Tjekker tilbud.json. Kør: python3 tjek.py"""
import json, re, sys, datetime
d = json.load(open('tilbud.json', encoding='utf-8')); fejl = []
ids = set(); sider = {}
for v in d['varer']:
    n = f"{v.get('id')} (side {v.get('side')})"
    for k in ('id','kat','ikon','navn','maerke','pris','foer','foerTil','plus','fast','antal','note','maengde','enhed','side','foto','fra','til','avis'):
        if k not in v: fejl.append(f'{n}: mangler {k}')
    if v.get('id') in ids: fejl.append(f'{n}: id bruges to gange')
    ids.add(v.get('id'))
    if v.get('kat') not in d['kategorier']: fejl.append(f'{n}: ukendt kategori')
    if v.get('pris') is not None and not 0 < v['pris'] < 20000: fejl.append(f'{n}: mærkelig pris')
    if v.get('pris') and v.get('foer') and v['foer'] <= v['pris']: fejl.append(f'{n}: førprisen er ikke højere end prisen')
    f = v.get('foto') or []
    if len(f) != 4 or not (0 <= f[0] < f[2] <= 100 and 0 <= f[1] < f[3] <= 100): fejl.append(f'{n}: forkert foto')
    try:
        if datetime.date.fromisoformat(v['fra']) > datetime.date.fromisoformat(v['til']): fejl.append(f'{n}: fra er efter til')
    except (KeyError, ValueError): fejl.append(f'{n}: forkert dato')
    m = re.fullmatch(r'https://www\.lidl\.dk/l/da/tilbudsavis/([\w-]+)/view/flyer/page/', v.get('avis', ''))
    if not m: fejl.append(f'{n}: forkert avis'); continue
    sider.setdefault(m[1], {}).setdefault(v['side'], []).append(v['navn'])
for navn, a in d['aviser'].items():
    for s in range(1, a['sider'] + 1):
        if s not in sider.get(navn, {}) and str(s) not in a['uden']: fejl.append(f'{navn} side {s}: ingen varer og ingen forklaring i "uden"')
for navn in sider:
    if navn not in d['aviser']: fejl.append(f'{navn}: mangler i "aviser"')
print('\n'.join(fejl) or f"OK: {len(d['varer'])} varer, " + ', '.join(f'{k} ({sum(map(len, x.values()))})' for k, x in sider.items()))
sys.exit(bool(fejl))
