#!/usr/bin/env python3
"""Builds the SEO landing pages into public/<slug>/index.html.
Run from the project root:  python3 tools/build_pages.py
Facts used here come only from the site itself (services, addresses, hours, rating, real Google reviews)."""
import json, os, html, datetime

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public')
SITE = 'https://queenssalonacademy.com'
V = '20261217a'          # asset version (bump when CSS/JS change)
PHONE = '+91 96486 76976'
TEL = '+919648676976'
today = datetime.date.today().isoformat()

PAGES_NAV = [
    ('bridal-makeup-kanpur', 'Bridal Makeup'),
    ('hair-salon-kanpur', 'Hair'),
    ('skin-care-facials-kanpur', 'Skin Care & Facials'),
    ('beauty-academy-kanpur', 'Beauty Academy'),
    ('salon-naubasta-kanpur', 'Naubasta Branch'),
    ('salon-krishna-nagar-kanpur', 'Krishna Nagar Branch'),
    ('gallery', 'Photo Gallery'),
    ('tips', 'Beauty Tips'),
    ('events', 'Events'),
]

REVIEWS = {  # real Google reviews, text as written by the reviewer (same as the home page)
    'kiran': ('Kiran Devi', 'Naubasta', 'I got my bridal makeup and pre-bridal service done from here, it is very good, the staff here is very nice and madam too, you must come once.'),
    'ruchi': ('Ruchi Yadav', 'Naubasta', 'Varsha ji did an amazing job. The haircut was very good, I got it exactly as I wanted. Both her work and behaviour are truly appreciable. Highly recommended.'),
    'priya': ('priya singh', 'Naubasta', 'Got the hair cut and style from the salon, it was totally worth it. Professional staff and good service.'),
    'raj': ('Raj Raj', 'Krishna Nagar', "Found this on Google randomly and it turned out exceptionally satisfying. Thank you so much for the beautiful makeup and hairstyle. Everyone is customer friendly and listens to the customer's needs properly."),
    'shristi': ('Shristi Awasthi', 'Krishna Nagar', "Excellent work and make up done by Queen's beauty salon. I loved the makeup and staff."),
    'preeti': ('Preeti Vishwakarma', 'Krishna Nagar', 'Service is very good... staff is also very supportive.'),
    'pratigya': ('Pratigya Shukla', 'Naubasta', 'Excellent service and amazing experience! The staff is very polite and professional. Highly recommended!'),
    'rakhi': ('Rakhi Pal', 'Naubasta', "I had an amazing experience at Queen's salon!! The ambiance was clean, relaxing and beautiful."),
}

NAUBASTA = dict(name='Naubasta', street='Krishna Vihar, 20, Taudhakpur Rd, Galla Mandi, Naubasta', pin='208021',
                map='https://maps.google.com/maps?ftid=0x399c47b8e84d55a3:0xaf55ea83de425ee0')
KNAGAR = dict(name='Krishna Nagar', street='Bangali Colony, Krishna Nagar', pin='208007',
              map='https://maps.google.com/maps?ftid=0x399c413cad146c29:0x1c26625e64ef2422')

e = html.escape
CHANNEL = 'https://whatsapp.com/channel/0029VafxGKX6RGJH05H85110'
CHANNEL_BLOCK = '''<div class="chan reveal"><div><p class="eyebrow">Stay in the loop</p><h3>Join our WhatsApp Channel</h3><p>Events, beauty tips and offers, straight to your WhatsApp. Your number stays private.</p></div><a class="btn" href="https://whatsapp.com/channel/0029VafxGKX6RGJH05H85110" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" width="17" height="17" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.2 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.3-.7-2.8-1.2-4.6-4-4.7-4.2-.1-.2-1.1-1.5-1.1-2.8s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.9 2.2c.1.2.1.4 0 .5l-.4.6-.4.4c-.1.2-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.2 1 2.2 1.4 2.5 1.5.3.1.5.1.7-.1l.8-1c.2-.3.4-.2.6-.1l2 1c.3.1.5.2.5.3.1.2.1.8-.1 1.4z"/></svg><span>Join the Channel</span></a></div>'''


def quote(keys):
    out = ''
    for k in keys:
        n, b, t = REVIEWS[k]
        out += (f'<figure class="rq reveal"><blockquote>“{e(t)}”</blockquote>'
                f'<figcaption><b>{e(n)}</b> · Google review · {e(b)}</figcaption></figure>')
    return out


def cards(items, cls='three'):
    li = ''.join(f'<article class="reveal"><span class="num">{i+1:02d}</span><h3>{e(t)}</h3><p>{e(d)}</p></article>'
                 for i, (t, d) in enumerate(items))
    return f'<div class="cards {cls}">{li}</div>'


