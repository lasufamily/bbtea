import concurrent.futures
import json
from pathlib import Path
import subprocess

root = Path(__file__).parent
products = json.loads((root / 'products.json').read_text())
extras = {
    'logo.svg': 'https://www.starbucks.com.sg/StarbucksTheme/img/logo.svg',
    'retail-plaza.html': 'https://plazasing.com/shop/starbucks-plaza-singapura',
    'retail-changi.html': 'https://changicitypoint.com/shop/starbucks-changi-city-point',
    'retail-guide.html': 'https://www.sgmenuguide.com/starbucks-menu-singapore/',
    'retail-menu.html': 'https://menussingapore.com/starbucks-menu/',
}
def fetch(item):
    filename, url = item
    dest = root / filename
    if not dest.exists():
        subprocess.run(['curl', '-L', '--fail', '-sS', '--max-time', '40', url, '-o', str(dest)], check=True)
    return filename
jobs = [(f'product-{i:03}.html', p['url']) for i, p in enumerate(products)] + list(extras.items())
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
    for job, result in zip(jobs, executor.map(fetch, jobs)):
        print(result)
