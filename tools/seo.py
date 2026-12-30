#!/usr/bin/env python3
"""Pages that search engines and AI assistants can read without JavaScript.

From the visible products it writes:
  p/<product id>.html   one page per product
  c/<category id>.html  one page per category
  sitemap.xml
  index.html            only the part between SEO:LIST markers (first products
                        of each category; the store script replaces it on load)
Pages of products that were removed or hidden are deleted. If the database does
not answer, or returns no products, nothing is touched.
"""
import html, json, os, re, sys, urllib.request

SITE = "https://eyeopticals-store.github.io/shop/"
SHOP, CITY = "العين للبصريات", "السماوة"
ADDR = "السماوة، شارع باتا، مقابل ميثم للستلايت"
PHONE, WA = "07864642409", "9647864642409"
CARDS = 12
UUID = re.compile(r"^[0-9a-f-]{36}$")
E = lambda s: html.escape(str(s if s is not None else ""), quote=True)


def fetch(path):
    key = os.environ["SB_KEY"]
    req = urllib.request.Request(os.environ["SB_URL"] + "/rest/v1/" + path,
                                 headers={"apikey": key, "Authorization": "Bearer " + key})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def load():
    if len(sys.argv) > 1:  # local test: a JSON file with categories and products
        d = json.load(open(sys.argv[1], encoding="utf-8"))
        return d["categories"], d["products"]
    products = []
    while True:  # the API returns at most 1000 rows per call
        part = fetch(f"products?select=*&hidden=eq.false&order=created_at.desc,id&limit=1000&offset={len(products)}")
        products += part
        if len(part) < 1000:
            break
    return fetch("categories?select=*&hidden=eq.false&order=sort,created_at"), products


def money(n):
    n = float(n)
    return f"{int(n):,} د.ع" if n == int(n) else f"{n:,} د.ع"


def photo(url):
    """Light copy if it exists, else the original. Returns a path from the site root or a full URL."""
    m = re.search(r"/products/([^/?#]+)\.\w+$", url or "")
    if m and os.path.exists(f"t/{m[1]}.webp"):
        return f"t/{m[1]}.webp"
    return url or ""


full = lambda u: u if u.startswith("http") else SITE + u
up = lambda u: u if u.startswith("http") else "../" + u
ld = lambda d: '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False).replace("<", "\\u003c") + "</script>"

CSS = """:root{--bg:#FBF8EF;--ol:#3E5230;--ink:#23291C;--line:#E3E8D5;--mut:#6B7560}*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:500 17px/1.7 'IBM Plex Sans Arabic',system-ui,sans-serif}
.w{max-width:760px;margin:auto;padding:14px 16px 40px}a{color:var(--ol)}nav{font-size:14px;margin-bottom:10px}
h1{font-size:24px;line-height:1.4;margin:14px 0 4px}h2{font-size:19px;margin:26px 0 8px}
.ph{display:flex;gap:10px;overflow-x:auto}.ph img{width:100%;flex:0 0 100%;aspect-ratio:4/3;object-fit:contain;background:#fff;border-radius:16px}
.pr{font-size:22px;font-weight:700;color:var(--ol)}.pr s{font-size:16px;color:var(--mut);margin-inline-start:8px}.mut{color:var(--mut);font-size:15px}
.go{display:block;text-align:center;text-decoration:none;border-radius:14px;padding:12px;margin-top:10px;font-weight:700;background:var(--ol);color:#fff}.wa{background:#fff;color:var(--ol);border:2px solid var(--ol)}
.dl{white-space:pre-line}.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:12px}
.g a{background:#fff;border:1.5px solid var(--line);border-radius:16px;overflow:hidden;text-decoration:none;color:inherit;font-size:15px}.g img{width:100%;aspect-ratio:4/3;object-fit:contain;display:block;background:#fff}
.g div{padding:6px 10px 10px}.g b{display:block}.g span{color:var(--ol)}.g small{display:block;color:var(--mut)}footer{border-top:1px solid var(--line);margin-top:30px;padding-top:14px;font-size:15px}"""