def steps(items):
    li = ''.join(f'<li class="reveal"><b>{i+1}</b><h3>{e(t)}</h3><p>{e(d)}</p></li>' for i, (t, d) in enumerate(items))
    return f'<ol class="steps">{li}</ol>'


def section(cls, inner, head=None):
    h = f'<div class="head reveal"><p class="eyebrow">{e(head[0])}</p><h2>{head[1]}</h2></div>' if head else ''
    return f'<section class="section {cls}"><div class="wrap">{h}{inner}</div></section>'


def prose(*paras, ticks=None):
    p = ''.join(f'<p>{x}</p>' for x in paras)
    t = f'<ul class="ticks">{"".join(f"<li>{e(x)}</li>" for x in ticks)}</ul>' if ticks else ''
    return f'<div class="prose reveal">{p}{t}</div>'


def related(current):
    li = ''.join(f'<a href="/{s}/">{e(t)}</a>' for s, t in PAGES_NAV if s != current)
    return f'<div class="related reveal"><p class="eyebrow">Explore more</p><div>{li}</div></div>'


def cta(title, text, label='Make an Enquiry', href='/#book'):
    return (f'<section class="band"><div class="wrap reveal"><h2>{title}</h2><p>{e(text)}</p>'
            f'<a class="btn dark-btn" href="{href}">{e(label)}</a></div></section>')


def page(slug, title, desc, crumb, h1, lead, body, ld, img=None, img_alt='', cta_html='', og_img='img/gallery/hero-1.jpg',
         primary=('Make an Enquiry', '/#book'), extra_js=()):
    url = f'{SITE}/{slug}/'
    crumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + '/'},
        {"@type": "ListItem", "position": 2, "name": crumb, "item": url}]}
    graph = json.dumps({"@context": "https://schema.org", "@graph": [crumbs] + ld}, ensure_ascii=False, separators=(',', ':'))
    hero_img = (f'<div class="phero-img" style="--img:url(\'/{img}\')" role="img" aria-label="{e(img_alt)}"></div>' if img else '')
    foot_links = ''.join(f'<a href="/{s}/">{e(t)}</a>' for s, t in PAGES_NAV)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#14110d">
<link rel="canonical" href="{url}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/{og_img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="/img/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500;600&family=Jost:wght@300;400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/style.css?v={V}">
<script type="application/ld+json">{graph}</script>
</head>
<body class="inner">
<div class="progress" id="progress"></div>
<header class="nav solid" id="nav">
  <a class="brand" href="/" aria-label="Queen's Salon &amp; Academy home">
    <img src="/img/emblem.png" alt="">
    <span>Queen's<small>Salon &amp; Academy</small></span>
  </a>
  <button class="burger" id="burger" aria-label="Menu" aria-expanded="false"><i></i><i></i></button>
  <nav id="menu">
    <a href="/#services">Services</a>
    <a href="/beauty-academy-kanpur/">Academy</a>
    <a href="/#prices">Prices</a>
    <a href="/gallery/">Gallery</a>
    <a href="/tips/">Tips</a>
    <div class="more"><button type="button" class="more-btn" aria-expanded="false" aria-haspopup="true">More<i></i></button><div class="sub"><a href="/events/">Events</a><a href="/#about">About</a><a href="/#reviews">Reviews</a><a href="/#locations">Locations</a><a href="/#faq">FAQ</a></div></div>
    <a class="btn small" href="/#book">Book Now</a>
    <div class="mfoot"><a href="tel:+919648676976"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/></svg><span>Call</span></a><a href="https://wa.me/919648676976" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.2 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.3-.7-2.8-1.2-4.6-4-4.7-4.2-.1-.2-1.1-1.5-1.1-2.8s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.9 2.2c.1.2.1.4 0 .5l-.4.6-.4.4c-.1.2-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.2 1 2.2 1.4 2.5 1.5.3.1.5.1.7-.1l.8-1c.2-.3.4-.2.6-.1l2 1c.3.1.5.2.5.3.1.2.1.8-.1 1.4z"/></svg><span>WhatsApp</span></a></div>
    <p class="maddr">Naubasta &amp; Krishna Nagar, Kanpur</p>
  </nav>
</header>

<main>
<section class="phero{' has-img' if img else ''}">
  {hero_img}
  <div class="wrap">
    <div class="txt">
      <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>›</span><span aria-current="page">{e(crumb)}</span></nav>
      <h1>{h1}</h1>
      <p class="lead">{lead}</p>
      <div class="row-btn"><a class="btn" href="{primary[1]}">{e(primary[0])}</a><a class="btn ghost" href="tel:{TEL}">Call {PHONE}</a></div>
    </div>
  </div>
</section>
{body}
{cta_html}
</main>

