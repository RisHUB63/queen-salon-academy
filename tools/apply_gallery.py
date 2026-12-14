#!/usr/bin/env python3
"""One-off patch: adds the Gallery page to tools/build_pages.py, its CSS to the site,
and links to /gallery/ from the home page. Safe to re-run."""
import os
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')


def rw(path, fn):
    p = os.path.join(BASE, path)
    s = open(p, encoding='utf-8').read()
    s2 = fn(s)
    open(p, 'w', encoding='utf-8').write(s2)


# ---------------- build_pages.py ----------------
def patch_build(s):
    if 'def gallery_body' in s:
        return s
    # 1. nav list + footer
    s = s.replace("    ('salon-krishna-nagar-kanpur', 'Krishna Nagar Branch'),\n]",
                  "    ('salon-krishna-nagar-kanpur', 'Krishna Nagar Branch'),\n    ('gallery', 'Photo Gallery'),\n]")
    # 2. page(): extra scripts + gallery link in the inner nav
    s = s.replace("primary=('Make an Enquiry', '/#book')):", "primary=('Make an Enquiry', '/#book'), extra_js=()):")
    s = s.replace('<a href="/#gallery">Gallery</a>', '<a href="/gallery/">Gallery</a>')
    s = s.replace('<script src="/js/page.js?v={V}"></script>',
                  '<script src="/js/page.js?v={V}"></script>\n{"".join(f\'<script src="{j}?v={V}"></script>\' for j in extra_js)}')
    # 3. gallery page, before the write loop
    block = r'''
# ---------------- Gallery ----------------
# To add a photo: put the file in public/img/gallery/, add a line below, run this script again.
# 'src' = thumbnail, 'full' = larger file shown full screen, 'ig' = Instagram post link (optional).
GALLERY = [
    dict(src='img/gallery/look-1.jpg', full='img/gallery/hero-2.jpg', cat='bridal', cap='Bridal makeup',
         alt='Bridal makeup in a green and gold dupatta with traditional jewellery', ig=None),
    dict(src='img/gallery/look-4.jpg', full='img/gallery/look-4.jpg', cat='haldi', cap='Haldi ceremony',
         alt='Haldi ceremony look in a yellow saree with floral jewellery and rose petals', ig=None),
    dict(src='img/gallery/look-2.jpg', full='img/gallery/hero-3.jpg', cat='bridal', cap='Bridal look',
         alt='Bridal look in orange lehenga with pearl and kundan jewellery', ig=None),
    dict(src='img/academy-seminar.jpg', full='img/academy-seminar.jpg', cat='academy', cap='Grand Makeup Seminar, Kanpur',
         alt="Audience at the Queen's Grand Makeup Seminar in Kanpur", ig=None),
    dict(src='img/gallery/look-5.jpg', full='img/gallery/look-5.jpg', cat='haldi', cap='Haldi makeup',
         alt='Haldi ceremony makeup with gold jewellery and pearl armlets', ig=None),
    dict(src='img/gallery/look-3.jpg', full='img/gallery/hero-1.jpg', cat='bridal', cap='Bridal makeup',
         alt='Smiling bride in orange lehenga with nath and choker set', ig=None),
    dict(src='img/gallery/look-7.jpg', full='img/gallery/look-7.jpg', cat='bridal', cap='Bridal makeup', desk_only=True,
         alt='Bridal makeup in a pastel pink lehenga with green and pearl jewellery', ig=None),
    dict(src='img/gallery/look-6.jpg', full='img/gallery/look-6.jpg', cat='haldi', cap='Haldi shoot',
         alt='Haldi shoot with water splash, yellow saree and mehendi hands', ig=None),
    dict(src='img/about-team.jpg', full='img/about-team.jpg', cat='academy', cap="The Queen's team",
         alt="The Queen's Salon & Academy team outside the salon", ig=None),
]
IG_SVG = ('<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" '
          'stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/>'
          '<circle cx="17.3" cy="6.7" r="1" fill="currentColor"/></svg>')


def jpeg_size(path):
    import struct
    d = open(path, 'rb').read(); i = 2
    while i < len(d):
        if d[i] != 0xFF:
            i += 1; continue
        m = d[i + 1]
        if m in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack('>HH', d[i + 5:i + 9]); return w, h
        i += 2 + struct.unpack('>H', d[i + 2:i + 4])[0]
    return 0, 0


def gallery_tile(g):
    w, h = jpeg_size(os.path.join(ROOT, g['src']))
    cls = 'g reveal' + (' desk-only' if g.get('desk_only') else '')
    ig_attr = f' data-ig="{e(g["ig"])}"' if g.get('ig') else ''
    ig_btn = (f'<a class="ig" href="{e(g["ig"])}" target="_blank" rel="noopener" aria-label="View this photo on Instagram">{IG_SVG}</a>'
              if g.get('ig') else '')
    return (f'<figure class="{cls}" data-cat="{g["cat"]}" data-full="/{g["full"]}" data-cap="{e(g["cap"])}"{ig_attr}>'
            f'<button type="button" class="open" aria-label="View larger: {e(g["alt"])}">'
            f'<img loading="lazy" src="/{g["src"]}" alt="{e(g["alt"])}" width="{w}" height="{h}"></button>{ig_btn}'
            f'<figcaption>{e(g["cap"])}</figcaption></figure>')


def gallery_body():
    chips = ''.join(f'<button type="button" data-filter="{k}" aria-pressed="{"true" if k == "all" else "false"}">{e(t)}</button>'
                    for k, t in [('all', 'All'), ('bridal', 'Bridal'), ('haldi', 'Haldi'), ('academy', 'Academy & Team')])
    return section('ivory',
                   f'<div class="chips reveal" role="group" aria-label="Filter photos">{chips}</div>'
                   f'<p class="gal-count" id="galCount" aria-live="polite">{len(GALLERY)} photos</p>'
                   f'<div class="gal">{"".join(gallery_tile(g) for g in GALLERY)}</div>')


slug = 'gallery'
gal_ld = {"@type": "ImageGallery", "name": "Queen's Salon & Academy photo gallery", "url": f'{SITE}/{slug}/',
          "image": [{"@type": "ImageObject", "contentUrl": f'{SITE}/{g["full"]}', "caption": g['cap'], "description": g['alt']} for g in GALLERY]}
pages.append((slug, page(
    slug, "Photo Gallery | Queen's Salon & Academy, Kanpur",
    "Photos of bridal makeup, haldi looks and Academy seminars from Queen's Salon & Academy in Kanpur. Tap a photo to view it full screen.",
    'Photo Gallery', 'Our <em>Photo Gallery</em>',
    'Bridal looks, haldi makeup and moments from our Academy. Tap any photo to view it full screen.',
    gallery_body(), [gal_ld],
    cta_html=('<section class="band"><div class="wrap reveal"><h2>Follow us on <em>Instagram</em></h2>'
              '<p>See our latest work at @queens_salon.academy.</p>'
              '<a class="btn dark-btn" href="https://www.instagram.com/queens_salon.academy/" target="_blank" rel="noopener">Open Instagram</a></div></section>'),
    extra_js=['/js/gallery.js'], og_img='img/gallery/hero-2.jpg')))

'''
    marker = "for slug, content in pages:"
    return s.replace(marker, block + marker, 1)


rw('tools/build_pages.py', patch_build)


# ---------------- CSS ----------------
def patch_css(s):
    if '/* ---- gallery page ---- */' in s:
        return s
    css = open(os.path.join(BASE, 'tools', 'gallery.css'), encoding='utf-8').read()
    return s.rstrip('\n') + '\n' + css
rw('public/css/style.css', patch_css)


# ---------------- home page ----------------
def patch_home(s):
    if 'View Full Gallery' not in s:
        a = '    <!-- TODO: replace hero/about/academy stock photos with real ones -->\n'
        assert a in s
        s = s.replace(a, '    <p class="center reveal" style="margin-top:44px"><a class="btn" href="/gallery/">View Full Gallery</a></p>\n')
        s = s.replace('<a href="/beauty-academy-kanpur/">Beauty Academy</a>',
                      '<a href="/beauty-academy-kanpur/">Beauty Academy</a><a href="/gallery/">Photo Gallery</a>', 1)
    return s
rw('public/index.html', patch_home)
print('gallery patched')
