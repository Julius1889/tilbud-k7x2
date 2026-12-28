"""Henter Lidls aviser, så de kan læses uden browser. Filerne lægges uden for projektet.

python3 hent.py aviser            viser Lidls aviser, og hvilke der er nye
python3 hent.py sider NAVN        henter alle sider og laver NN-gitter.jpg med målegitter i procent
python3 hent.py zoom NAVN SIDE V T H B   gemmer et forstørret udsnit (procent), til svær tekst
python3 hent.py kontrol NAVN      laver ark med alle udsnit fra tilbud.json, til at se efter
"""
import json, os, subprocess, sys, tempfile
API = 'https://endpoints.leaflets.schwarz/v4/'
UD = os.environ.get('AVIS_MAPPE', os.path.join(tempfile.gettempdir(), 'avis'))

def curl(url, fil=None):
    if not url.startswith(('https://endpoints.leaflets.schwarz/', 'https://imgproxy.leaflets.schwarz/')): sys.exit('Uventet adresse: ' + url)
    r = subprocess.run(['curl', '-fsS', '--retry', '4', '--retry-all-errors', '-m', '60', *(['-o', fil] if fil else []), url], capture_output=True)
    if r.returncode: sys.exit(f'STOP: kunne ikke hente {url[:60]}\n{r.stderr.decode()[-600:]}\nEr endpoints.leaflets.schwarz og imgproxy.leaflets.schwarz tilladt under Claudes indstillinger?')
    return r.stdout

def skrift(n):
    from PIL import ImageFont
    return ImageFont.load_default(size=n)

def flyer(navn): return json.loads(curl(f'{API}flyer?region_id=0&flyer_identifier={navn}'))['flyer']
def billede(navn, side):
    from PIL import Image
    return Image.open(f'{UD}/{navn}/{side:02}.jpg').convert('RGB')

def aviser():
    kendt = json.load(open('tilbud.json', encoding='utf-8'))['aviser']
    j = json.loads(curl(API + 'overview?client_locale=lidl/da-DK'))
    liste = [f for c in j['categories'] for s in c['subcategories'] if s['name'] == 'Lidl avisen' for f in s['flyers']]
    if not liste: sys.exit('STOP: fandt ingen aviser under "Lidl avisen"')
    for f in liste:
        navn = f['flyerUrlAbsolute'].split('/tilbudsavis/')[1].split('/')[0]
        print(navn, f['offerStartDate'], 'til', f['offerEndDate'], 'KENDT' if navn in kendt else 'NY')

def sider(navn):
    from PIL import ImageDraw
    f = flyer(navn); os.makedirs(f'{UD}/{navn}', exist_ok=True)
    print(f"{navn}: {len(f['pages'])} sider, gælder {f['offerStartDate']} til {f['offerEndDate']}. Filer i {UD}/{navn}")
    for p in f['pages']:
        n = p['number']; curl(p['zoom'], f'{UD}/{navn}/{n:02}.jpg')
        b = billede(navn, n); b = b.resize((950, round(950 * b.height / b.width))); d = ImageDraw.Draw(b, 'RGBA'); w, h = b.size
        for k in range(5, 100, 5):
            a = 190 if k % 10 == 0 else 80
            d.line([(w * k / 100, 0), (w * k / 100, h)], (0, 220, 255, a)); d.line([(0, h * k / 100), (w, h * k / 100)], (0, 220, 255, a))
            if k % 10 == 0:
                for x, y in ((w * k / 100, 0), (0, h * k / 100)): d.rectangle([x, y, x + 24, y + 18], (0, 0, 0)); d.text((x + 3, y + 1), str(k), (255, 255, 255), font=skrift(14))
        b.save(f'{UD}/{navn}/{n:02}-gitter.jpg', quality=88)
        print(f"side {n}: links:", '; '.join(l.get('title') or '?' for l in p.get('links') or []) or 'ingen')

def zoom(navn, side, *m):
    b = billede(navn, int(side)); v, t, h, u = map(float, m)
    b = b.crop((round(b.width * v / 100), round(b.height * t / 100), round(b.width * h / 100), round(b.height * u / 100)))
    k = min(1200 / b.width, 1200 / b.height); fil = f'{UD}/{navn}/zoom.jpg'; b.resize((round(b.width * k), round(b.height * k))).save(fil); print(fil)

def kontrol(navn):
    from PIL import Image, ImageDraw
    v = [x for x in json.load(open('tilbud.json', encoding='utf-8'))['varer'] if f'/{navn}/' in x['avis']]
    for i in range(0, len(v), 30):
        ark = Image.new('RGB', (1200, 1300), 'white'); d = ImageDraw.Draw(ark)
        for j, x in enumerate(v[i:i + 30]):
            b = billede(navn, x['side']); a, t, h, u = x['foto']
            b = b.crop((round(b.width * a / 100), round(b.height * t / 100), round(b.width * h / 100), round(b.height * u / 100))); b.thumbnail((190, 190))
            X, Y = j % 6 * 200 + 5, j // 6 * 260 + 5; ark.paste(b, (X, Y))
            d.text((X, Y + 193), f"s{x['side']} {x['navn'][:24]}\n{x['pris']} kr. {'Plus' if x['plus'] else ''}\n{x['fra'][5:]} til {x['til'][5:]}", 'black', font=skrift(14), spacing=2)
        fil = f'{UD}/{navn}/kontrol-{i // 30 + 1}.jpg'; ark.save(fil, quality=88); print(fil)

if __name__ == '__main__':
    k = {'aviser': aviser, 'sider': sider, 'zoom': zoom, 'kontrol': kontrol}
    if len(sys.argv) < 2 or sys.argv[1] not in k: sys.exit(__doc__)
    k[sys.argv[1]](*sys.argv[2:])
