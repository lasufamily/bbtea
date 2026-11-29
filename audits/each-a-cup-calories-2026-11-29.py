import json, hashlib
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
D=lambda x:Decimal(str(x))
proxy=json.load(open('audits/each-a-cup-calorie-proxies-2026-11-29.json'))
byname={r['name']:r for r in proxy['drinks']}
def p(name, zero=False, factor=1):
 r=byname[name]; value=r['kcalAtZeroAddedSugar' if zero else 'kcalAt50PercentSugar']
 return {'label':name,'source':'playmade','amount':str(factor),'basis':1,'energyKcal':str(value),'donorServingMl':r['donorServingMl'],'donorSugarLevel':0 if zero else 50}
def c(label,source,amount,kcal,basis=100):return {'label':label,'source':source,'amount':str(amount),'basis':basis,'energyKcal':str(kcal)}
def sugar(g):return c('Assumed sucrose equivalent','fao',g,4,1)
mt=lambda:p('Queen Jasmine Green Milk Tea')
tea=lambda:p('Queen Jasmine Green Tea')
lychee=lambda:p('Lychee Green/Dong Ding Tea')
pearl=lambda:c('Included tapioca pearl scoop','alvernia',1,156,1)
aiyu=lambda:c('Included ai-yu scoop','alvernia',1,45,1)
milk=lambda ml:c('Fresh dairy milk proxy','milk',ml,65)
jelly=lambda:c('Included jelly scoop, herbal jelly proxy','alvernia',1,57,1)
recipes={}
def add(names,components):
 for name in names.split('|'):recipes[name]=components
add('Alisan Tea|Black Tea|Oolong Green Tea|Rooibos Tea', [tea()])
add('Pu-Er Chrysanthemum Tea',[p('Chrysanthemum Tea')])
add('Peach Oolong Tea',[p('White Peach Oolong Tea')])
add('Osmanthus Honey Green Tea|Honey Green Tea',[p('Honey Queen Jasmine Green Tea')])
add('Fresh Lemon Earl Grey|Fresh Lemon Green Tea',[tea(),c('Fresh lemon juice','fruit',20,22)])
add('Peach Melon Tea|Rose Lychee Black Tea|Grape Red Tea|Green Apple Green Tea|Peach Red Tea',[lychee()])
add('Strawberry Red Tea',[p('Fresh Strawberry Black Tea')])
add('Golden Buckwheat Tea with Aloe Vera',[tea(),c('Included aloe scoop','alvernia',1,31,1)])
add('Honey Lemon with Ai-Yu',[p('Fresh Honey Lemon'),aiyu()])
add('Purple Plum Tea with Ai-Yu',[p('Yuzu Queen Jasmine Green Tea'),aiyu()])
add('Citron Lemon with Basil Seeds',[p('Yuzu Queen Jasmine Green Tea'),c('Basil seeds, dry chia seed composition proxy','seeds',5,486)])
add('Fresh Grapefruit Green Tea',[p('Grapefruit Queen Jasmine Green Tea')])
add('Fresh Passion Fruit Green Tea|Fresh Passion Lime Amber Tea|Fresh Plum Green Tea|Fresh Plum Lime Juice|Korean Citron Juice',[p('Yuzu Queen Jasmine Green Tea')])
add('Fresh Passion Lime Lychee Green Tea',[lychee(),c('Lemon/lime juice proxy','fruit',20,22)])
add('Yakult Green Tea',[p('Yakult Queen Jasmine Green Tea')])
add('Yakult Lemon Green Tea',[p('Yakult Queen Jasmine Green Tea'),c('Lemon juice','fruit',20,22)])
add('Yakult Apple Jelly Green Tea',[p('Yakult Queen Jasmine Green Tea'),jelly()])
add('Pearl Milk Tea|Earl Grey Pearl Milk Tea|Jasmine Pearl Milk Tea',[mt(),pearl()])
add('Oolong Milk Tea|Roasted Milk Tea',[p('Dong Ding Oolong Milk Tea')])
add('Brown Sugar Pearl Milk Tea',[p('Brown Sugar Milk Tea'),pearl()])
add('Caramel / Hazelnut Milk Tea',[p('Hazelnut Milk Tea')])
add('Honey Milk Tea',[p('Honey Queen Jasmine Green Milk Tea')])
add('Honeydew Milk Tea|Mango Milk Tea',[p('Lychee Milk Tea')])
add('Chocolate Milk Tea',[mt(),p('Cocoa',True,factor=D('0.5'))])
add('Taro Milk Tea',[mt(),c('Taro puree proxy','taro',60,141),sugar(10)])
add('Azuki Brown Rice Pearl Milk Tea',[mt(),pearl(),c('Cooked azuki beans','azuki',50,128),sugar(10)])
add('Three Gems',[mt(),c('Partial pearl scoop','alvernia',D('0.5'),156,1),c('Partial jelly scoop','alvernia',D('0.5'),57,1),c('Pudding topping, assumed egg pudding scoop','alvernia',D('0.5'),89,1)])
add('Chocolate Ice',[p('Cocoa')])
add('Chocolate Oreo',[p('Cocoa'),c('Oreo topping scoop','alvernia',1,116,1)])
add('Oreo Crush',[mt(),c('Oreo topping scoop','alvernia',1,116,1)])
add('Milk Tea Ice',[mt()])
add('Taro Ice',[mt(),c('Taro puree proxy','taro',60,141),sugar(10)])
add('Azuki Bean Extreme',[milk(200),c('Cooked azuki beans','azuki',100,128),sugar(20)])
# Recipe below is on a notional 500ml basis; only actual sold sizes receive cup fields.
add('Avocado Fresh Milk',[milk(250),c('Raw avocado pulp','avocado',100,160),sugar(20)])
add('Coconut Smoothie',[c('Mr Coconut signature shake proxy','coconut',500,53)])
add('Strawberry Coconut',[c('Mr Coconut signature shake proxy','coconut',500,53),p('Fresh Strawberry Black Tea',True,factor=D('0.5'))])
add('Mango Passion Pop Smoothie',[p('Mango Smoothie'),c('Popping boba, water chestnut supplier proxy','chestnut',50,D(524)/D('4.184'))])
add('Caramel / Hazelnut Coffee',[p('Hazelnut Milk Tea'),c('Black coffee infusion, negligible-energy proxy','coffee',1,2,1)])
add('Mocha Coffee',[p('Cocoa'),c('Black coffee infusion','coffee',1,2,1)])
add('Peppermint Coffee',[mt(),c('Mint syrup, MONIN manufacturer specification','mint',30,307),c('Black coffee infusion','coffee',1,2,1)])
for flavour in ['Blue Coral','Grape','Green Apple','Honeydew','Lychee','Mango','Passion Fruit','Peach','Peppermint','Strawberry']:
 if flavour=='Mango': base=[p('Mango Queen Jasmine Green Tea',True),sugar(20)]
 elif flavour=='Strawberry': base=[p('Fresh Strawberry Black Tea',True),sugar(20)]
 elif flavour=='Peach': base=[c('Peach fruit preparation','peach',50,313),sugar(20)]
 elif flavour=='Peppermint':base=[c('Mint syrup','mint',50,307),sugar(20)]
 elif flavour=='Blue Coral':base=[c('Flavoured syrup, green mint energy-density proxy','mint',50,307),sugar(20)]
 else:base=[p('Lychee Green/Dong Ding Tea',True),sugar(20)]
 recipes[flavour+' (Ice Blend)']=base
 recipes[flavour+' (Smoothie Sunrise)']=base+[milk(100)]
 # Cultured dairy smoothie family proxy; fruit-specific recipes unknown.
 recipes[flavour+' (Sunrise (Fruit Yogurt Blend))']=[p('Mango Yoghurt Protein Smoothie')]
