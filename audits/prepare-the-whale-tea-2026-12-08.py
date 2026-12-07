"""Reproduce the proposed import; ingredient portions are models, not brand recipes."""
import json
import re
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
rows = []
energy = dict(tea=.004, sugar=4, lowFatMilk=.49, milk=.652, creamer=5.46,
              dryTapioca=3.58, honey=3.04, avocado=1.6, mango=.6, peach=.39,
              grapefruit=.42, passionfruit=.97, lemon=.29, tomato=.18,
              pistachio=5.6, cheeseFoam=2.5, jelly=.6, plumPreserve=2,
              citronPreserve=2.5, cookedPeachGum=.2, riceWine=1.2)

def add(name, category, prices, grade, recipe, description=None, source='official-menu.pdf, page 1'):
    slug = re.sub('[^a-z0-9]+', '-', name.lower()).strip('-') + '-the-whale-tea'
    raw = sum(Decimal(str(q))*Decimal(str(energy[k])) for k,q in recipe.items())
    rounding = lambda n: str(n.quantize(Decimal('1'), rounding=ROUND_HALF_UP))
    sizes = list(prices)
    rows.append(dict(name=name, slug=slug, category=category, prices=prices, sizes=sizes,
                     grade=grade, description=description, source=source,
                     recipeAt500ml=recipe, raw500mlKcal=str(raw), basis='estimated',
                     caloriesPer100ml=rounding(raw/5),
                     caloriesM=rounding(raw) if 'M' in sizes else None,
                     caloriesL=rounding(raw*Decimal('1.4')) if 'L' in sizes else None,
                     sensitivity500mlKcal=[rounding(raw*Decimal('.65')),rounding(raw*Decimal('1.4'))]))

rl=lambda a,b: {'M':a,'L':b}
add('Flaming Brown Sugar','Brown Sugar Series',{'L':7.8},'C',dict(milk=250,sugar=30,dryTapioca=22,cheeseFoam=35))
add('Brown Sugar Boba Milk','Brown Sugar Series',rl(5.8,6.9),'C',dict(milk=250,sugar=30,dryTapioca=22))
for tea in ['Classic','Roasted Oolong','Earl Grey']:
    add('Brown Sugar '+tea+' Latte','Brown Sugar Series',rl(6.1,7.5),'C',dict(tea=220,milk=200,sugar=30,dryTapioca=22))
    add('Brown Sugar '+tea+' Milk Tea','Brown Sugar Series',rl(5.8,6.9),'D',dict(tea=250,creamer=30,sugar=30,dryTapioca=22))
add('Brown Sugar Avocado','Brown Sugar Series',rl(5.8,6.9),'C',dict(avocado=90,milk=150,sugar=30))
for name, prices, recipe in [
    ('Perfect Grapefruit Tea',{'L':5.9},dict(tea=300,grapefruit=100,sugar=30)),
    ('Perfect Passionfruit Tea',{'L':5.9},dict(tea=300,passionfruit=60,sugar=30)),
    ('Perfect Avocado',rl(8.2,9.9),dict(avocado=120,milk=150,sugar=25)),
    ('Fresh Peach Oolong',rl(4.9,6.2),dict(tea=300,peach=100,sugar=30)),
    ('Snowy Peach Oolong',rl(5.2,6.5),dict(tea=300,peach=100,sugar=30,cheeseFoam=30)),
    ('Fresh Mango Tea',rl(4.8,6.1),dict(tea=300,mango=100,sugar=30))]:
    add(name,'Fruit Tea Series',prices,'C',recipe)
add('Camellia Oolong Rose','Camellia Series',rl(5.5,6.8),'C',dict(tea=300,sugar=25,jelly=50))
add('Camellia Oolong Tea','Camellia Series',rl(5.2,6.4),'B',dict(tea=350,sugar=25))
add('Gardenia Flower Bloom','Gardenia Series',rl(5.5,6.7),'B',dict(tea=300,sugar=25,jelly=60,cookedPeachGum=30))
add('Wild Gardenia Latte','Gardenia Series',rl(5.5,6.7),'C',dict(tea=200,lowFatMilk=200,sugar=25,jelly=60))
for tea in ['Premium Jin Guan Yin','White Peach Oolong','Camellia Oolong','Premium Dong Ding','Signature Classic','Royal Earl Grey','Jasmine Green Tea','Roasted Oolong','Tie Guan Yin']:
    premium=tea in ['Premium Jin Guan Yin','White Peach Oolong','Camellia Oolong','Premium Dong Ding']
    add(tea+' Latte','Low Fat Fresh Milk Tea',rl(5.5,6.9) if premium else rl(4.7,6.1),'B',dict(tea=220,lowFatMilk=200,sugar=25))
