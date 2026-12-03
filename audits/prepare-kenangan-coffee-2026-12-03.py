"""Reproduce the import manifest from the saved official menu and explicit models."""
import json
import re
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
raw = json.loads((ROOT / 'audits/kenangan-coffee-source-2026-12-03/official-menu.json').read_text())
energy = dict(milk=.64, coffee=.02, tea=.004, sugar=4, cream=3.52,
              condensed=130/39, syrup=3.2, chocolate=50/15, fruit=100/30,
              avocado=1.6, sesame=5.7, pistachio=5.6, matcha=3.2,
              biscuit=4.7, creamCheese=3.4, water=0)
recipes = {
 'Espresso': {'coffee':30}, 'Americano':{'coffee':60},
 'Latte':{'milk':180,'coffee':30}, 'Cappuccino':{'milk':140,'coffee':30},
 'Kenangan Latte':{'milk':150,'coffee':30,'sugar':15},
 'Creamy Latte':{'milk':150,'coffee':30,'cream':25},
 'Creamy Aren Latte':{'milk':150,'coffee':30,'cream':25,'sugar':15},
 'Caramel Latte':{'milk':150,'coffee':30,'syrup':20},
 'Vanilla Latte':{'milk':150,'coffee':30,'syrup':20},
 'Hazelnut Latte':{'milk':150,'coffee':30,'syrup':20},
 'Salted Caramel Macchiato':{'milk':150,'coffee':30,'syrup':20,'cream':15},
 'Mocha':{'milk':130,'coffee':30,'chocolate':25,'cream':15},
 'Avocado Coffee':{'milk':120,'coffee':30,'avocado':70,'condensed':20},
 'D Spanish Latte':{'milk':150,'coffee':30,'condensed':25},
 'Pistachio Macchiato':{'milk':150,'coffee':30,'pistachio':15,'sugar':12},
 'Korean Black Sesame Latte':{'milk':150,'coffee':30,'sesame':15,'sugar':15},
 'Tiramisu Latte':{'milk':150,'coffee':30,'syrup':15,'cream':25,'biscuit':8},
 'Matcha-misu Latte':{'milk':150,'matcha':3,'sugar':15,'cream':25,'biscuit':8},
 'Tea-ramisu':{'tea':200,'sugar':15,'cream':25,'biscuit':8},
 'Tiramisu Latte Frappe':{'milk':150,'coffee':30,'syrup':25,'cream':30,'biscuit':12},
 'Single Origin Flat White':{'milk':180,'coffee':30},
 'Single Origin Americano':{'coffee':60},
 'Single Origin Shaken Espresso':{'coffee':60,'sugar':15},
 'Matcha Creamy Latte':{'milk':150,'matcha':3,'cream':25,'sugar':15},
 'Matcha Pistachio Latte':{'milk':150,'matcha':3,'pistachio':15,'sugar':15},
 'Matcha Chocolate Latte':{'milk':150,'matcha':3,'chocolate':25,'sugar':10},
 'Korean Black Sesame Milk':{'milk':180,'sesame':15,'sugar':15},
 'Matcha Strawberry Latte':{'milk':150,'matcha':3,'fruit':25},
 'Matcha Latte':{'milk':180,'matcha':3,'sugar':15},
 'Chocolate':{'milk':180,'chocolate':30},
 'Avocado Milk':{'milk':150,'avocado':70,'condensed':20},
 'Pistachio Milk':{'milk':180,'pistachio':15,'sugar':15},
 'Pistachio Chocolate':{'milk':150,'pistachio':15,'chocolate':25},
 'Bottled Water':{'water':500},
 'Sparkling Apple Berry':{'fruit':35}, 'Sparkling Apple Lemonade':{'fruit':35},
 'Sparkling Strawberry Lemon Tea':{'tea':200,'fruit':35},
 'Sparkling Passion Fruit Lemon Tea':{'tea':200,'fruit':35},
 'Ice Shaken Strawberry Tea':{'tea':200,'fruit':30},
 'Ice Shaken Passion Fruit Tea':{'tea':200,'fruit':30},
 'Green Tea':{'tea':230}, 'Chamomile Tea':{'tea':230},
 'Matcha Frappe':{'milk':150,'matcha':3,'sugar':25,'cream':25},
 'Kenangan Latte Frappe':{'milk':150,'coffee':30,'sugar':25,'cream':25},
 'Salted Caramel Macchiato Frappe':{'milk':150,'coffee':30,'syrup':30,'cream':25},
 'Salted Caramel Cream Frappe':{'milk':180,'syrup':30,'cream':25},
 'Espresso Cream Frappe':{'milk':150,'coffee':60,'sugar':20,'cream':25},
 'Strawberry Cheesecake Frappe':{'milk':130,'fruit':30,'creamCheese':25,'biscuit':15,'cream':20},
 'Avocado Milk Frappe':{'milk':150,'avocado':70,'condensed':25,'cream':20},
 'Avocado Coffee Frappe':{'milk':130,'coffee':30,'avocado':70,'condensed':25,'cream':20},
}
classic = {'Latte','Cappuccino','Kenangan Latte','Americano','Creamy Latte',
           'Creamy Aren Latte','Caramel Latte','Vanilla Latte','Hazelnut Latte',
           'Salted Caramel Macchiato','Mocha','D Spanish Latte','Chocolate','Matcha Latte'}