def page(path, title, desc, image, data, body, kind="website"):
    return f"""<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="{kind}"><meta property="og:site_name" content="{SHOP}"><meta property="og:locale" content="ar_IQ">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{E(full(image or 'hero.jpg'))}">
<meta name="twitter:card" content="summary_large_image">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&amp;display=swap" rel="stylesheet">
<style>{CSS}</style>
{ld(data)}
</head><body><div class="w">
{body}
<footer><b>{SHOP}</b><br>📍 {ADDR}<br>📞 <a href="tel:{PHONE}">{PHONE}</a><br>🕒 يومياً 3:30 إلى 9 مساءً، والجمعة أيضاً 8 إلى 12 صباحاً<br>🚚 التوصيل مجاني على كل الطلبات<br><a href="../">كل منتجات المتجر</a></footer>
</div></body></html>
"""


def crumbs(*items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items)]}


note = lambda p: "<small>سعر الإطار فقط</small>" if p["_frame"] else ""


def tile(p):
    return (f'<a href="../p/{p["id"]}.html"><img src="{E(up(photo(p["image_url"])))}" alt="{E(p["name"])}" loading="lazy">'
            f'<div><b>{E(p["name"])}</b><span>{money(p["price"])}</span>{note(p)}</div></a>')


def product_page(p, c, same):
    path = f"p/{p['id']}.html"
    details = (p.get("details") or "").strip()
    lines = [x.strip() for x in details.split("\n") if x.strip()]
    if (p.get("colors") or "").strip():
        lines.append("اللون: " + p["colors"].strip())
    frame = c.get("needs_rx") is not False  # the shown price is the frame alone
    desc = f"{p['name']} من {SHOP} في {CITY}. السعر {money(p['price'])}{' للإطار فقط' if frame else ''}، والتوصيل مجاني. " + "، ".join(lines[:3])
    photos = [photo(u) for u in dict.fromkeys([p["image_url"], *(p.get("images") or [])]) if u]
    old = p.get("old_price")
    product = {"@type": "Product", "name": p["name"], "description": desc, "category": c["name"], "sku": p["id"],
               "url": SITE + path, "offers": {
                   "@type": "Offer", "price": p["price"], "priceCurrency": "IQD", "url": SITE + path,
                   "availability": "https://schema.org/InStock", "itemCondition": "https://schema.org/NewCondition",
                   "seller": {"@id": SITE + "#shop"}}}
    if photos:
        product["image"] = [full(u) for u in photos]
    data = {"@context": "https://schema.org", "@graph": [
        product, crumbs((SHOP, ""), (c["name"], f"c/{c['id']}.html"), (p["name"], path))]}
    ask = "https://wa.me/" + WA + "?text=" + urllib.request.quote("مرحباً، عندي سؤال عن " + p["name"])
    was = f"<s>{money(old)}</s>" if old and float(old) > float(p["price"]) else ""
    body = f"""<nav><a href="../">{SHOP}</a> ‹ <a href="../c/{c['id']}.html">{E(c['name'])}</a></nav>
<div class="ph">{''.join(f'<img src="{E(up(u))}" alt="{E(p["name"])}"{" loading=lazy" if i else ""}>' for i, u in enumerate(photos))}</div>
<h1>{E(p['name'])}</h1>
<div class="pr">{money(p['price'])}{was}</div>
{'<div class="mut">سعر الإطار فقط، وسعر العدسات يُحدد حسب نوعها والوصفة.</div>' if frame else ''}
<a class="go" id="buy" href="../?p={p['id']}">اطلب الآن، التوصيل مجاني</a><a class="go wa" href="{E(ask)}">اسأل عبر واتساب</a>
{'<h2>التفاصيل</h2><div class="dl">' + E(chr(10).join(lines)) + '</div>' if lines else ''}
{'<h2>منتجات من نفس القسم</h2><div class="g">' + ''.join(map(tile, same)) + '</div>' if same else ''}
<script>/* keeps the visitor's source (Google, Facebook...) for the store counter */
try{{var r=document.referrer,h=r&&new URL(r).hostname,m=h&&/google|facebook|instagram|tiktok|telegram|snapchat/.exec(h);if(m)document.getElementById('buy').href+='&src='+m[0]}}catch(e){{}}</script>"""
    return path, page(path, f"{p['name']} | {SHOP} {CITY}", desc, photos[0] if photos else "", data, body, "product")


