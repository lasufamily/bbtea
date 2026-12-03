"""Check every imported page locally, or fetch the same routes with --live."""
import json
import re
import sys
from decimal import Decimal, ROUND_HALF_UP
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parents[1]
a = json.loads((ROOT/'audits/kenangan-coffee-menu-2026-12-03.json').read_text())
s = json.loads((ROOT/'src/data/kenangan-coffee-servings.json').read_text())
live = '--live' in sys.argv
def fetch(route):
    if live:
        with urlopen('https://bbtea.sg'+route, timeout=40) as r:
            assert r.status==200,route
            return r.read().decode()
    return (ROOT/'dist'/route.strip('/')/'index.html').read_text()
class Page(HTMLParser):
    def __init__(self, html):
        super().__init__();self.rows=[];self.cells=None;self.cell=None;self.links=[];self.text=[];self.skip=0;self.main=False;self.feed(html)
    def handle_starttag(self, tag, attrs):
        d=dict(attrs)
        if tag=='main':self.main=True
        if tag in ['script','style']:self.skip+=1
        if tag=='tr':self.cells=[]
        if tag in ['td','th'] and self.cells is not None:self.cell=[]
        if tag=='a' and self.main:self.links.append(d.get('href',''))
    def handle_data(self,data):
        if not self.skip and self.main:self.text.append(data)
        if self.cell is not None:self.cell.append(data)
    def handle_endtag(self,tag):
        if tag=='main':self.main=False
        if tag in ['script','style']:self.skip-=1
        if tag in ['td','th'] and self.cell is not None:
            self.cells.append(' '.join(' '.join(self.cell).split()));self.cell=None
        if tag=='tr' and self.cells is not None:self.rows.append(self.cells);self.cells=None

all_records = {r['slug']:r for r in a['records']}
small_sizes = {slug.replace('kenangan-coffee-small-', 'kenangan-coffee-'):r for slug,r in all_records.items() if slug.startswith('kenangan-coffee-small-')}
records = [r for r in a['records'] if not r['slug'].startswith('kenangan-coffee-small-')]
menuhtml=fetch('/menus/kenangan-coffee/')
menu=Page(menuhtml)
assert 'https://bbtea.sg/menus/kenangan-coffee/' in menuhtml
assert 'https://images.bbtea.sg/brands/kenangan-coffee-heart-logo.webp' in menuhtml
assert len([r for r in menu.rows if len(r)==8 and r[0]!='Drink'])==len(records)
assert not any(re.match('https?://',l) for l in menu.links), 'External source link on menu'
assert not re.search(r'\bestimat|\bsource|\bcalculated|approx|methodology', ' '.join(menu.text),re.I)
def rounded(v):return int(Decimal(str(v)).quantize(Decimal('1'),rounding=ROUND_HALF_UP))
def check(r):
    f=r['fields'];slug=r['slug'];name=f['Drink Name'];labels=s[slug]['labels']
    row=next(row for row in menu.rows if row and row[0]==name)
    small=small_sizes.get(slug)
    small_label='Small hot' if small and small['slug'].startswith('kenangan-coffee-small-hot-') else 'Small iced'
    priceparts=[]
    if small:
        value=small['fields'].get('Retail Price (M)')
        priceparts.append(f'{small_label} ${value:.2f}' if value is not None else f'{small_label} -')
    for i,label in enumerate(labels):
        value=f.get('Retail Price (M)' if i==0 else 'Retail Price (L)')
        priceparts.append(f'{label} ${value:.2f}' if value is not None else f'{label} -')
    assert row[1]==' '.join(priceparts),(name,row[1],priceparts)
    base=sum(q*a['method']['energyPerUnit'][k] for k,q in r['assumedIngredients'].items())
    assert str(rounded(base*100/r['recipeBaseMl']))==f['Calories per 100ml (kcal)']
    for i,ml in enumerate(r['volumesMl']):
        if ml:
            field='Calories per M cup (kcal)' if i==0 else 'Calories per L cup (kcal)'
            assert str(rounded(base*ml/r['recipeBaseMl']))==f[field]
            assert re.fullmatch(r'\d+',f[field])
    assert row[2]==f['Calories per 100ml (kcal)']+' kcal'
    assert row[3]==(small['fields']['Calories per M cup (kcal)']+' kcal' if small else 'Not listed')
    assert row[4]==f['Calories per M cup (kcal)']+' kcal'
    assert row[5]==(f['Calories per L cup (kcal)']+' kcal' if 'Calories per L cup (kcal)' in f else 'Not listed')
    assert row[6:]==['Not listed','Not listed']
    html=fetch('/drinks/'+slug+'/');p=Page(html)
    assert 'https://bbtea.sg/drinks/'+slug+'/' in html
    assert '/menus/kenangan-coffee/' in p.links
    assert not re.search(r'\bestimated|\bcalculated|approximation|Calories and nutrition labels apply', ' '.join(p.text),re.I)
    assert ['Calories per small serving', small['fields']['Calories per M cup (kcal)']+' kcal' if small else 'Not listed'] in p.rows
    if small:
        value=small['fields'].get('Retail Price (M)')
        assert [small_label,f'${value:.2f}' if value is not None else '-'] in p.rows
    for i,label in enumerate(labels):
        value=f.get('Retail Price (M)' if i==0 else 'Retail Price (L)')
        expected=f'${value:.2f}' if value is not None else '-'
        assert [label,expected] in p.rows,(name,label,expected,p.rows)
    return slug
with ThreadPoolExecutor(max_workers=6) as pool:
    checked=list(pool.map(check,records))
hub=fetch('/menus/');brand=fetch('/brands/kenangan-coffee/')
assert '/menus/kenangan-coffee/' in hub and '/menus/kenangan-coffee/' in brand
assert 'https://images.bbtea.sg/brands/kenangan-coffee-heart-logo.webp' in hub
schema=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',menuhtml,re.S).group(1))
def find_menu(v):
    if isinstance(v,dict):
        if v.get('@type')=='Menu':return v
        for item in v.values():
            result=find_menu(item)
            if result:return result
    if isinstance(v,list):
        for item in v:
            result=find_menu(item)
            if result:return result
menu_schema=find_menu(schema)
assert menu_schema
items={x['name']:x for section in menu_schema['hasMenuSection'] for x in section['hasMenuItem']}
assert len(items)==len(records)
assert not any(row[0].startswith('Small ') for row in menu.rows if row)
redirects=(ROOT/'public/_redirects').read_text()
for target,small in small_sizes.items():
    assert f"/drinks/{small['slug']}/ /drinks/{target}/ 301" in redirects
for r in records:
    if s[r['slug']]['startingPrice'] or 'Retail Price (M)' not in r['fields']:
        assert 'offers' not in items[r['fields']['Drink Name']]
print(json.dumps({'mode':'live' if live else 'built','pagesChecked':len(checked)+3,'menuRows':len(checked),'calculationChecks':'passed','missingPriceChecks':'passed','sourceAndEstimateTextChecks':'passed','structuredDataChecks':'passed'}))
