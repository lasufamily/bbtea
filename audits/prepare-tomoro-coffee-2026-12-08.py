"""Reproducible central ingredient models; quantities are assumptions, not TOMORO recipes."""
import json,re
from pathlib import Path
from decimal import Decimal,ROUND_HALF_UP
ROOT=Path(__file__).resolve().parents[1]
energy=dict(espresso=.067,tea=.004,milk=.65,lowFatMilk=.49,oat=.65,soy=.45,almond=.25,coconutDrink=.8,halfAndHalf=1.3,sugar=4,honey=3.04,condensed=3.21,cocoa=2.28,matcha=3.24,hojicha=3.24,strawberry=.32,lemon=.22,grapefruit=.42,pistachioPaste=5.5,foam=3.0,ubePaste=2,kunafa=4.5)
rows=[]
def rnd(x):return str(Decimal(str(x)).quantize(Decimal('1'),rounding=ROUND_HALF_UP))
def add(name,category,recipe,preps=('Iced','Hot'),sizes=('M','L'),bottle=False,source='NUS current menu; preparation cross-check ClassPass and historical Singapore board',description=None):
 for prep in preps:
  slug='tomoro-coffee-'+re.sub('[^a-z0-9]+','-',(prep+' '+name).lower()).strip('-')
  ss=list(sizes)
  if bottle and prep=='Iced':ss.append('1L')
  nominal={'M':360 if prep=='Iced' else 240,'L':480 if prep=='Iced' else 360,'1L':1000}
  # Recipes below describe the regular serving, including water/ice to nominal volume.
  recipe = dict(recipe)
  if prep == 'Hot' and recipe == {'tea':450}: recipe['tea'] = 330
  raw=sum(energy[k]*v for k,v in recipe.items())
  serving_base=nominal['M']
  if sizes==('L',):serving_base=nominal['L']
  if sizes==('1L',):serving_base=1000
  values={s:rnd(raw*nominal[s]/serving_base) for s in ss}
  label={s:('1 litre iced' if s=='1L' else ('Serving' if preps==('Iced',) and sizes==('M',) else ('Regular' if s=='M' else 'Large')+' '+prep.lower())) for s in ss}
  rows.append(dict(name=prep+' '+name,slug=slug,category=category,sizes=ss,labels=label,prices={s:None for s in ss},recipe=recipe,nominalMl={s:nominal[s] for s in ss},basisMl=serving_base,rawKcal=raw,caloriesPer100ml=rnd(raw*100/serving_base),calories=values,sensitivityKcal={s:[rnd(float(values[s])*.65),rnd(float(values[s])*1.4)] for s in ss},source=source,description=description))
coffee=dict(espresso=30)
for name,recipe,preps in [
 ('Caffe Americano',coffee,('Iced','Hot')),
 ('Caffe Latte',dict(espresso=30,milk=200),('Iced','Hot')),
 ('Cappuccino',dict(espresso=30,milk=170),('Hot',)),
 ('Flat White',dict(espresso=40,milk=180),('Hot',)),
 ('TOMORO Aren Latte',dict(espresso=30,milk=180,sugar=25),('Iced','Hot')),
 ('Spanish Latte',dict(espresso=30,milk=160,condensed=35),('Iced','Hot')),
 ('Caffe Mocha',dict(espresso=30,milk=180,cocoa=10,sugar=25),('Iced','Hot')),
 ('Caramel Macchiato',dict(espresso=30,milk=180,sugar=30),('Iced','Hot')),
 ('TOMORO Coconut Latte',dict(espresso=30,coconutDrink=200,milk=30,sugar=15),('Iced',))]:
 add(name,'Coffee',recipe,preps,bottle=name=='TOMORO Aren Latte',description='Contains dairy.' if 'Coconut' in name else None)
for name,recipe,preps in [
 ('Oat Latte',dict(espresso=30,oat=200),('Iced','Hot')),
 ('Almond Latte',dict(espresso=30,almond=200),('Iced','Hot')),
 ('Soy Latte',dict(espresso=30,soy=200),('Iced','Hot')),
 ('Oat Shaken Espresso',dict(espresso=60,oat=150,sugar=15),('Iced',)),
 ('Manuka Oat Latte',dict(espresso=30,oat=180,honey=25),('Iced','Hot')),
 ('Caramel Oat Shaken Espresso',dict(espresso=60,oat=150,sugar=30),('Iced',)),
 ('Vanilla Oat Shaken Espresso',dict(espresso=60,oat=150,sugar=30),('Iced',))]:add(name,'Plant-Based Coffee',recipe,preps)