def category_page(c, ps):
    path = f"c/{c['id']}.html"
    low = min(float(p["price"]) for p in ps)
    desc = f"{c['name']} في {SHOP}، {CITY}: {len(ps)} منتج بأسعار تبدأ من {money(low)} مع توصيل مجاني. اطلب أونلاين أو زورنا في شارع باتا."
    data = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": c["name"], "description": desc, "url": SITE + path},
        crumbs((SHOP, ""), (c["name"], path))]}
    body = f'<nav><a href="../">{SHOP}</a></nav>\n<h1>{E(c["name"])} في {CITY}</h1>\n<p class="mut">{E(desc)}</p>\n<div class="g">{"".join(map(tile, ps))}</div>'
    return path, page(path, f"{c['name']} في {CITY} | {SHOP}", desc, photo(ps[0]["image_url"]), data, body)


def home_list(cats, by):
    out = []
    for c in cats:
        ps = by[c["id"]]
        contact = c.get("kind") == "contact" or (not c.get("kind") and "لاصق" in c["name"])
        frame = not contact and (c.get("kind") == "other" or re.search("نظار|اطار|إطار", c["name"]))
        cls = "p cl" if contact else "p" if frame else "p gn"
        cards = "".join(
            f'<a class="{cls}" href="p/{p["id"]}.html"><div class="im"><img src="{E(photo(p["image_url"]))}" alt="{E(p["name"])}" loading="lazy" onload="window.fitImg&&fitImg(this)"></div>'
            f'<div class="tx"><b>{E(p["name"])}</b><span>{money(p["price"])}</span>{note(p)}</div></a>' for p in ps[:CARDS])
        out.append(f'<section class="row"><div class="rh"><h2>{E(c["name"])}</h2><a href="c/{c["id"]}.html">عرض الكل ←</a></div><div class="rail">{cards}</div></section>')
    return "\n".join(out)


def put(path, text):
    if os.path.exists(path) and open(path, encoding="utf-8").read() == text:
        return 0
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return 1


def main():
    cats, products = load()
    cats = [c for c in cats if UUID.match(c["id"])]
    known = {c["id"] for c in cats}
    products = [p for p in products if UUID.match(p["id"]) and p.get("category_id") in known and p.get("name") and p.get("price") is not None]
    if not products:
        sys.exit("no products returned; nothing changed")
    rx = {c["id"]: c.get("needs_rx") is not False for c in cats}
    for p in products:
        p["_frame"] = rx[p["category_id"]]
    by = {c["id"]: [p for p in products if p["category_id"] == c["id"]] for c in cats}
    cats = [c for c in cats if by[c["id"]]]

    index = open("index.html", encoding="utf-8").read()
    a, b = "<!--SEO:LIST-->", "<!--/SEO:LIST-->"
    if index.count(a) != 1 or index.count(b) != 1:
        sys.exit("SEO:LIST markers missing in index.html; nothing changed")

    pages = {}
    for c in cats:
        path, text = category_page(c, by[c["id"]])
        pages[path] = text
        ps = by[c["id"]]
        for i, p in enumerate(ps):
            same = [q for q in (ps[i + 1:] + ps[:i])[:6]]
            path, text = product_page(p, c, same)
            pages[path] = text
    changed = removed = 0
    for d in ("p", "c"):
        os.makedirs(d, exist_ok=True)
        for f in os.listdir(d):
            if f.endswith(".html") and f"{d}/{f}" not in pages:
                os.remove(f"{d}/{f}")
                removed += 1
    for path, text in pages.items():
        changed += put(path, text)
    urls = [SITE] + [SITE + x for x in pages]
    put("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    head, rest = index.split(a)
    put("index.html", head + a + home_list(cats, by) + b + rest.split(b)[1])
    print(f"search pages: {len(pages)} total, {changed} written, {removed} removed")


if __name__ == "__main__":
    main()