<footer>
  <div class="wrap foot">
    <div><a href="/"><img class="flogo" src="/img/logo.png" alt="Queen's Salon &amp; Academy"></a></div>
    <div><h4>Visit</h4><p><a href="/salon-naubasta-kanpur/">Naubasta: Krishna Vihar, Taudhakpur Rd, Galla Mandi, Kanpur 208021</a></p><p><a href="/salon-krishna-nagar-kanpur/">Krishna Nagar: Bangali Colony, Kanpur 208007</a></p></div>
    <div><h4>Connect</h4><p><a href="tel:{TEL}">{PHONE}</a></p><p><a href="https://wa.me/919648676976" target="_blank" rel="noopener">WhatsApp</a></p><p><a href="https://whatsapp.com/channel/0029VafxGKX6RGJH05H85110" target="_blank" rel="noopener">WhatsApp Channel</a></p><p><a href="https://www.instagram.com/queens_salon.academy/" target="_blank" rel="noopener">Instagram @queens_salon.academy</a></p></div>
  </div>
  <nav class="foot-links" aria-label="Pages">{foot_links}</nav>
  <p class="copy">© <span id="yr"></span> Queen's Salon &amp; Academy, Kanpur</p>
</footer>
<a class="wa" href="https://wa.me/919648676976" target="_blank" rel="noopener" aria-label="Chat on WhatsApp">
  <svg viewBox="0 0 24 24" width="26" height="26" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.2 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.3-.7-2.8-1.2-4.6-4-4.7-4.2-.1-.2-1.1-1.5-1.1-2.8s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.9 2.2c.1.2.1.4 0 .5l-.4.6-.4.4c-.1.2-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.2 1 2.2 1.4 2.5 1.5.3.1.5.1.7-.1l.8-1c.2-.3.4-.2.6-.1l2 1c.3.1.5.2.5.3.1.2.1.8-.1 1.4z"/></svg>