# These are evaluated on a 500ml reference basis, doubled for the 1L serving.
add('Blue Lagoon',[c('Flavoured syrup, manufacturer mint syrup energy-density proxy','mint',50,307)])
add('Peachy',[c('Peach fruit preparation','peach',50,313)])
add('Old School Plum Juice',[p('Yuzu Queen Jasmine Green Tea')])
add('Winter Melon Bliss',[c('Winter melon syrup sugar solids equivalent, assumed40g','fao',40,4,1)])
add('Strawberry Jelly Fresh Grapefruit Juice',[p('Grapefruit Queen Jasmine Green Tea'),jelly()])
add('Taiwan Fresh Fruit Sling',[p('Mango Queen Jasmine Green Tea'),c('Mixed fruit pulp, mango nutrition proxy','fruit',50,60)])
original=json.load(open('audits/each-a-cup-menu-2026-11-29.json'))
prior=json.load(open('audits/itea-calories-2026-11-29.json'))
sources={k:v for k,v in prior['sources'].items() if k in ['alvernia','fruit','coconut','chestnut','milk','peach','taro']}
sources.update({'playmade':{'url':proxy['source'],'authority':proxy['authority'],'snapshotSha256':'a3567850db07a075f68355e4ae2eea3bac3098f95f8265513367b52cbbd886f7'},'fao':{'url':'https://www.fao.org/4/y5022e/y5022e04.htm','kcalPerGSucrose':4},'mint':{'url':'https://www.sephra.com/Media/PDF%20Spec%20Sheets/Monin/Spec-Sheet-Monin-Syrup-Green-Mint.pdf','kcalPer100ml':307},'avocado':{'url':'https://www.ars.usda.gov/ARSUserFiles/80400525/Data/SR27/reports/sr27fg09.pdf','kcalPer100g':160},'azuki':{'url':'https://seenergyfoods.com/products/beans/adzuki-beans/','kcalPer100g':128},'seeds':{'url':'https://www.ars.usda.gov/ARSUserFiles/80400525/Data/SR27/reports/sr27fg12.pdf','role':'Dried chia seeds486kcal/100g as basil-seed composition proxy'},'coffee':{'url':'https://www.ars.usda.gov/ARSUserFiles/80400525/Data/SR27/reports/sr27fg14.pdf','role':'Brewed coffee approximately2kcal/cup'}})
def rounded(x,places='1'):return format(x.quantize(D(places),rounding=ROUND_HALF_UP),'f').rstrip('0').rstrip('.') if places!='1' else str(x.quantize(D(places),rounding=ROUND_HALF_UP))
items=[]
assert len(recipes)==93,(len(recipes),set(recipes)-{r['name'] for r in original['records']})
for r in original['records']:
 comps=recipes[r['name']]
 energy=sum(D(c['amount'])*D(c['energyKcal'])/D(c['basis']) for c in comps)
 fields={'fldN4zstqWe07gjSe':rounded(energy/5,'0.1')}
 if 'medium' in r['officialPrices']:fields['fldLrw0evtwSf4IyM']=rounded(energy)
 if 'large' in r['officialPrices']:fields['fldJR3stkFoVh1ATp']=rounded(energy*D('1.4'))
 items.append({'recordId':r['recordId'],'name':r['name'],'slug':r['slug'],'source':r['source'],'status':'estimated','components':comps,'energyPer500mlReferenceUnrounded':str(energy),'fields':fields,'estimated1Lkcal':rounded(energy*2) if r['fields'].get('fldn7vAQndMsWWaQG') else None,'sensitivity500ml':{'low25Percent':rounded(energy*D('.75')),'high25Percent':rounded(energy*D('1.25'))}})
