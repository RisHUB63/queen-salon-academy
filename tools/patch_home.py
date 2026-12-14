#!/usr/bin/env python3
"""One-off patch: adds inner-page CSS, the #learn deep link, and internal links on the home page."""
import os
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PUB = os.path.join(BASE, 'public')

def rw(path, fn):
    p = os.path.join(PUB, path)
    s = open(p, encoding='utf-8').read()
    s2 = fn(s)
    open(p, 'w', encoding='utf-8').write(s2)

# CSS
css = open(os.path.join(BASE, 'tools', 'inner.css'), encoding='utf-8').read()
def f_css(s):
    if '/* ---- inner (SEO) pages ---- */' in s:
        return s
    return s.rstrip('\n') + '\n' + css
rw('css/style.css', f_css)

# main.js: /#learn deep link
marker = "  // Elegant dropdowns: the native <select> keeps the value"
add = "  if (location.hash === '#learn') { setTab('learn'); }\n\n"
def f_js(s):
    if "location.hash === '#learn'" in s:
        return s
    assert marker in s
    return s.replace(marker, add + marker, 1)
rw('js/main.js', f_js)

# index.html
def f_html(s):
    if 'class="more"' not in s:
        for h, href in {'<h3>Hair</h3>': '/hair-salon-kanpur/', '<h3>Skin &amp; Care</h3>': '/skin-care-facials-kanpur/', '<h3>Makeup</h3>': '/bridal-makeup-kanpur/'}.items():
            i = s.index(h)
            j = s.index('</ul>', i) + 5
            s = s[:j] + f'<a class="more" href="{href}">Learn more →</a>' + s[j:]
        s = s.replace('data-pick="Learning course">Enquire About Courses</a>',
                      'data-pick="Learning course">Enquire About Courses</a> <a class="btn outline" href="/beauty-academy-kanpur/">About the Academy</a>')
        s = s.replace('Naubasta: Krishna Vihar, Taudhakpur Rd, Galla Mandi, Kanpur 208021',
                      '<a href="/salon-naubasta-kanpur/">Naubasta: Krishna Vihar, Taudhakpur Rd, Galla Mandi, Kanpur 208021</a>')
        s = s.replace('Krishna Nagar: Bangali Colony, Kanpur 208007',
                      '<a href="/salon-krishna-nagar-kanpur/">Krishna Nagar: Bangali Colony, Kanpur 208007</a>')
        foot = ('  <nav class="foot-links" aria-label="Pages"><a href="/bridal-makeup-kanpur/">Bridal Makeup</a><a href="/hair-salon-kanpur/">Hair</a>'
                '<a href="/skin-care-facials-kanpur/">Skin Care &amp; Facials</a><a href="/beauty-academy-kanpur/">Beauty Academy</a>'
                '<a href="/salon-naubasta-kanpur/">Naubasta Branch</a><a href="/salon-krishna-nagar-kanpur/">Krishna Nagar Branch</a></nav>\n')
        s = s.replace('  <p class="copy">', foot + '  <p class="copy">', 1)
    return s.replace('?v=20261213f', '?v=20261213g')
rw('index.html', f_html)
print('patched')