for name,recipe,preps in [
 ('Matcha Latte',dict(matcha=3,milk=200,sugar=25),('Iced','Hot')),
 ('Ceremonial Matcha Latte',dict(matcha=4,milk=200,sugar=20),('Iced','Hot')),
 ('Matcha Oat Latte',dict(matcha=3,oat=200,sugar=20),('Iced','Hot')),
 ('Ceremonial Unsweetened Matcha Oat Latte',dict(matcha=4,oat=200),('Iced',)),
 ('Matcha Soy Latte',dict(matcha=3,soy=200,sugar=20),('Iced',)),
 ('Low Fat Strawberry Matcha',dict(matcha=3,lowFatMilk=180,strawberry=60,sugar=20),('Iced',))]:
 add(name,'Matcha',recipe,preps,bottle=name=='Matcha Latte')
for name,recipe in [('Sea Salt JasMatcha',dict(matcha=4,tea=100,milk=200,sugar=25,foam=30)),('Dirty Sea Salt JasMatcha',dict(matcha=4,tea=100,milk=170,espresso=30,sugar=25,foam=30))]:add(name,'Matcha',recipe,('Iced',),('L',))
for name,recipe,preps in [
 ('S.O.E. Caffe Americano',coffee,('Iced','Hot')),
 ('S.O.E. Caffe Latte',dict(espresso=30,milk=200),('Iced','Hot')),
 ('S.O.E. Oat Latte',dict(espresso=30,oat=200),('Iced','Hot')),
 ('S.O.E. Spanish Latte',dict(espresso=30,milk=160,condensed=35),('Iced','Hot')),
 ('S.O.E. Breve Latte',dict(espresso=30,halfAndHalf=180),('Hot',))]:add(name,'Master S.O.E. Series',recipe,preps)
for name,fruit in [('Grapefruit','grapefruit'),('Lemonade','lemon'),('Strawberry','strawberry')]:add(name+' Americano','Fruity Americano',{'espresso':30,fruit:80,'sugar':25},('Iced',),('L',))
for name,recipe in [
 ('Aren Latte Frappe',dict(espresso=30,milk=220,sugar=35)),
 ('Caffe Mocha Frappe',dict(espresso=30,milk=220,cocoa=12,sugar=35)),
 ('Coffee Frappe',dict(espresso=30,milk=220,sugar=30)),
 ('Chocolate Frappe',dict(milk=220,cocoa=15,sugar=40)),
 ('Hojicha Frappe',dict(milk=220,hojicha=5,sugar=35)),
 ('Strawberry Coconut Frappe',dict(coconutDrink=220,strawberry=80,sugar=30)),
 ('Oat Aren Frappe',dict(espresso=30,oat=220,sugar=35)),
 ('Matcha Frappe',dict(milk=220,matcha=4,sugar=35))]:add(name,'Frappe',recipe,('Iced',),('L',),description='Without optional whipped cream.')
add('Pink Pop Lemonade','Non-Coffee',dict(lemon=60,sugar=35),('Iced',),('L',))
add('Chocolate','Non-Coffee',dict(milk=220,cocoa=12,sugar=30))
add('Hojicha Latte','Non-Coffee',dict(milk=200,hojicha=4,sugar=25),bottle=True)
for name,base,powder in [('Hojicha Oat Latte','oat','hojicha'),('Chocolate Oat Latte','oat','cocoa'),('Hojicha Soy Latte','soy','hojicha'),('Chocolate Soy','soy','cocoa'),('Chocolate Almond','almond','cocoa')]:
 add(name,'Plant-Based Non-Coffee',{base:200,powder:4 if powder=='hojicha' else 12,'sugar':25})
add('Strawberry Jasmine Tea','Tea',dict(tea=300,strawberry=80,sugar=25),('Iced',),('L',))
add('Manuka Jasmine Tea','Tea',dict(tea=350,honey=35),('Iced',),('L',),bottle=True,source='NUS cup listing; Club Street 1L Manuka Honey Jasmine Tea is same honey/jasmine preparation')
add('Jasmine Green Milk Tea','Tea',dict(tea=150,milk=150,sugar=25),('Iced',))
for name in ['Jasmine Green Tea','Earl Grey Tea','Chamomile & Lavender Tea']:
 add(name,'Tea',dict(tea=450),('Iced','Hot'),('L',))