board_frappes = {'Kenangan Latte Frappe','Salted Caramel Macchiato Frappe','Avocado Coffee Frappe'}
groups = {'Coffee','Non Coffee','Tea Series','Freezy','Kenangan Juwara Single Origin'}
products = {p['id']:(g,p) for g in raw['groups'] if g['code'] in groups for p in g['products']}
rows = []
servings = {}
def rounded(n): return int(Decimal(str(n)).quantize(Decimal('1'), rounding=ROUND_HALF_UP))
def add(g,p,name,label,mls,price=None,price_basis=None,base_ml=355):
    slug='kenangan-coffee-'+re.sub('[^a-z0-9]+','-',name.lower()).strip('-')
    portions=recipes[p['name']]
    kcal=sum(energy[k]*q for k,q in portions.items())
    # Hot recipes model a small 8oz drink; cold/frappe models a small 12oz drink.
    per100=rounded(kcal*100/base_ml)
    totals=[rounded(kcal*ml/base_ml) if ml else None for ml in mls]
    fields={'Drink Name':name,'Slug':slug,'Brands':['recHfkNVPGeGgnEuy'],
            'Category':g['name'],'Calories per 100ml (kcal)':str(per100),
            'Calories per M cup (kcal)':str(totals[0])}
    if totals[1] is not None:fields['Calories per L cup (kcal)']=str(totals[1])
    if price is not None:fields['Retail Price (M)']=price
    servings[slug]={'labels':[label,'Large'] if mls[1] else [label],
                    'startingPrice':label=='From'}
    rows.append(dict(officialId=p['id'],officialName=p['name'],slug=slug,fields=fields,
       volumesMl=mls,volumeBasis='Menu board ounce sizes' if label!='From' else 'Assumed nominal regular serving; official starting-price size unspecified',
       recipeBaseMl=base_ml,assumedIngredients=portions,rawBaseKcal=kcal,
       calorieBasis='estimated ingredient reconstruction',
       priceBasis=price_basis or 'No verified current retail price for this size; currency field blank',
       sensitivityKcal=[[rounded(kcal*v/base_ml*.7),rounded(kcal*v/base_ml*1.4)] if v else None for v in mls]))
