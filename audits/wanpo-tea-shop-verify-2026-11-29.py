"""Recheck recipe arithmetic and generated Wanpo pages; run after npm run build."""
import json,re
from decimal import Decimal, ROUND_HALF_UP
from html.parser import HTMLParser
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
a=json.loads((ROOT/'audits/wanpo-tea-shop-menu-2026-11-29.json').read_text())
def rounded(x): return str(Decimal(str(x)).quantize(Decimal('1'),rounding=ROUND_HALF_UP))
class Page(HTMLParser):
    def __init__(self,text):
        super().__init__();self.text=[];self.links=[];self.images=[];self.skip=0;self.feed(text)
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag in ('script','style'):self.skip+=1
        if tag=='a':self.links.append(d.get('href',''))
        if tag=='img':self.images.append(d)
    def handle_endtag(self,tag):
        if tag in ('script','style'):self.skip-=1
    def handle_data(self,data):
        if not self.skip:self.text.append(data)
    @property
    def visible(self):return ' '.join(' '.join(self.text).split())

menu=Page((ROOT/'dist/menus/wanpo-tea-shop/index.html').read_text())
assert '47 drinks' in menu.visible
assert not re.search(r'estimat|approx|\bsource\b|calorie[^.]{0,100}(?:var|depend)|foodpanda|nutrition sheet',menu.visible,re.I), menu.visible[:1000]
assert not any(re.search('foodpanda|wanpotea|visitjurong|burpple|nestle|fatsecret',u) for u in menu.links)
assert len(a['items'])==len({i['slug'] for i in a['items']})==47
serv=json.loads((ROOT/'src/data/wanpo-tea-shop-servings.json').read_text())
for i in a['items']:
    assert serv[i['slug']]['sizes']==i['sizes']
    totals=i['comparatorTotals'] or {z:sum(Decimal(str(q))*Decimal(str(a['method']['energyPerUnit'][k])) for k,q in r.items()) for z,r in i['recipes'].items()}
    for z,v in totals.items():assert i['calories'+z]==rounded(v),(i['name'],z)
    z='M' if 'M' in totals else 'L';vol=500 if z=='M' else 700
    assert i['caloriesPer100ml']==rounded(Decimal(str(totals[z]))*100/vol),i['name']
    for k in ['caloriesPer100ml','caloriesM','caloriesL']:
        assert i[k] is None or re.fullmatch(r'\d+(?:\.\d+)?',i[k])
    href='/drinks/'+i['slug']+'/'
    assert href in menu.links
    detail=Page((ROOT/('dist'+href+'index.html')).read_text())
    assert not re.search(r'estimated calories|calories and nutrition labels apply|nutrition.*(?:estim|method)',detail.visible,re.I)
    for size in i['sizes']:
        price=i['price'+size]
        assert (size+' '+(f'${price:.2f}' if price is not None else '-')) in menu.visible
        if price is None:
            label='Medium' if size=='M' else 'Large';assert label+' -' in detail.visible,(i['name'],detail.visible)
        else:assert f'${price:.2f}' in detail.visible
    for val in [i['caloriesPer100ml'],i['caloriesM'],i['caloriesL']]:
        if val is not None:assert val+' kcal' in detail.visible
    if all(i['price'+z] is None for z in i['sizes']):
        raw=(ROOT/('dist'+href+'index.html')).read_text();assert '"@type":"Offer"' not in raw
for route in ['menus/','menus/wanpo-tea-shop/']:
    p=Page((ROOT/('dist/'+route+'index.html')).read_text())
    assert any(im.get('src')=='https://images.bbtea.sg/brands/wanpo-tea-shop-logo.webp' and im.get('alt')=='Wanpo Tea Shop logo' for im in p.images)
print('Verified47 drinks, calorie arithmetic, all generated pages, missing-price hyphens, source suppression and logo links.')