for tea in ['Classic','Earl Grey','Charcoal Roasted']:
    add(tea+' Pearl Milk Tea','Pearl Milk Tea',rl(4.8,6.2),'C',dict(tea=250,creamer=25,sugar=25,dryTapioca=20))
for tea in ['Premium Dong Ding Oolong','Golden Jin Xuan','Four Seasons Green Tea','Tie Guan Yin','Jasmine Green Tea','Osmanthus Green Tea']:
    add(tea,'Award Tea',rl(3.6,4.6),'B',dict(tea=350,sugar=25))
for name,prices,recipe,grade in [
    ('Korean Citron Juice',rl(3.6,4.6),dict(citronPreserve=60),'B'),
    ('Korean Citron Mint',rl(5.5,6.9),dict(citronPreserve=60,sugar=10),'C'),
    ('Korean Citron Lemon',rl(4.7,6.1),dict(citronPreserve=60,lemon=40,sugar=10),'C')]:
    add(name,'Caffeine Free',prices,grade,recipe)
for name,prices,recipe in [
    ('Dark Plum Flower Tea',rl(4.6,5.8),dict(tea=300,plumPreserve=50,sugar=20)),
    ('Dark Plum Flower Mint Tea',rl(5.7,6.9),dict(tea=300,plumPreserve=50,sugar=20)),
    ('Dark Plum Tomato Tea',rl(5.7,6.9),dict(tea=250,plumPreserve=50,tomato=80,sugar=20))]:
    add(name,'Dark Plum Flower Tea Series',prices,'C',recipe)
for name,grade,recipe in [
    ('Passion Fruit Lava','C',dict(tea=300,passionfruit=60,sugar=25,cookedPeachGum=60)),
    ('Grapefruit Lava','B',dict(tea=300,grapefruit=100,sugar=25,cookedPeachGum=60)),
    ('Hawthorn Slimming Tea','C',dict(tea=300,plumPreserve=60,sugar=25,cookedPeachGum=60))]:
    add(name,'Peach Gum Tea',{'L':6.6},grade,recipe,'With peach gum. The brand advises against this drink during pregnancy and for children under 3.')
for tea in ['Camellia Oolong','Jin Guan Yin']:
    add('Pistachio '+tea,'Pistachio Series',{'M':7.9},'C',dict(tea=200,milk=180,pistachio=25,sugar=25),source='official-menu.pdf p1; official Pistachio Jin Guan Yin profile resolves duplicated PDF name')
for name,prices,recipe,grade in [
    ('Osmanthus Honey Green Tea',rl(4,5.2),dict(tea=350,honey=35),'B'),
    ('Osmanthus Honey Fresh Lemon',rl(4.9,6.2),dict(tea=300,honey=35,lemon=40),'C'),
    ('Osmanthus Honey Fresh Grapefruit',rl(4.9,6.2),dict(tea=300,honey=35,grapefruit=100),'B')]:
    add(name,'Osmanthus Green Tea Series',prices,grade,recipe)
for name,price in [('Lychee BiLuoChun',8.9),('Orchid BiLuoChun',7.9),('Green Tea BiLuoChun',7.9)]:
    add(name,'Fermented Rice Wine',{'M':price},'C',dict(tea=250,riceWine=150), 'Tea with fermented rice wine. The brand advises against this drink during pregnancy and for children under 3.')
for tea in ['Dong Ding Oolong Tea','Golden Jin Xuan','Four Seasons Green Tea','Tie Guan Yin','Jasmine Green Tea']:
    add('Honey '+tea,'Honey Series',rl(4.3,5.6),'C',dict(tea=350,honey=35))
for name,prices,recipe,source in [
    ('Imperial Long Jin',rl(None,None),dict(tea=350,sugar=12.5),'official tea profile; no verified retail price'),
    ('Long Jin Wan Shou Ju',rl(5.9,7.3),dict(tea=300,sugar=12.5,jelly=60),'100AM photographed Long Jin board; photo date unknown; current official profile confirms drink'),
    ('Latte Long Jin',rl(6.9,8.3),dict(tea=200,lowFatMilk=200,sugar=12.5,jelly=60),'100AM photographed Long Jin board; photo date unknown; current official profile confirms included jelly')]:
    add(name,'Long Jin Series',prices,None,recipe,source=source)

add('Gardenia Floral Tea','Gardenia Series',rl(None,None),None,dict(tea=300,sugar=25,jelly=60),source='current official Gardenia Floral Tea profile; distinct from Flower Bloom with peach gum; sizes inferred from same series; retail prices unverified')