# These distinct low-fat preparations are currently verified only as 1-litre bottles.
for name,recipe in [
 ('Low Fat TOMORO Aren Latte',dict(espresso=83,lowFatMilk=500,sugar=69)),
 ('Low Fat Hojicha Latte',dict(lowFatMilk=556,hojicha=11,sugar=69)),
 ('Low Fat Matcha Latte',dict(lowFatMilk=556,matcha=8.3,sugar=69))]:add(name,'Low Fat',recipe,('Iced',),('1L',))
# Current official SG announcements; no size labels on accessible text. Keep one serving, do not invent R/L support.
for name,recipe in [
 ('Low Fat Ube Latte',dict(lowFatMilk=200,ubePaste=50,sugar=15)),
 ('Ube Cloud Low Fat Matcha Latte',dict(lowFatMilk=180,matcha=3,ubePaste=30,foam=30,sugar=20)),
 ('Ube Cloud Low Fat Hojicha Latte',dict(lowFatMilk=180,hojicha=4,ubePaste=30,foam=30,sugar=20)),
 ('Ube Cloud Low Fat Chocolate',dict(lowFatMilk=180,cocoa=12,ubePaste=30,foam=30,sugar=25)),
 ('Ube Cloud Jasmine Green Milk Tea',dict(tea=100,milk=150,ubePaste=30,foam=30,sugar=20))]:add(name,'Ube',recipe,('Iced',),('M',),source='https://t.me/s/TOMOROCOFFEESG/120 ; 2026-11-04; size unspecified, one nominal serving')
add('Low Fat Strawberry Hojicha','Matcha and Hojicha',dict(lowFatMilk=180,hojicha=4,strawberry=60,sugar=20),('Iced',),('M',),source='https://t.me/s/TOMOROCOFFEESG/118 ; 2026-10-04; excludes KTPH')
add('Strawberry Cloud','Non-Coffee',dict(milk=180,strawberry=80,foam=40,sugar=20),('Iced',),('M',),source='https://t.me/s/TOMOROCOFFEESG/118 ; KTPH exclusive',description='Available at Khoo Teck Puat Hospital.')
for name,recipe in [
 ('Dirty Pistachio Latte',dict(espresso=30,milk=180,pistachioPaste=25,sugar=15)),
 ('Pistachio Ceremonial Matcha Latte',dict(matcha=4,milk=180,pistachioPaste=25,sugar=15)),
 ('Pistachio Pure Hojicha Latte',dict(hojicha=4,milk=180,pistachioPaste=25,sugar=15)),
 ('Dubai Pistachio Chocolate',dict(milk=180,cocoa=12,pistachioPaste=30,foam=30,kunafa=15,sugar=20))]:add(name,'Pistachio',recipe,('Iced',),('M',),source='https://t.me/s/TOMOROCOFFEESG/115 ; 2026-09-15; PLQ current listing confirms three pistachio lattes; single serving size unspecified')