</a>
<script src="/js/page.js?v={V}"></script>
<script src="/js/stats.js?v={V}" defer></script>
{"".join(f'<script src="{j}?v={V}"></script>' for j in extra_js)}
</body>
</html>
'''


def service_ld(name, stype, desc, slug):
    return {"@type": "Service", "name": name, "serviceType": stype, "description": desc,
            "url": f'{SITE}/{slug}/', "areaServed": {"@type": "City", "name": "Kanpur"},
            "provider": {"@type": "BeautySalon", "name": "Queen's Salon & Academy", "url": SITE + '/',
                         "telephone": TEL, "image": SITE + '/img/logo.png'}}


def photo_strip(items):
    f = ''.join(f'<figure class="reveal"><img loading="lazy" src="/{src}" alt="{e(alt)}"></figure>' for src, alt in items)
    return f'<div class="strip">{f}</div>'


def branch_body(b, other, reviews):
    addr = f"{b['street']}, Kanpur, Uttar Pradesh {b['pin']}"
    q = (addr).replace(' ', '+')
    hours = ('<li><b>Hours</b><span>Open daily, 11:00 AM – 9:30 PM</span></li>' if b['name'] == 'Naubasta' else '')
    info = (f'<ul class="facts reveal"><li><b>Address</b><span>{e(addr)}</span></li>{hours}'
            f'<li><b>Phone</b><span><a href="tel:{TEL}">{PHONE}</a></span></li>'
            f'<li><b>Appointments</b><span>Send an enquiry on this website or call; our team will confirm.</span></li></ul>')
    mp = (f'<div class="map reveal"><iframe title="Map of Queen\'s Salon &amp; Academy, {e(b["name"])}" loading="lazy" '
          f'referrerpolicy="no-referrer-when-downgrade" src="https://www.google.com/maps?q={q}&amp;output=embed"></iframe></div>'
          f'<p class="center reveal"><a class="btn" href="{b["map"]}" target="_blank" rel="noopener">Get directions on Google Maps</a></p>')
    return (section('ivory', f'<div class="two-col">{info}<div>{mp}</div></div>', ('Find us', f'Queen\'s Salon &amp; Academy, <em>{e(b["name"])}</em>')) +
            section('dark', prose(
                f"This is our {e(b['name'])} branch in Kanpur. Queen's Salon &amp; Academy offers hair, skin and care, makeup and bridal makeup, nails and mehendi, and beauty training through our Academy. "
                "Tell us what you are looking for when you enquire and our team will confirm the service and a time that suits you.",
                f"Please call {PHONE} if you would like to check that a particular service is available at this branch. We also have a second branch: "
                f"<a href=\"/{other[0]}/\">{e(other[1])}</a>.") + quote(reviews)) +
            section('ivory', related('salon-naubasta-kanpur' if b['name'] == 'Naubasta' else 'salon-krishna-nagar-kanpur')))


def salon_ld(b, hours=False):
    d = {"@type": "BeautySalon", "name": f"Queen's Salon & Academy - {b['name']}", "url": f"{SITE}/",
         "telephone": TEL, "image": SITE + '/img/logo.png', "hasMap": b['map'],
         "address": {"@type": "PostalAddress", "streetAddress": b['street'], "addressLocality": "Kanpur",
                     "addressRegion": "Uttar Pradesh", "postalCode": b['pin'], "addressCountry": "IN"},
         "sameAs": ["https://www.instagram.com/queens_salon.academy/"]}
    if hours:
        d["openingHoursSpecification"] = [{"@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            "opens": "11:00", "closes": "21:30"}]
    return d


STEPS = [('Send an enquiry', 'Tell us what you need, your preferred date and anything we should know.'),
         ('We call you', 'Our team phones to confirm the details and answer your questions.'),
         ('Visit us', 'Come to the branch that suits you and enjoy the service.')]

LOOKS = [('img/gallery/look-1.jpg', 'Bridal makeup in a green and gold dupatta with traditional jewellery'),
         ('img/gallery/look-2.jpg', 'Bridal look in orange lehenga with pearl and kundan jewellery'),
         ('img/gallery/look-3.jpg', 'Smiling bride in orange lehenga with nath and choker set')]

pages = []

# ---------------- Bridal makeup ----------------
slug = 'bridal-makeup-kanpur'
pages.append((slug, page(
    slug, "Bridal Makeup in Kanpur | Queen's Salon & Academy",
    "Bridal makeup, pre-bridal skin care and hair-do in Kanpur at Queen's Salon & Academy. Rated 4.9 on Google. Two branches: Naubasta and Krishna Nagar.",
    'Bridal Makeup', 'Bridal Makeup in <em>Kanpur</em>',
    'Your wedding look, made around you: makeup, hair-do and skin preparation by the team at Queen\'s Salon &amp; Academy.',
    section('ivory', prose(
        "Your wedding is one of the days you will remember for life, and your look should feel like you. At Queen's Salon &amp; Academy in Kanpur, our artists listen first, then create bridal makeup and styling that suits your outfit, your jewellery and your own style.",
        "We are rated 4.9 on Google from 1000+ reviews, and many of our brides also take our pre-bridal services so that skin, hair and makeup work together on the day."),
        ) + section('dark', cards([
            ('Bridal makeup', 'A complete bridal look planned around your outfit, jewellery and the way you like to look.'),
            ('Pre-bridal services', 'Facials, clean-up and skin treatments to prepare your skin before the big day.'),
            ('Hair-do &amp; styling'.replace('&amp;', '&'), 'Hair-do and styling to complete the look, from traditional to contemporary.'),
        ]), ('What we offer', 'For the bride, <em>start to finish</em>')) +
        section('ivory', photo_strip(LOOKS) + quote(['kiran']), ('A look at our work', 'Brides <em>we have styled</em>')) +
        section('dark', steps(STEPS), ('How it works', 'Booking your <em>bridal look</em>')) +
        section('ivory', prose(
            "Share your wedding date, your outfit and any ideas in the notes when you enquire, so our team can plan the look before they call you. "
            "We also do makeup for haldi, mehendi and other wedding functions, and party looks for other occasions. Ask about home visits when you enquire.") + related(slug)),
    [service_ld('Bridal makeup', 'Bridal makeup and styling', "Bridal makeup, pre-bridal skin services and hair-do in Kanpur.", slug)],
    img='img/gallery/hero-2.jpg', img_alt='Bride in a green and gold dupatta with bridal jewellery',
    cta_html=cta('Planning your <em>wedding look?</em>', 'Send an enquiry and our team will call you to plan it.'),
    og_img='img/gallery/hero-2.jpg')))

# ---------------- Hair ----------------
slug = 'hair-salon-kanpur'
pages.append((slug, page(
    slug, "Hair Salon in Kanpur | Queen's Salon & Academy",
    "Haircuts, styling, rebonding, smoothening and colour at Queen's Salon & Academy, Kanpur. Rated 4.9 on Google. Visit our Naubasta or Krishna Nagar branch.",
    'Hair', 'Hair Salon in <em>Kanpur</em>',
    'Tailor-made cuts and styling, rebonding and smoothening by experienced stylists, at our two Kanpur branches.',
    section('ivory', prose(
        "A good haircut starts with a conversation. At Queen's Salon &amp; Academy our stylists ask what you want, look at your hair, and then craft a cut or style that works for you and is easy to live with.",
        "Whether you want a fresh haircut, a new colour, or smoother, more manageable hair, you can book at our Naubasta or Krishna Nagar branch."),
        ) + section('dark', cards([
            ('Haircut &amp; styling'.replace('&amp;', '&'), 'Tailor-made cuts and styling to suit your face, hair type and routine.'),
            ('Rebonding &amp; smoothening'.replace('&amp;', '&'), 'Smoother, straighter, more manageable hair.'),
            ('Colour &amp; treatments'.replace('&amp;', '&'), 'Hair colour and treatments to refresh your look and care for your hair.'),
        ]), ('What we offer', 'Hair services, <em>done properly</em>')) +
        section('ivory', quote(['ruchi', 'priya']), ('What guests say', 'Words from <em>our guests</em>')) +
        section('dark', steps(STEPS), ('How it works', 'Booking your <em>appointment</em>')) +
        section('ivory', prose("Tell us what you have in mind in the notes when you enquire, such as the cut, colour or treatment you want. Our team will call you to confirm the service and a time.") + related(slug)),
    [service_ld('Hair services', 'Hair salon', 'Haircuts, styling, rebonding, smoothening and colour in Kanpur.', slug)],
    cta_html=cta('Ready for a <em>new look?</em>', 'Send an enquiry and our team will call you to confirm.'))))

# ---------------- Skin care ----------------
slug = 'skin-care-facials-kanpur'
pages.append((slug, page(
    slug, "Skin Care & Facials in Kanpur | Queen's Salon & Academy",
    "Facials, clean-up, skin treatments and pre-bridal skin care in Kanpur at Queen's Salon & Academy. Rated 4.9 on Google. Naubasta and Krishna Nagar.",
    'Skin Care &amp; Facials'.replace('&amp;', '&'), 'Skin Care &amp; Facials in <em>Kanpur</em>',
    'Facials and treatments customised for radiant, healthy skin, including pre-bridal skin care.',
    section('ivory', prose(
        "Healthy skin is the best base for any look. At Queen's Salon &amp; Academy we choose facials and treatments to suit your skin, not a one-size-fits-all routine.",
        "If you are getting married, our pre-bridal services help prepare your skin before your makeup is done, so everything works together on the day."),
        ) + section('dark', cards([
            ('Facials &amp; clean-up'.replace('&amp;', '&'), 'Facials and clean-up customised to your skin.'),
            ('Pre-bridal services', 'Skin care to prepare for your wedding, planned with your date in mind.'),
            ('Skin treatments', 'Treatments for radiant, healthy-looking skin.'),
        ]), ('What we offer', 'Skin care, <em>made for you</em>')) +
        section('ivory', quote(['kiran']), ('What guests say', 'A word from <em>a bride</em>')) +
        section('dark', steps(STEPS), ('How it works', 'Booking your <em>appointment</em>')) +
        section('ivory', prose("Tell us about your skin and what you would like in the notes when you enquire. Our team will call you to confirm the right service for you.") + related(slug)),
    [service_ld('Skin care and facials', 'Facials and skin treatments', 'Facials, clean-up, skin treatments and pre-bridal services in Kanpur.', slug)],
    cta_html=cta('Ready for <em>glowing skin?</em>', 'Send an enquiry and our team will call you to confirm.'))))

# ---------------- Academy ----------------
slug = 'beauty-academy-kanpur'
pages.append((slug, page(
    slug, "Beauty Academy in Kanpur | Queen's Salon & Academy",
    "Learn beauty in Kanpur: hair, makeup, skin and nail courses, internships and Grand Makeup Seminars at Queen's Academy. Enquire about fees and batches.",
    'Beauty Academy', 'Beauty Academy in <em>Kanpur</em>',
    "Professional courses taught by working artists, with live practice. Learn beauty and build a career with Queen's Academy.",
    section('ivory', prose(
        "Queen's Academy trains the next generation of beauty professionals with hands-on, practical courses. Our courses are taught by working artists and include live practice, so you learn the way the salon actually works.",
        "We also host Grand Makeup Seminars in Kanpur, where beauty students and professionals learn from our artists. Ask us about fees and batch timings when you enquire.",
        ticks=['Hair styling & cutting', 'Professional makeup artistry', 'Skin & beauty therapy', 'Nail & mehendi courses'])) +
        section('dark', cards([
            ('Learning courses', 'Practical courses in hair, makeup, skin and nails, taught by working artists.'),
            ('Internship', 'Learn hands-on alongside our team.'),
            ('Work with us', "Join the Queen's team as a professional."),
        ]), ('Ways to join', 'Learn, intern <em>or work with us</em>')) +
        section('ivory', f'<figure class="frame wide reveal"><img loading="lazy" src="/img/academy-seminar.jpg" alt="Audience at the Queen\'s Grand Makeup Seminar in Kanpur"><figcaption>Grand Makeup Seminar, Kanpur</figcaption></figure>', ('Seminars', 'Grand <em>Makeup Seminars</em>')) +
        section('dark', steps([('Send an enquiry', 'Choose Learn &amp; Intern, then pick learning course, internship or work with us.'.replace('&amp;', '&')),
                               ('We call you', 'Our team explains the courses, fees and batch timings.'),
                               ('Get started', 'Join a batch or discuss the internship or role with our team.')]),
                ('How it works', 'Joining the <em>Academy</em>')) +
        section('ivory', related(slug)),
    [service_ld('Beauty academy courses', 'Beauty training courses', 'Hair, makeup, skin and nail courses, internships and makeup seminars in Kanpur.', slug)],
    img='img/academy-seminar.jpg', img_alt="Audience at the Queen's Grand Makeup Seminar in Kanpur",
    cta_html=cta('Ready to <em>start learning?</em>', 'Send an enquiry and our academy team will call you.', 'Enquire About Learning', '/#learn'),
    og_img='img/academy-seminar.jpg', primary=('Enquire About Learning', '/#learn'))))

# ---------------- Branch pages ----------------
slug = 'salon-naubasta-kanpur'
pages.append((slug, page(
    slug, "Queen's Salon in Naubasta, Kanpur | Branch & Directions",
    "Queen's Salon & Academy, Naubasta, Kanpur: Krishna Vihar, Taudhakpur Rd, Galla Mandi. Open daily 11 AM to 9:30 PM. Hair, makeup, skin and nail services.",
    'Naubasta Branch', 'Our <em>Naubasta</em> Branch',
    'Krishna Vihar, 20, Taudhakpur Rd, Galla Mandi, Naubasta, Kanpur. Open daily 11:00 AM – 9:30 PM.',
    branch_body(NAUBASTA, ('salon-krishna-nagar-kanpur', 'Krishna Nagar'), ['kiran', 'pratigya', 'rakhi']),
    [salon_ld(NAUBASTA, hours=True)],
    cta_html=cta('Visit us in <em>Naubasta</em>', 'Send an enquiry and our team will confirm your appointment.'))))

slug = 'salon-krishna-nagar-kanpur'
pages.append((slug, page(
    slug, "Queen's Salon in Krishna Nagar, Kanpur | Directions",
    "Queen's Salon & Academy, Krishna Nagar, Kanpur: Bangali Colony. Hair, makeup, bridal, skin and nail services. Call +91 96486 76976 for an appointment.",
    'Krishna Nagar Branch', 'Our <em>Krishna Nagar</em> Branch',
    'Bangali Colony, Krishna Nagar, Kanpur, Uttar Pradesh 208007. Call us to book your appointment.',
    branch_body(KNAGAR, ('salon-naubasta-kanpur', 'Naubasta'), ['raj', 'shristi', 'preeti']),
    [salon_ld(KNAGAR)],
    cta_html=cta('Visit us in <em>Krishna Nagar</em>', 'Send an enquiry and our team will confirm your appointment.'))))


# ---------------- Gallery ----------------
# To add a photo: put the file in public/img/gallery/, add a line below, run this script again.
# 'src' = thumbnail, 'full' = larger file shown full screen, 'ig' = Instagram post link (optional).
GALLERY = [
    dict(src='img/gallery/look-15.jpg', full='img/gallery/look-15.jpg', cat='party', cap='Party glam makeup',
         alt='Party glam makeup with pink shimmer eyes and glossy lips, pearl hair clip and sequin outfit',
         ig='https://www.instagram.com/share/BpM6FKLClF'),
    dict(src='img/gallery/look-14.jpg', full='img/gallery/look-14.jpg', cat='themed', cap='Character makeup',
         alt='Character makeup as Goddess Durga with a crown, trident and gold jewellery in a red saree',
         ig='https://www.instagram.com/share/GHQeYnzc3'),
    dict(src='img/gallery/look-13.jpg', full='img/gallery/look-13.jpg', cat='themed', cap='Character makeup',
         alt='Character makeup transformation as Goddess Kali with a crown, gold jewellery and blue face paint',
         ig='https://www.instagram.com/share/EKdmo7Jcc'),
    dict(src='img/gallery/look-12.jpg', full='img/gallery/look-12.jpg', cat='themed', cap='Themed look',
         alt='Themed Radha-style look in a blue and green outfit with floral jewellery and a paisley headpiece',
         ig='https://www.instagram.com/share/Gd2CFNnjn'),
    dict(src='img/gallery/look-11.jpg', full='img/gallery/look-11.jpg', cat='academy', cap='Seminar showcase',
         alt='Model twirling in a pastel green and gold lehenga on the ramp at a Queen\'s Academy seminar',
         ig='https://www.instagram.com/share/EPWpXpDmD'),
    dict(src='img/gallery/look-10.jpg', full='img/gallery/look-10.jpg', cat='bridal', cap='Bridal makeup',
         alt='Bride seated on a red and gold throne in a pink saree with a green dupatta and gold jewellery',
         ig='https://www.instagram.com/share/QZDC_JnPQ'),
    dict(src='img/gallery/look-9.jpg', full='img/gallery/look-9.jpg', cat='bridal', cap='Bridal makeup',
         alt='Bridal makeup in a red lehenga with emerald and diamond jewellery, nath and mehendi hands',
         ig='https://www.instagram.com/share/E-BeUdatd'),
    dict(src='img/gallery/look-8.jpg', full='img/gallery/look-8.jpg', cat='bridal', cap='Bridal makeup',
         alt='Bridal makeup in a red lehenga with gold jewellery, nath and mehendi hands',
         ig='https://www.instagram.com/share/EAtbNQKe-'),
    dict(src='img/gallery/look-1.jpg', full='img/gallery/hero-2.jpg', cat='bridal', cap='Bridal makeup',
         alt='Bridal makeup in a green and gold dupatta with traditional jewellery', ig=None),
    dict(src='img/gallery/look-4.jpg', full='img/gallery/look-4.jpg', cat='haldi', cap='Haldi ceremony',
         alt='Haldi ceremony look in a yellow saree with floral jewellery and rose petals', ig=None),
    dict(src='img/gallery/look-2.jpg', full='img/gallery/hero-3.jpg', cat='bridal', cap='Bridal look',
         alt='Bridal look in orange lehenga with pearl and kundan jewellery', ig=None),
    dict(src='img/gallery/look-5.jpg', full='img/gallery/look-5.jpg', cat='haldi', cap='Haldi makeup',
         alt='Haldi ceremony makeup with gold jewellery and pearl armlets', ig=None),
    dict(src='img/gallery/look-3.jpg', full='img/gallery/hero-1.jpg', cat='bridal', cap='Bridal makeup',
         alt='Smiling bride in orange lehenga with nath and choker set', ig=None),
    dict(src='img/gallery/look-7.jpg', full='img/gallery/look-7.jpg', cat='bridal', cap='Bridal makeup', desk_only=True,
         alt='Bridal makeup in a pastel pink lehenga with green and pearl jewellery', ig='https://www.instagram.com/share/Fv_qmuOU7'),
    dict(src='img/gallery/look-6.jpg', full='img/gallery/look-6.jpg', cat='haldi', cap='Haldi shoot',
         alt='Haldi shoot with water splash, yellow saree and mehendi hands', ig=None),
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
    return section('ivory', f'<div class="gal">{"".join(gallery_tile(g) for g in GALLERY)}</div>')


slug = 'gallery'
gal_ld = {"@type": "ImageGallery", "name": "Queen's Salon & Academy photo gallery", "url": f'{SITE}/{slug}/',
          "image": [{"@type": "ImageObject", "contentUrl": f'{SITE}/{g["full"]}', "caption": g['cap'], "description": g['alt']} for g in GALLERY]}
pages.append((slug, page(
    slug, "Photo Gallery | Queen's Salon & Academy, Kanpur",
    "Photos of bridal makeup, haldi and party looks and themed character makeup from Queen's Salon & Academy in Kanpur. Tap a photo to view it full screen.",
    'Photo Gallery', 'Our <em>Photo Gallery</em>',
    'Bridal looks, haldi, party and themed makeup. Tap any photo to view it full screen.',
    gallery_body(), [gal_ld],
    cta_html=('<section class="band"><div class="wrap reveal"><h2>Follow us on <em>Instagram</em></h2>'
              '<p>See our latest work at @queens_salon.academy.</p>'
              '<a class="btn dark-btn" href="https://www.instagram.com/queens_salon.academy/" target="_blank" rel="noopener">Open Instagram</a></div></section>'),
    extra_js=['/js/gallery.js'], og_img='img/gallery/hero-2.jpg')))


# ---------------- Beauty Tips (articles from content/articles/*.md) ----------------
import re, glob
CONTENT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'content', 'articles')


def inline(s):
    s = e(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    return re.sub(r'\*(.+?)\*', r'<em>\1</em>', s)


def read_article(path):
    raw = open(path, encoding='utf-8').read()
    _, fm, body = raw.split('---', 2)
    meta = dict(l.split(': ', 1) for l in fm.strip().splitlines() if ': ' in l)
    out, ul, readtime, after_hr = [], False, '', False
    for line in body.strip().splitlines():
        l = line.strip()
        if ul and not l.startswith('- '):
            out.append('</ul>'); ul = False
        if not l or l.startswith('# '):
            continue
        if re.fullmatch(r'\*[^*]+read\*', l):
            readtime = l.strip('*'); continue
        if l == '---':
            out.append('<hr>'); after_hr = True; continue
        if l.startswith('## '):
            out.append(f'<h2>{inline(l[3:])}</h2>')
        elif l.startswith('- '):
            if not ul: out.append('<ul>'); ul = True
            out.append(f'<li>{inline(l[2:])}</li>')
        else:
            out.append(f'<p class="{"closer" if after_hr else ""}">{inline(l)}</p>')
    if ul: out.append('</ul>')
    meta['html'] = '\n'.join(out); meta['readtime'] = readtime
    return meta


articles = [read_article(f) for f in sorted(glob.glob(os.path.join(CONTENT, '*.md'))) if 'published' in open(f, encoding='utf-8').read().split('---')[1]]
articles.sort(key=lambda a: a['date'], reverse=True)
WA_TIP = 'https://wa.me/919648676976?text=Hi%20Queen%27s%20Salon%2C%20I%20read%20your%20tips%20and%20would%20like%20some%20advice.'

for a in articles:
    slug = f"tips/{a['slug']}"
    a['url'] = f'/{slug}/'
    body = section('ivory', f'<article class="prose art reveal"><p class="meta">{e(a["readtime"])} · {datetime.date.fromisoformat(a["date"]).strftime("%-d %B %Y")}</p>{a["html"]}'
                            f'<p class="center"><a class="btn" href="{WA_TIP}" target="_blank" rel="noopener">Message us on WhatsApp</a></p></article>'
                            + CHANNEL_BLOCK + related('tips'))
    ld = {"@type": "Article", "headline": a['title'], "description": a['description'], "datePublished": a['date'],
          "dateModified": a['date'], "mainEntityOfPage": f'{SITE}/{slug}/', "image": SITE + '/img/gallery/hero-1.jpg',
          "author": {"@type": "Organization", "name": "Queen's Salon & Academy"},
          "publisher": {"@type": "Organization", "name": "Queen's Salon & Academy", "logo": {"@type": "ImageObject", "url": SITE + '/img/logo.png'}}}
    pages.append((slug, page(slug, f"{a['title']} | Queen's Salon & Academy, Kanpur", a['description'], 'Beauty Tips',
                             e(a['title']), e(a['description']), body, [ld], og_img='img/gallery/hero-1.jpg')))

if articles:
    items = ''.join(f'<article class="reveal"><span class="num">{i+1:02d}</span><h3><a href="{a["url"]}">{e(a["title"])}</a></h3>'
                    f'<p>{e(a["description"])}</p><a class="more" href="{a["url"]}">Read the tips →</a></article>'
                    for i, a in enumerate(articles))
    pages.append(('tips', page('tips', "Beauty Tips | Queen's Salon & Academy, Kanpur",
                               "Quick, easy beauty and skin care tips from the team at Queen's Salon & Academy in Kanpur.",
                               'Beauty Tips', 'Beauty <em>Tips</em>', 'Short, easy tips from our team. Each one takes about two minutes to read.',
                               section('ivory', f'<div class="cards three tipcards">{items}</div>' + CHANNEL_BLOCK),
                               [{"@type": "Blog", "name": "Queen's Salon & Academy Beauty Tips", "url": SITE + '/tips/', "inLanguage": "en",
                                 "publisher": {"@type": "BeautySalon", "name": "Queen's Salon & Academy", "url": SITE + '/'},
                                 "blogPost": [{"@type": "BlogPosting", "headline": a['title'], "url": SITE + a['url'], "datePublished": a['date']} for a in articles]}])))


# ---------------- Events page (list is loaded live from /api/events.php) ----------------
ev_body = section('ivory', '<div id="events-app" class="events" aria-live="polite"><p class="center">Loading events...</p></div>'
                  '<noscript><p class="center">Please turn on JavaScript to see events, or call us on ' + PHONE + '.</p></noscript>'
                  + CHANNEL_BLOCK)
pages.append(('events', page('events', "Events, Seminars & Classes | Queen's Salon & Academy, Kanpur",
                             "Upcoming seminars, classes, workshops and special days at Queen's Salon & Academy in Kanpur. Register online.",
                             'Events', 'Upcoming <em>Events</em>', 'Seminars, classes and special days at Queen\'s. Pick an event and register in a minute.',
                             ev_body, [{"@type": "CollectionPage", "name": "Events at Queen's Salon & Academy", "url": SITE + '/events/', "inLanguage": "en",
                                        "description": "Seminars, classes, workshops and special days at Queen's Salon & Academy in Kanpur.",
                                        "about": {"@type": "BeautySalon", "name": "Queen's Salon & Academy", "url": SITE + '/'}}], extra_js=['/js/events.js'])))

for slug, content in pages:
    d = os.path.join(ROOT, slug)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(content)
    print('wrote', slug)

# sitemap
urls = [('', '1.0', 'weekly')] + [(s + '/', '0.8', 'monthly') for s, _ in PAGES_NAV] + [(a['url'].strip('/') + '/', '0.7', 'monthly') for a in articles]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
for u, p, c in urls:
    sm += f'  <url><loc>{SITE}/{u}</loc><lastmod>{today}</lastmod><changefreq>{c}</changefreq><priority>{p}</priority></url>\n'
sm += '</urlset>\n'
open(os.path.join(ROOT, 'sitemap.xml'), 'w').write(sm)
print('wrote sitemap.xml')