for g,p in products.values():
    n=p['name']; assert n in recipes,n
    if n in classic:
        # Starting-price match to a hot small is supported by the board and Raffles City listing.
        add(g,p,'Small Hot '+n,'Small hot',[237,None],p['price'],'Official current starting retail price matched to hot S by photographed board / Raffles City listing',237)
        add(g,p,'Hot '+n,'Regular hot',[355,473],base_ml=237)
        add(g,p,'Small Iced '+n,'Small iced',[355,None])
        add(g,p,'Iced '+n,'Regular iced',[473,591])
    elif n=='Espresso':
        add(g,p,n,'Shot',[30,None],p['price'],'Official starting retail price; single espresso',30)
    elif n in {'Green Tea','Chamomile Tea'}:
        add(g,p,'Small Hot '+n,'Small hot',[237,None],p['price'],'Official starting price matched to hot S on photographed board',237)
        add(g,p,'Hot '+n,'Regular hot',[355,473],base_ml=237)
    elif n=='Avocado Coffee' or n=='Avocado Milk' or n in board_frappes:
        add(g,p,'Small '+n,'Small iced',[355,None],p['price'],'Official starting price matched to iced S on photographed board')
        add(g,p,n,'Regular iced',[473,591])
    elif n in {'Ice Shaken Strawberry Tea','Ice Shaken Passion Fruit Tea','Sparkling Strawberry Lemon Tea','Sparkling Passion Fruit Lemon Tea'}:
        add(g,p,'Small '+n,'Small iced',[355,None],p['price'],'Official starting price matched to iced S on photographed board')
        add(g,p,n,'Regular iced',[473,591])
    elif n=='Bottled Water':
        # Bottle volume is not published; zero water energy does not require a volume assumption.
        add(g,p,n,'Bottle',[500,None],p['price'],'Official bottled-water retail price',500)
    else:
        # Do not turn a minimum across stores/options into an exact regular/large price.
        # The visible From label preserves the official price's meaning.
        add(g,p,n,'From',[355,None],p['price'],'Official minimum retail price across stores; exact size/preparation not specified')