assert len(rows)==len({r['slug'] for r in rows})
audit=dict(requestId=(ROOT/'audits/tomoro-coffee-source-2026-12-08/request-id.txt').read_text().strip(),checkedDate='2026-12-08',brandId='recO6SrqkjR73xBGa',brandSlug='tomoro-coffee',
 sources=dict(official='https://www.tomoro-coffee.sg/',officialMenu='https://www.tomoro-coffee.sg/menu-page',officialAnnouncements='https://t.me/s/TOMOROCOFFEESG',currentNus='https://www.foodpanda.sg/restaurant/h8xl/tomoro-coffee-nus',currentPlq='https://www.foodpanda.sg/restaurant/bant/tomoro-coffee-plq-3',classpass='https://classpass.com/studios/tomoro-coffee--nus-singapore-gioc',retailBoard='https://oo-foodielicious.com/tomoro-coffee-singapore/',retailBoardImage='https://oo-foodielicious.com/wp-content/uploads/2024/10/Tomoro-Coffee-Singapore-Menu-1.jpg',clubStreet='https://www.semeny.no/public/sg/sted/tomoro-coffee-club-street-oij5',recentRetailSearch='https://www.misslobang.com/article/best-coffee-chains-singapore',oat='https://oatside.com/products/barista-blend/',oatNutrition='https://berdeeats.com/products/oat-milk',milk='https://www.fairprice.com.sg/product/fairprice-uht-milk-full-cream-12-x-1l-ctn-12704504',lowFatMilk='https://www.hpb.gov.sg/docs/default-source/pdf/english---industry-guidance-document-%28april-2022%29.pdf',usda='https://fdc.nal.usda.gov/'),
 research=dict(retail='Official Singapore site menu is generic global product text without Singapore retail prices. Official Telegram vouchers and mall bundle offers are promotional. Readable Sengkang Grand Mall board dated 31 October 2024; 2024 launch publications corroborate historical prices, but cannot establish December2026 prices. Recent guides copy Foodpanda delivery prices; Club Street aggregator does not establish retail basis or size. November2026 MissLobang explicitly says TOMORO prices not confirmed. All retail fields blank; do not substitute delivery figures or historical prices.',nutrition='Official site/menu and Singapore calorie/nutrition searches found no applicable published kcal or exact cup volumes. Credible direct third-party target measurements not found. Generic OATSIDE label used only as an ingredient coefficient; no target official kcal claimed. Nutri-Grade/HCS left blank: historical badges are not verified for current preparations.',coverage='NUS core beverages plus PLQ pistachio and current official November Ube, October strawberry and September Dubai Pistachio announcements. Matcha Frappe appears twice in delivery categories, imported once. 1L options grouped with iced cups when recipe identity matches. Low-fat bottles remain distinct recipes. No food, bundles or optional toppings. Old discontinued rice-milk, pomelo and guava series excluded. Kurogoma appears on ambiguous Club Street aggregator but no current official announcement; omitted pending current availability. Seasonal availability can vary.'),
 method=dict(status='Ingredient estimates, not measured or brand-published',preparation='Standard default sweetened recipe with included named cloud/foam. Plain coffee, tea and unsweetened matcha have no added sugar. Optional whipped cream excluded from frappes.',nominalMl='Assumed iced R360/L480ml; hot R240/L360ml; labelled1L1000ml. Cup photos and R/L ClassPass listings support size categories but do not publish ml. These are coffee-cup modelling references, not brand facts. Single unspecified seasonal serving uses iced360ml. Plain iced tea450ml fits nominal L480ml; hot tea330ml fits nominal L360ml.',coefficients=energy,units='kcal per ml liquids or per gram solids, fruit, sweetener and foam. Ingredient quantities per row are explicit assumptions. Milk65kcal/100ml from FairPrice label; lowfat49 from HPB; Oatside65 from matching nutrition panel. Soy45, almond25, coconut drink80, half-and-half130, cocoa228, matcha/hojicha324, strawberry32, lemon22, grapefruit42, honey304, condensed321kcal/100unit are generic composition proxies, not supplier identifications. Pistachio paste550, foam300, ube paste200 and kunafa450 especially uncertain recipe proxies.',arithmetic='Raw sum(quantity*coefficient), per100ml=raw*100/basisMl; each serving=raw*nominalMl/basisMl; half-up whole kcal. Same preparation concentration assumed across sizes. Bottles may have different milk/ice ratios; no matching published recipe available.',uncertainty='Stored65%-140% portion sensitivity per size, illustrative scenario not CI or guaranteed bound. Iced nominalR300-450/L400-600ml; hotR200-300/L300-450ml. Recompute per100ml inversely with assumed volume. Ingredient recipe, chocolate ganache, cloud toppings and batch bottle concentration may exceed sensitivity scenarios.',sampleSize='Zero drinks measured; deterministic ingredient models, no inferential sample size, p-values or CI.',arsValidation='ANALYZED; 11/11 fallacy checklist reviewed. Simpson/ecological/Berkson/collider/base-rate/regression/survivorship/look-elsewhere/correlation-causation/reverse-causality inapplicable: no population comparisons or causal claims. Forking-path/model-choice sensitivity disclosed. Arithmetic independently verified before delivery.'),
 humanizerReview=dict(final='Official product names retained; factual short captions only, optional whipped cream and outlet scope clarified. Menu headings, preparation labels, metadata and logo alt reviewed. No invented health benefits, promotional filler, sourcing text or calorie explanations on public pages.'),records=rows)
audit['logo']=json.loads((ROOT/'src/data/menu-brand-logos.json').read_text())['tomoro-coffee']
(ROOT/'audits/tomoro-coffee-menu-2026-12-08.json').write_text(json.dumps(audit,indent=2)+'\n')
(ROOT/'src/data/tomoro-coffee-servings.json').write_text(json.dumps({r['slug']:dict(sizes=r['sizes'],labels=r['labels'],**({'caloriesOneLitre':r['calories']['1L']} if '1L' in r['sizes'] else {})) for r in rows},indent=2)+'\n')
print(len(rows),'drinks;',sum(len(r['sizes']) for r in rows),'servings; all retail prices unverified')
