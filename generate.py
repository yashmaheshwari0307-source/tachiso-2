import json, base64, os, re
from urllib.parse import quote

SITE_URL = "https://tachiso-stock-catalogue.vercel.app"
WHATSAPP_NUMBER = "919274821565"

with open('products.json', encoding='utf-8') as f:
    products = json.load(f)
with open('template.html', encoding='utf-8') as f:
    template = f.read()

SECTION_ORDER = ['1. Dinner Set', '2. Server', '3. Mugs', '4. Bowls', '5. Candy & Dryfruit Sets']

def slugify(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')

def display_label(s):
    return re.sub(r'^\d+\.\s*', '', s)

def img_data_uri(pid):
    path = f'images/{pid}.jpg'
    if os.path.exists(path) and os.path.getsize(path) > 2000:
        with open(path, 'rb') as f:
            data = base64.b64encode(f.read()).decode('ascii')
        return f'data:image/jpeg;base64,{data}'
    return None

sections = {}
for p in products:
    sections.setdefault(p['section'], []).append(p)

nav_items = []
section_html = []
for sec in SECTION_ORDER:
    items = sections.get(sec, [])
    label = display_label(sec)
    slug = slugify(label)
    nav_items.append(f'<a href="#{slug}">{label}</a>')

    cards = []
    for p in items:
        img = img_data_uri(p['id'])
        if img:
            img_html = f'<img src="{img}" alt="{p["desc"]}">'
        else:
            img_html = '<div class="noimg">No Data Available</div>'

        sku = p['sku'] or 'No Data Available'
        desc = p['desc']
        pcs = p['pcs'] or None
        meta_parts = []
        if pcs:
            meta_parts.append(str(pcs))
        if p.get('subcat'):
            meta_parts.append(p['subcat'])
        meta_text = ' &middot; '.join(meta_parts) if meta_parts else 'No Data Available'

        search_bits = [desc, sku, label, p.get('subcat') or '']
        search_attr = ' '.join(search_bits).lower().replace('"', '')

        product_link = f"{SITE_URL}/#p{p['id']}"
        wa_text = f"I am interested in the product. Need more details\n{desc}\n{product_link}"
        wa_href = f"https://wa.me/{WHATSAPP_NUMBER}?text={quote(wa_text)}"

        cards.append(f'''
        <div class="card" id="p{p['id']}" data-search="{search_attr}">
          <div class="image-wrap">{img_html}</div>
          <div class="info">
            <div class="sku">{sku}</div>
            <h3>{desc}</h3>
            <div class="meta-row">{meta_text}</div>
            <a class="get-info" href="{wa_href}" target="_blank">Get Info</a>
          </div>
        </div>''')

    section_html.append(f'''
    <section class="cat-section" id="{slug}">
      <h2>{label}</h2>
      <div class="grid">{''.join(cards)}
      </div>
    </section>''')

out = template.replace('{{NAV}}', '\n      '.join(nav_items)).replace('{{SECTIONS}}', ''.join(section_html))

with open('Tachiso Stock Catalogue.html', 'w', encoding='utf-8') as f:
    f.write(out)

with_img = sum(1 for p in products if img_data_uri(p['id']))
print('Total products:', len(products))
print('With image:', with_img)
print('File size MB:', round(os.path.getsize('Tachiso Stock Catalogue.html')/1024/1024, 1))