assert len({r['slug'] for r in rows})==len(rows)
audit={
 'requestId':'01a23c83-af53-7942-aedb-c7592bd5b0bd:kenangan-coffee-menu',
 'checkedDate':'2026-12-03','brandId':'recHfkNVPGeGgnEuy','brandSlug':'kenangan-coffee',
 'sources':{
 'officialMenu':'https://kenanganglobal.com/sg/menu',
 'officialMenuData':'https://kenanganglobal.com/_site-data/menu/sg',
 'preparations':'https://www.kenangancoffee.sg/our-menu-1',
 'board':'https://tampinesmall.com/media/food/kenangan-coffee-tampines-mall-29118',
 'boardImage':'https://assets.shopy.page/tampinesmall/shop_images/kenangan-coffee-tampines-mall_kenangan-coffee-tampines-mall_2ab98b48_processed.jpg',
 'boardDate':'2025-07-26',
 'retailCrosscheck':'https://makancentral.com/shop/kenangan-coffee-raffles-city',
 'guide':'https://www.idntimes.com/food/dining-guide/daftar-menu-dan-harga-kopi-kenangan-singapura-00-mk1yf-lknn64',
 'guideDate':'2026-11-16',
 'milk':'https://www.hpb.gov.sg/docs/default-source/pdf/english---industry-guidance-document-%28april-2022%29.pdf',
 'cream':'https://www.anchorfoodprofessionals.com/nz/en/our-products/cream/anchor-fresh-cream.html',
 'condensed':'https://www.eaglebrand.com/product/sweetened-condensed-milk/',
 'fruit':'https://monin.us/products/strawberry-fruit-puree',
 'chocolate':'https://monin.us/products/dark-chocolate-sauce-1',
 'comparatorRejected':'https://www.fatsecret.co.id/kalori-gizi/kopi-kenangan',
 'logo':'https://id-kk-web.oss-ap-southeast-5.aliyuncs.com/public/website/v2/brand-logo.png'},
 'coverage':{'currentDistinctDrinks':len(products),'records':len(rows),
 'excluded':'Food, beans, merchandise and bundles excluded. Cold brew category absent from live official data; no old cold brews or discontinued frappes imported. Duplicate Tiramiss-u listings deduplicated by official ID.'},
 'priceResearch':'Official Singapore site explicitly publishes lowest store retail prices, not delivery prices. Board and Raffles City trace hot S and iced S preparations. Old R/L board prices and conflicting 16 Nov guide ranges not reliable current exact prices: omitted. The current minimum is retained with a From label where its size is unspecified; no fixed-price structured-data offer. No size premium inferred. Availability can vary by outlet; S/R/L carried only for matching board-supported beverages.',
 'nutritionResearch':'Official live menu nutrition fields all null; no matching Singapore nutrition sheet/calculator found after official, brand-site and third-party searches. Indonesian bottled products, India recipes and Malaysian unsourced estimates rejected as matching Singapore data. All cup values except plain water are ingredient models, not measurements.',
 'method':{'energyPerUnit':energy,
 'units':'g for solids, ml for liquids; kcal per unit. HPB milk64/100ml; Anchor cream352/100ml; Eagle condensed130/39g; Monin fruit100/30ml, chocolate50/15ml. Suppliers are comparators, not claims about Kenangan suppliers. Generic syrup/sesame/pistachio/avocado/matcha/biscuit/cream-cheese/coffee/tea coefficients are rounded food-composition proxies, not brand measurements.',
 'preparation':'Standard sweetness, dairy milk, included cream where modelled. Assumed ingredient portions at base volume shown per record; no exact recipes claimed. Tea/water and ice fill remaining cup capacity. Ratios scale linearly only within this explicit model; real recipes can differ by size. New products use nominal355ml; no claim that this is a published size.',
 'volume':'Photographed Singapore board: hot S8oz R12oz L16oz; iced S12oz R16oz L20oz. Nominal237/355/473/591ml (rounded US fl oz). Shot30ml and bottle500ml are modelling assumptions. Bottle volume omitted from public headings. Not universal bubble tea480/700ml.',
 'rounding':'Sum unrounded ingredient quantities*energy; cup totals round half up to whole kcal. Per100ml uses unrounded base total then rounds whole kcal. Do not recalculate cup values from rounded per100ml.',
 'uncertainty':'70%-140% ingredient-energy sensitivity per serving, illustrative rather than confidence interval or guaranteed bound. Unknown supplier, dairy blend, sugar and topping portions may exceed it; nominal volumes for unspecified preparations may differ by25%.',
 'sampleSize':'Zero target drinks measured; deterministic recipe reconstruction; no p values, statistical tests or inferential confidence intervals.',
 'arsValidation':'ANALYZED. All11 statistical fallacy types reviewed. No grouping, population inference, conditioning, diagnostic tests, longitudinal comparison, attrition, significance selection or causality claims: not applicable. Model-choice risk applies and is recorded as portions plus sensitivity. Arithmetic independently checked before delivery.'},
 'humanizerReview':{'draft':'Official product names plus factual Small/Hot/Iced distinctions, serving labels and Kenangan Coffee logo alt; descriptions left absent rather than inventing recipes.',
 'antiAiPass':'No promotional superlatives, unsupported health claims, invented experiences or attribution text. From retained for unspecified minimum prices.',
 'final':'Names, categories, inherited page metadata, price labels, calorie headings and logo alt reviewed; no calorie estimate labels or explanations in public pages.'},
 'records':rows}
ids_path = ROOT/'audits/kenangan-coffee-record-ids-2026-12-03.json'
if ids_path.exists():
    ids = json.loads(ids_path.read_text())
    for row in rows:
        row['recordId'] = ids[row['slug']]
(ROOT/'audits/kenangan-coffee-menu-2026-12-03.json').write_text(json.dumps(audit,indent=2)+'\n')
(ROOT/'src/data/kenangan-coffee-servings.json').write_text(json.dumps(servings,indent=2)+'\n')
print(json.dumps(audit['coverage']))
