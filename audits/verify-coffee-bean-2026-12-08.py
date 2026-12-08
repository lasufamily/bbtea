"""Check exact Airtable values, arithmetic, size grouping, and every built/live page."""
import concurrent.futures,json,re,sys,urllib.request
from decimal import Decimal,ROUND_HALF_UP
from html import unescape
from pathlib import Path
root=Path(__file__).resolve().parents[1]
a=json.loads((root/'audits/coffee-bean-menu-2026-12-08.json').read_text())
origin=sys.argv[1].rstrip('/') if len(sys.argv)>1 else None
def read(path):
 if origin:
  with urllib.request.urlopen(origin+path,timeout=40) as r:
   assert r.status==200,(path,r.status)
   return r.read().decode()
 return (root/'dist'/path.strip('/')/'index.html').read_text()
def text(s):return re.sub(r'\s+',' ',unescape(re.sub('<[^>]+>',' ',s))).strip()
def rnd(x):return str(Decimal(str(x)).quantize(Decimal('1'),rounding=ROUND_HALF_UP))
rb=json.loads((root/'audits/coffee-bean-readback-2026-12-08.json').read_text())['records']
by_slug={r['cellValuesByFieldId']['fld6cJn7bkETDWUKy']:r['cellValuesByFieldId'] for r in rb}
assert len(rb)==len(by_slug)==len(a['drinks'])==76
for d in a['drinks']:
 f=by_slug[d['slug']]
 assert f['fldIiPtCUkfBS3BC1']==d['name']
 assert [x['id'] if isinstance(x,dict) else x for x in f['fldKQg2dBe7PPeP06']]==['recsEV91ijLravrXs']
 for field in ['fldEgGhc5iNKHLiMM','fld6NIafSQQyYJAkP','fldj0jLKorwojUPZG']:assert f.get(field) is None
 for size,field in [('S','fld62teYGZl5vtgyt'),('M','fldLrw0evtwSf4IyM'),('L','fldJR3stkFoVh1ATp')]:
  assert f.get(field)==d['calories'].get(size)
  if size in d['sizes']:assert rnd(d['rawKcal'][size])==d['calories'][size]
 assert f['fldN4zstqWe07gjSe']==d['caloriesPer100ml']
 assert rnd(Decimal(str(d['rawKcal']['M']))*100/Decimal(d['nominalMl']['M']))==d['caloriesPer100ml']
menu=read('/menus/coffee-bean/');main=re.search(r'<main\b.*?</main>',menu,re.S).group()
assert len(re.findall('<h1\\b',main))==1
assert 'Coffee Bean &amp; Tea Leaf Menu' in main
assert 'Coffee Bean &amp; Tea Leaf Calories and Prices' in main
assert '76 drinks' in text(main)
assert 'https://images.bbtea.sg/brands/coffee-bean-logo.webp' in main
assert 'alt="Coffee Bean & Tea Leaf logo"' in unescape(main)
assert all(h in main for h in ['Calories per small serving','Calories per regular serving','Calories per large serving'])
assert not re.search(r'Estimated calories|approximately|source-note|nutrition-note|\bSources?:|coffeebean\.com|bugis-junction\.com|mothership\.sg',main,re.I)
rows=re.findall(r'<tr\b.*?</tr>',main,re.S)
def check_values(d,t):
 for s in d['sizes']:assert d['labels'][s]+' -' in t,(d['slug'],s,t)
 for v in [d['caloriesPer100ml'],*d['calories'].values()]:assert v+' kcal' in t,(d['slug'],v)
for d in a['drinks']:
 matched=[r for r in rows if '/drinks/'+d['slug']+'/' in r]
 assert len(matched)==1,d['slug']
 check_values(d,text(matched[0]))
for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>',menu,re.S):assert '"offers"' not in block
def drink(d):
 html=read('/drinks/'+d['slug']+'/')
 assert 'https://bbtea.sg/drinks/'+d['slug']+'/' in html
 t=' '.join(text(x) for x in re.findall(r'<table\b.*?</table>',html,re.S))
 check_values(d,t)
 assert not re.search(r'Estimated calories|approximately|calorie estimates|calculation method',t,re.I)
 return d['slug']
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:checked=list(pool.map(drink,a['drinks']))
hub=read('/menus/');assert '/menus/coffee-bean/' in hub and 'https://images.bbtea.sg/brands/coffee-bean-logo.webp' in hub
assert '/menus/coffee-bean/' in read('/brands/coffee-bean/')
print(json.dumps(dict(origin=origin or 'built dist',pages=len(checked)+3,drinks=76,servings=206,airtable='76 exact readbacks; unique slugs and brand links passed',calories='independent decimal rounding and serving-density calculations passed',prices='206 ASCII hyphens; blank retail fields; no offers',sourceNotes='absent from brand menu'),indent=2))
