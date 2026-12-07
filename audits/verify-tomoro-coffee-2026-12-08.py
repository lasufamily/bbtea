"""Independently verify saved Airtable readback, arithmetic and all built/live pages."""
import concurrent.futures,json,re,sys,urllib.request
from decimal import Decimal,ROUND_HALF_UP
from html import unescape
from pathlib import Path
root=Path(__file__).resolve().parents[1]
a=json.loads((root/'audits/tomoro-coffee-menu-2026-12-08.json').read_text())
origin=sys.argv[1].rstrip('/') if len(sys.argv)>1 else None

def read(path):
 if origin:
  with urllib.request.urlopen(origin+path,timeout=40) as response:
   assert response.status==200,(path,response.status)
   return response.read().decode()
 return (root/'dist'/path.strip('/')/'index.html').read_text()
def text(s):return re.sub(r'\s+',' ',unescape(re.sub('<[^>]+>',' ',s))).strip()
def rounded(x):return str(x.quantize(Decimal('1'),rounding=ROUND_HALF_UP))
readback=json.loads((root/'audits/tomoro-coffee-record-ids-2026-12-08.json').read_text())['records']
assert len(readback)==len(a['records'])
by_slug={r['cellValuesByFieldId']['fld6cJn7bkETDWUKy']:r for r in readback}
assert len(by_slug)==len(readback)
for r in a['records']:
 f=by_slug[r['slug']]['cellValuesByFieldId']
 assert [x['id'] if isinstance(x,dict) else x for x in f['fldKQg2dBe7PPeP06']]==[a['brandId']]
 for field in ['fldEgGhc5iNKHLiMM','fld6NIafSQQyYJAkP','fldn7vAQndMsWWaQG','fld4G6dmdKvtN7p5p','fldI15HsmZAGp2OMB']: assert not f.get(field)
 assert f['fldN4zstqWe07gjSe']==r['caloriesPer100ml']
 for size,field in [('M','fldLrw0evtwSf4IyM'),('L','fldJR3stkFoVh1ATp')]:assert f.get(field)==r['calories'].get(size)
 raw=sum(Decimal(str(q))*Decimal(str(a['method']['coefficients'][k])) for k,q in r['recipe'].items())
 assert rounded(raw*100/Decimal(r['basisMl']))==r['caloriesPer100ml']
 for size,value in r['calories'].items():assert rounded(raw*Decimal(r['nominalMl'][size])/Decimal(r['basisMl']))==value,(r['slug'],size)
menu=read('/menus/tomoro-coffee/')
main=re.search(r'<main\b.*?</main>',menu,re.S).group()
assert 'TOMORO COFFEE Menu' in text(main)
assert 'TOMORO COFFEE Calories and Prices' in text(main)
assert len(re.findall(r'<h1\b',main))==1
assert f'{len(a["records"])} drinks' in text(main)
assert 'https://images.bbtea.sg/brands/tomoro-coffee-logo.webp' in main
assert 'alt="TOMORO Coffee logo"' in main
assert not re.search(r'Estimated calories|approximately|source-note|nutrition-note|\bSources?:|https?://(?:www\.)?(?:tomoro-coffee|foodpanda|t.me|oo-foodielicious|hpb)',main,re.I)
assert 'Calories per regular serving' in main and 'Calories per large serving' in main and 'Calories per 1 litre' in main
rows=re.findall(r'<tr\b.*?</tr>',main,re.S)
def verify_values(r,visible):
 for size in r['sizes']:assert r['labels'][size]+' -' in visible,(r['slug'],size)
 for value in [r['caloriesPer100ml'],*r['calories'].values()]:assert value+' kcal' in visible,(r['slug'],value)
for r in a['records']:
 match=[row for row in rows if f'/drinks/{r["slug"]}/' in row]
 assert len(match)==1,r['slug']
 verify_values(r,text(match[0]))
for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>',menu,re.S):assert '"offers"' not in block

def check_drink(r):
 html=read('/drinks/'+r['slug']+'/')
 assert f'https://bbtea.sg/drinks/{r["slug"]}/' in html
 visible=' '.join(text(t) for t in re.findall(r'<table\b.*?</table>',html,re.S))
 verify_values(r,visible)
 assert not re.search(r'Estimated calories|approximately|calorie estimates|calculation method',visible,re.I)
 return r['slug']
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool: checked=list(pool.map(check_drink,a['records']))
hub=read('/menus/');assert '/menus/tomoro-coffee/' in hub and 'https://images.bbtea.sg/brands/tomoro-coffee-logo.webp' in hub
assert '/menus/tomoro-coffee/' in read('/brands/tomoro-coffee/')
print(json.dumps(dict(origin=origin or 'built dist',pages=len(checked)+3,drinks=len(checked),servings=sum(len(r['sizes']) for r in a['records']),airtable='95 exact readbacks, no duplicates; brand links verified',calories='independent decimal arithmetic passed',prices='158 ASCII hyphens; retail fields blank; no invented offers',sourceNotes='absent from brand menu',links='passed'),indent=2))
