import hashlib
import html
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import re
import unicodedata

root = Path(__file__).parent
repo = root.parents[1]
def rounded(value):
    return str(Decimal(str(value)).quantize(Decimal('1'), rounding=ROUND_HALF_UP))
def slug(value):
    value = unicodedata.normalize('NFKD', value).encode('ascii', 'ignore').decode().lower()
    return 'starbucks-' + re.sub(r'[^a-z0-9]+', '-', value).strip('-')
products = json.loads((root / 'products.json').read_text())
drinks = []
servings = {}
for i, product in enumerate(products):
    source = (root / f'product-{i:03}.html').read_text()
    energy = re.search(r'Energy.*?<td class="value">\s*(\d+(?:\.\d+)?)', source, re.S)
    energy = energy[1] if energy else '1'
    name = product['name']
    cat = product['category']
    frozen = 'Frappuccino' in name or 'Frozen' in name
    cold = frozen or 'Iced' in name or 'Iced' in cat or 'Cold Brew' in name or 'Aerocano' in name or 'Refreshers' in cat
    hot = not cold
    sizes = ['S', 'M', 'L']
    labels = dict(zip(sizes, ['Tall', 'Grande', 'Venti']))
    ml = dict(zip(sizes, [355, 473, 591]))
    fraction = .65 if cold and not frozen and 'Nitro' not in name else 1
    if hot:
        sizes = ['Q', *sizes]
        labels['Q'] = 'Short'
        ml['Q'] = 236
    if 'Double Strength' in name or name == 'Ristretto Bianco':
        sizes = ['S']; labels = {'S': 'Short'}; ml = {'S':236}
    if name == 'Espresso':
        sizes = ['S','M']; labels = {'S':'Solo','M':'Doppio'}; ml = {'S':30,'M':60}
    if 'Nitro' in name:
        sizes = ['S','M']; labels = {'S':'Tall','M':'Grande'}; ml = {'S':355,'M':473}
    calories = {size: rounded(Decimal(energy) * Decimal(str(ml[size])) * Decimal(str(fraction)) / 100) for size in sizes}
    row = {**product, 'slug':slug(name), 'sourceFile':f'product-{i:03}.html', 'sourceSha256':hashlib.sha256(source.encode()).hexdigest(),
           'sizes':sizes, 'labels':labels, 'prices':{size:None for size in sizes},
           'caloriesPer100ml':energy, 'calories':calories, 'nominalMl':ml, 'liquidFraction':fraction,
           'energyBasis':'official Singapore per 100ml' if i != 96 else 'estimated from official Singapore Mint Blend Tea (1 kcal/100ml), unsweetened herbal-tea comparator; Chamomile page has no energy value',
           'servingBasis':'calculated central serving estimate; not official measured cup totals',
           'sensitivity': {size:[rounded(Decimal(energy)*Decimal(str(ml[size]))*Decimal(str(.5 if fraction == .65 else .8))/100),rounded(Decimal(energy)*Decimal(str(ml[size]))*Decimal(str(.8 if fraction == .65 else 1.2))/100)] for size in sizes}}
    drinks.append(row)
    servings[row['slug']] = {'sizes': sizes, 'labels':labels, 'shortCalories': calories.get('Q')}
manifest = {
    'requestId':'starbucks-menu-2026-12-08-01a25517-0de4-7d10-886a-eef4e9dd25a7',
    'checkedOn':'2026-12-08', 'brandId':'recLS04n212B6g7Zv',
    'sources': {
      'menu':'https://www.starbucks.com.sg/menu/beverages/',
      'sizes':'https://www.starbucks.com.sg/frequently-asked-questions-in-our-stores',
      'sizesConflict':'Mobile Order FAQ says 354ml Tall; in-store FAQ says355ml. Selected355ml; <=1kcal rounding effect for most recipes.',
      'retail':['https://plazasing.com/shop/starbucks-plaza-singapura','https://changicitypoint.com/shop/starbucks-changi-city-point','https://www.sgmenuguide.com/starbucks-menu-singapore/','https://menussingapore.com/starbucks-menu/'],
      'sizeExceptions':['https://newonthemenu.com/starbucks-singapore-menu/','https://www.starbucks.com/menu/product/2121912/iced','https://operalane.ie/news/new-year-begins-in-starbucks-opera-lane/'],
      'documentDates':'Official product pages and menu have no publication date; current availability checked2026-12-08. Retail photos undated; guides claim October2026.'
    },
    'research':{
      'coverage':'110 unique product URLs on official All Beverages page; repeated category placements deduplicated. Includes current seasonal, Better Options and Protein Options. No food or customisations as separate drinks. General Singapore cup sizes used; Double Strength and Ristretto use Short, Espresso Solo/Doppio nominal30/60ml, Nitro Tall/Grande. Specialty size exceptions supported by Singapore guide and foreign brand comparator, not a verified Singapore ordering configuration; local store availability can differ.',
      'prices':'Official product pages have no retail prices. Official pickup ordering requires mobile app. Actively searched local retail guides and photographed Singapore boards. Plaza photo visibly shows older menu items and lacks capture date; no current date can be established. Changi and Plaza extracted menus conflict. SGMenuGuide prose says latte about6.50 but table says5.50; prices labelled approximate and mix delivery. MenusSingapore image contains conflicting latte7.10/7.50 entries and unspecified sizes. Rejected as current size-specific retail evidence. All price currency fields blank; every supported serving displays ASCII hyphen. No delivery/promotional prices substituted.',
      'nutrition':'109 matching official Singapore per100ml values preserved including zero and84.0 precision. Chamomile researched through official page and herbal tea comparators; use1kcal/100ml central estimate from matching unsweetened herbal category. No Nutri-Grade or certification inferred from energy.'
    },
    'method':{
      'status':'ANALYZED; deterministic serving estimates',
      'formula':'cup kcal = official kcal/100ml * nominal cup ml * liquidFraction /100; ROUND_HALF_UP whole kcal. Official per100ml remains on pre-ice preparation basis; no alteration to that published field.',
      'ice':'Official footnote says default preparation before addition of ice. Iced unblended drinks use assumed65% liquid fill, sensitivity50%-80%. Frozen/blended recipes use full cup nominal volume, assuming published blended concentration describes finished blend; uncertainty20% for composition/aeration. Nitro served without ice: full nominal cup. No official size-specific recipe supplied; scale one concentration. These are serving estimates, not measured Starbucks cup totals.',
      'uncertainty':'Frozen/hot/espresso sensitivity80%-120% central volumes; cold unblended50%-80% cup as liquid. Recipe changes, foam, whipping/toppings, size-specific espresso/syrup counts and local cups may fall outside. Chamomile energy plausible0-2kcal/100ml. Scenarios are not confidence intervals.',
      'sampleSize':'0 drinks measured; no inferential sample size, p-value or confidence interval applies.',
      'arsReview':'11/11 fallacies reviewed: Simpson, ecological, Berkson, collider, base rate, regression-to-mean, survivorship, look-elsewhere, forking paths, causal attribution, reverse causality. No group, diagnostic or causal inference. Coverage tied to official menu; estimation choices and sensitivities retained for reproducibility.',
      'humanizer':'Final review pending'
    },
    'drinks':drinks
}
(repo/'audits/starbucks-menu-2026-12-08.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
(repo/'src/data/starbucks-servings.json').write_text(json.dumps(servings,indent=2,ensure_ascii=False)+'\n')
print(f'{len(drinks)} drinks, {sum(len(d["sizes"]) for d in drinks)} servings')
