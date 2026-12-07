"""Compare every delivered page with the reviewed import; optionally check live URLs."""
import concurrent.futures
import json
import re
import sys
import urllib.request
from decimal import Decimal, ROUND_HALF_UP
from html import unescape
from pathlib import Path

root=Path(__file__).resolve().parents[1]
audit=json.loads((root/'audits/the-whale-tea-menu-2026-12-08.json').read_text())
origin=sys.argv[1].rstrip('/') if len(sys.argv)>1 else None
def read(path):
    if origin:
        with urllib.request.urlopen(origin+path,timeout=40) as response:
            assert response.status==200,(path,response.status)
            return response.read().decode()
    return (root/'dist'/path.strip('/')/'index.html').read_text()
def text(html):
    return re.sub(r'\s+',' ',unescape(re.sub('<[^>]+>',' ',html))).strip()
def rounding(value):
    return str(value.quantize(Decimal('1'),rounding=ROUND_HALF_UP))
def check_drink(r):
    raw=sum(Decimal(str(q))*Decimal(str(audit['method']['energyPerUnit'][k])) for k,q in r['recipeAt500ml'].items())
    assert rounding(raw/5)==r['caloriesPer100ml']
    assert r['caloriesM']==(rounding(raw) if 'M' in r['sizes'] else None)
    assert r['caloriesL']==(rounding(raw*Decimal('1.4')) if 'L' in r['sizes'] else None)
    html=read('/drinks/'+r['slug']+'/')
    assert '<h1' in html and r['name'] in text(html)
    assert f'https://bbtea.sg/drinks/{r["slug"]}/' in html
    tables=re.findall(r'<table\b.*?</table>',html,re.S)
    visible=' '.join(text(t) for t in tables)
    for size,price in r['prices'].items():
        label='Regular' if size=='M' else 'Large'
        value=f'${price:.2f}' if price is not None else '-'
        assert label+' '+value in visible,(r['name'],label,value)
    for key in ['caloriesPer100ml','caloriesM','caloriesL']:
        if r[key] is not None: assert r[key]+' kcal' in visible,(r['name'],key)
    assert not re.search(r'Estimated calories|approximately|calorie estimates|calculation method',visible,re.I)
    if all(p is None for p in r['prices'].values()):
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>',html,re.S):
            assert '"offers"' not in block
    return r['slug']

menu=read('/menus/the-whale-tea/')
assert f'{len(audit["records"])} drinks' in text(menu)
assert 'https://images.bbtea.sg/brands/the-whale-tea-logo.webp' in menu
assert 'alt="The Whale Tea logo"' in menu
assert 'Calories per regular serving' in menu and 'Calories per large serving' in menu
main=re.search(r'<main\b.*?</main>',menu,re.S).group()
assert not re.search(r'https?://(?:www\.)?(?:thewhaletea|makansouth|hpb|nestle)|source-note|nutrition-note|Estimated calories|\b[Ss]ources?:',main)
rows=re.findall(r'<tr\b.*?</tr>',main,re.S)
for r in audit['records']:
    matched=[row for row in rows if f'/drinks/{r["slug"]}/' in row]
    assert len(matched)==1,r['name']
    rowtext=text(matched[0])
    for size,price in r['prices'].items():
        label='Regular' if size=='M' else 'Large'
        assert label+' '+(f'${price:.2f}' if price is not None else '-') in rowtext,r['name']
    for key in ['caloriesPer100ml','caloriesM','caloriesL']:
        if r[key] is not None: assert r[key]+' kcal' in rowtext,(r['name'],key)
    if r['grade']: assert r['grade'] in rowtext
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
    checked=list(pool.map(check_drink,audit['records']))
hub=read('/menus/')
assert '/menus/the-whale-tea/' in hub
assert 'https://images.bbtea.sg/brands/the-whale-tea-logo.webp' in hub
brand=read('/brands/the-whale-tea/')
assert '/menus/the-whale-tea/' in brand
result=dict(origin=origin or 'built dist',drinks=len(checked),pages=len(checked)+3,arithmetic='passed',groupedPrices='passed',missingPrices='ASCII hyphens; no offers',sourceNotes='absent from brand menu',calorieLabels='plain numbers and units',links='passed')
print(json.dumps(result,indent=2))