audit=dict(requestId='01a25159-521f-7d81-b9ec-c7093fa5c527:the-whale-tea-menu',checkedDate='2026-12-08',brandId='recpEXqvGxcUMVAxW',brandSlug='the-whale-tea',
 sources=dict(officialMenu='https://thewhaletea.com.sg/wp-content/uploads/2026/07/62-x-36cm_Whale-Tea-Screen-Menu-Vectorized.pdf',
 menu='https://thewhaletea.com.sg/menu/',longJinBoard='https://makansouth.com/shop/the-whale-tea-sg-100-am-mall',
 pistachio='https://thewhaletea.com.sg/tea/pistachio-jin-guan-yin/',
 lowFatMilk='https://www.hpb.gov.sg/docs/default-source/pdf/english---industry-guidance-document-%28april-2022%29.pdf',
 milk='https://www.fairprice.com.sg/product/fairprice-uht-milk-full-cream-12-x-1l-ctn-12704504',
 creamer='https://www.nestle-family.com/en/products/nestle-coffee-mate-original'),
 research=dict(retail='Official Singapore in-store screen menu linked from current site; PDF upload July2026, no printed date. Retail price basis; no delivery prices. Long Jin board from 100AM has unknown photo date and outlet-specific prices; no plain Imperial price found after official/third-party searches. Menu guides with approximate old prices and copied delivery prices rejected.',
 nutrition='Official menu, profiles and Singapore nutrition/calorie searches found grades but no matching published kcal or volumes; no credible matching third-party measured calorie totals found. Overseas recipes, Nutri-Grade sugar and unsupported menu-site figures not used as kcal. Ingredient models used throughout.',
 reconciliation='PDF multiple tea choices are individual preparations. PDF repeats Pistachio Camellia twice: official profile and home page identify second Jin Guan Yin. PDF Brown Sugar Latte and Milk Tea list Classic/Roasted/Earl Grey: three variants each. Green Tea BiLuoChun retained from PDF, distinct from plain Osmanthus. Three current Long Jin profiles added. Optional cheese foam and toppings not standalone drinks. Gardenia Floral Tea current profile is distinct from Flower Bloom with peach gum; included with blank retail prices and inferred same-series R/L serving support.'),
 method=dict(preparation='Standard iced sweetened preparation with included toppings; Long Jin uses midpoint 12.5g sugar for official 0-25% recommendation. No optional toppings. Exact brand portions unavailable.',
 nominalMl=dict(M=500,L=700),volumeBasis='Assumed nominal reference volumes from relative regular/large sealed cups in official menu images; not published brand facts. Sensitivity R450-600ml and L600-800ml affects per100ml and size scaling. M Airtable field means Regular.',
 energyPerUnit=energy,units='g solids/preserves/foam; ml tea/milk; kcal per unit. Dry tapioca20g models roughly50-60g cooked pearls. Fruit coefficients and jelly/preserves/foam/rice-wine are generic food composition proxies; not measurements of brand ingredients. Hawthorn uses sweetened fruit-preserve proxy. Rice wine alcohol/residual carbohydrate especially uncertain.',
 sourceCoefficients='HPB low-fat milk49kcal/100ml; FairPrice milk163kcal/250ml; Nestle creamer546kcal/100g. Sugar4kcal/g. Other coefficients generic composition proxies inherited from prior audited ingredient models; supplier brands not asserted. Plain tea .4kcal/100ml. Honey304, pistachio560, avocado160 kcal/100g reference values.',
 arithmetic='Sum quantity*coefficient at nominal500ml; per100ml raw/5; L raw*1.4. Round half up to whole kcal. No directly published target kcal overwritten.',
 uncertainty='65%-140% ingredient portion sensitivity stored per drink at500ml; illustrative scenario, not CI or guaranteed bound. Milk/creamer substitutions, ice displacement, fermented rice wine recipe and topping portions can exceed it.',
 sampleSize='Zero drinks measured; deterministic recipe models, no inferential sample size or CI.',
 arsValidation='ANALYZED. 11/11 fallacy types reviewed: aggregation/ecological, selection/collider, base rate, regression, attrition, multiple testing and causality inapplicable to these deterministic ingredient models; model choice and volume uncertainty disclosed. Independently rerun arithmetic before publishing.'),
 humanizerReview=dict(draft='Concise official names and category labels; no copied marketing or mismatched flavour descriptions.',antiAiPass='Corrected Clasic/Eark/Osmanthum spelling, expanded tea alternatives, replaced health-claim category with Peach Gum Tea; retained product name Hawthorn Slimming Tea without endorsing claim.',final='Reviewed all names, warnings, size headings, metadata and The Whale Tea logo alt. No invented experiences, nutrition claims or certifications.'),
 records=rows)
(ROOT/'audits/the-whale-tea-menu-2026-12-08.json').write_text(json.dumps(audit,indent=2)+'\n')
(ROOT/'src/data/the-whale-tea-servings.json').write_text(json.dumps({r['slug']:{'sizes':r['sizes']} for r in rows},indent=2)+'\n')
print(f'{len(rows)} drinks; {sum(p is None for r in rows for p in r["prices"].values())} missing size prices')