result={'requestId':'0748fac3-e834-49f5-89ef-f1d3850ef567','brand':'Each A Cup','checkedAt':'2026-11-29','sources':sources,'officialSearch':{'urls':['https://www.each-a-cup.com/products/','https://www.each-a-cup.com/product/pearl-milk-tea/','https://www.each-a-cup.com/product/three-gems/'],'result':'No matching brand-published energy or measured M/L volumes located. Third party calorie tables without traceable measurements rejected; third party sugar chart is not energy data.'},'method':{'authorization':'Owner confirmed Each A Cup; best research/calculation estimates explicitly requested.','preparation':'Reference50% added sugar where donor permits; intrinsic sugar and fixed recipes retained. Included toppings counted once, no optional extras. Donor whole Medium recipe transferred to nominal500ml regular-ice target; L scales1.4.','servings':'M500ml and L700ml are modelling assumptions, not verified Each A Cup volumes. Per100ml includes nominal cup volume/regular ice. Only sold sizes get cup fields; six Exclusive1000CC rows receive per100ml and derived1L display, never fictitious M/L values.','equations':'Energy=sum(component amount * kcal / basis); per100ml=reference/5; L=reference*1.4; 1L=reference*2. Decimal ROUND_HALF_UP: whole cup kcal, one decimal per100ml.','proxyLimitations':'Recipe-family analogues only: lychee for grape/apple/honeydew, yuzu for passion/plum/citron, mint energy density for blue syrups, mango cultured dairy smoothie for all fruit yogurt blends, chia for basil seeds, fresh taro for taro preparations. Supplier brands and portions are assumptions. Coffee proxy lacks measured Each A Cup creamer/syrup ratios.','uncertainty':'No measured target cups(n=0);93 deterministic recipes, not a sampling study. Scenario +/-25% ingredient portions is a sensitivity illustration, not a confidence interval or guaranteed error bound. No total energy inferred solely from sugar percentages or Nutri-Grade.','statisticsValidation':'ARS experiment-agent validate applied proportionately: units, equations, serving eligibility, rounding and all93 recipe mappings reviewed;11 fallacy types checked, none of the inferential/causal claims made. Cross-brand transport and ingredient quantities remain uncertain.','aiDisclosure':'AI-assisted research and deterministic recipe modelling; no values are official Each A Cup nutrition.'},'humanizerFinal':'Requested explanatory paragraphs and anchor removed. Added only short Estimated calorie labels and1litre serving label; reviewed for factual accuracy and plain wording before push.','items':items}
Path('audits/each-a-cup-calories-2026-11-29.json').write_text(json.dumps(result,indent=2)+'\n')
print('Prepared',len(items),'recipes;',sum(len(i['fields']) for i in items),'numeric cells')
