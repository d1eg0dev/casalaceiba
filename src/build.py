#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Casa La Ceiba — static site generator.

    python3 src/build.py

Reads src/content.py and writes every page in the repository root.
Nothing else is needed: no npm, no dependencies, Python 3.8+.
"""
import json
import os
import re
import shutil
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import content as C  # noqa: E402

S = C.SITE
TODAY = date.today().isoformat()

# ── little helpers ────────────────────────────────────────────────────────────


def esc(t):
    return (str(t).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def url(path=""):
    return S["domain"].rstrip("/") + "/" + path.lstrip("/")


def pabs(name):
    """Absolute URL for a photo — metadata must never carry a relative path."""
    u = C.P(name)
    if u.startswith("http"):
        return u
    return url(u.replace("@@B@@", ""))


def rel(depth):
    """Root-relative links work on a custom domain; keep them absolute-from-root."""
    return "/"


ICONS = {
    "chef":   '<path d="M7 21h10M6 13h12v3a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2v-3Z"/><path d="M12 3a3 3 0 0 0-3 3 3 3 0 0 0-2 5.2V13h10v-1.8A3 3 0 0 0 15 6a3 3 0 0 0-3-3Z"/>',
    "butler": '<circle cx="12" cy="7" r="3.2"/><path d="M4.5 21a7.5 7.5 0 0 1 15 0"/><path d="M12 10.5 10 21M12 10.5 14 21"/>',
    "glass":  '<path d="M7 3h10l-1.2 6.2A4 4 0 0 1 11.9 12h-.3a4 4 0 0 1-3.9-2.8L7 3Z"/><path d="M12 12v8M8.5 20h7"/>',
    "bed":    '<path d="M3 18v-7h18v7M3 18v2M21 18v2M3 11V7M7 11V9h5v2"/>',
    "bell":   '<path d="M3 18h18M5 18a7 7 0 0 1 14 0M12 5v-2"/><circle cx="12" cy="4" r="1"/>',
    "leaf":   '<path d="M4 20c0-8 6-14 16-14 0 10-6 14-12 14H4Z"/><path d="M4 20c4-4 8-7 12-8.5"/>',
    "basket": '<path d="M3 9h18l-1.6 10.2A2 2 0 0 1 17.4 21H6.6a2 2 0 0 1-2-1.8L3 9Z"/><path d="m8 9 2-5M16 9l-2-5"/>',
    "car":    '<path d="M4 16v3M20 16v3M3 16h18v-4l-2-5H5L3 12v4Z"/><circle cx="7.5" cy="16" r="1.4"/><circle cx="16.5" cy="16" r="1.4"/>',
    "map":    '<path d="m3 6 6-2 6 2 6-2v14l-6 2-6-2-6 2V6Z"/><path d="M9 4v14M15 6v14"/>',
    "shirt":  '<path d="M8 3 4 5.5 6 10l2-.8V21h8V9.2l2 .8 2-4.5L16 3l-2 2h-4L8 3Z"/>',
    "music":  '<path d="M9 18V5l11-2v13"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="17.5" cy="16" r="2.5"/>',
    "spa":    '<path d="M12 21c0-5 3-8 8-8-1 5-4 8-8 8ZM12 21c0-5-3-8-8-8 1 5 4 8 8 8Z"/><path d="M12 21c0-6 2-10 2-10s2 4 2 10"/>',
}


def icon(name):
    return ('<svg viewBox="0 0 24 24" aria-hidden="true">%s</svg>'
            % ICONS.get(name, ICONS["leaf"]))


# ── shared chrome ─────────────────────────────────────────────────────────────


def nav_html(active):
    links = "".join(
        '<a href="@@B@@%s/"%s>%s</a>' % (
            C.PAGES[k]["slug"], ' aria-current="page"' if k == active else "",
            esc(C.PAGES[k]["nav"]))
        for k in C.NAV)
    drawer = "".join(
        '<a href="@@B@@%s/">%s</a>' % (C.PAGES[k]["slug"], esc(C.PAGES[k]["nav"]))
        for k in C.NAV)
    return """
<header class="nav" id="nav">
  <nav class="nav-links" aria-label="Main">{links}</nav>
  <a class="wordmark" href="@@B@@"><b>{name}</b><span>{locality}</span></a>
  <div class="nav-right">
    <a href="@@B@@inquire/" class="btn btn-light">Inquire</a>
    <button class="burger" id="burger" aria-label="Menu" aria-expanded="false"><i></i><i></i></button>
  </div>
</header>

<div class="drawer" id="drawer">
  <a href="@@B@@">Home</a>
  {drawer}
  <a href="@@B@@inquire/">Inquire</a>
  <div class="d-contact">
    <a href="tel:{tel_mx}">{phone_mx}</a>
    <a href="tel:{tel_us}">{phone_us}</a>
    <a href="mailto:{email}">{email}</a>
  </div>
</div>
""".format(links=links, drawer=drawer, name=esc(S["name"]), locality=esc(S["locality"]),
           tel_mx=S["phone_mx"].replace(" ", ""), tel_us=S["phone_us"].replace(" ", ""),
           phone_mx=esc(S["phone_mx"]), phone_us=esc(S["phone_us"]), email=esc(S["email"]))


def booking_bar(inline=False):
    return """
<div class="booking{cls}">
  <form class="booking-inner" id="bkForm">
    <div class="bk-field"><label for="bkIn">Arrival</label><input type="date" id="bkIn"></div>
    <div class="bk-field"><label for="bkOut">Departure</label><input type="date" id="bkOut"></div>
    <div class="bk-field"><label for="bkGuests">Guests</label><select id="bkGuests"></select></div>
    <div class="bk-field"><label for="bkRooms">Bedrooms</label><select id="bkRooms"></select></div>
    <div class="bk-submit"><button type="submit">Check availability</button></div>
  </form>
</div>""".format(cls=" inline" if inline else "")


def cta_band(photo, heading, text):
    return """
<section class="cta">
  <img src="{img}" alt="" loading="lazy">
  <div class="cta-body">
    <h2>{h}</h2>
    <p>{t}</p>
    <a class="btn btn-light" href="@@B@@inquire/">Check availability</a>
  </div>
</section>""".format(img=C.P(photo), h=esc(heading), t=esc(text))


def footer_html():
    nav = "".join('<li><a href="@@B@@%s/">%s</a></li>' % (C.PAGES[k]["slug"], esc(C.PAGES[k]["nav"]))
                  for k in C.NAV)
    suites = "".join('<li><a href="@@B@@suites/%s/">%s</a></li>' % (s["slug"], esc(s["name"]))
                     for s in C.SUITES[:5])
    return """
<footer class="footer">
  <div class="wrap">
    <div class="footer-grid">
      <div>
        <h4>{name}</h4>
        <p style="margin-top:14px;max-width:32ch;font-size:14px">A private villa on Costa Careyes,
          Jalisco — the Mexican Pacific.</p>
      </div>
      <div><p class="f-title">Explore</p><ul>{nav}<li><a href="@@B@@inquire/">Inquire</a></li></ul></div>
      <div><p class="f-title">Suites</p><ul>{suites}<li><a href="@@B@@suites/">All eight</a></li></ul></div>
      <div><p class="f-title">Contact</p><ul>
        <li><a href="tel:{tel_mx}">{phone_mx}</a></li>
        <li><a href="tel:{tel_us}">{phone_us}</a></li>
        <li><a href="mailto:{email}">{email}</a></li>
        <li style="margin-top:10px;line-height:1.6">{street},<br>{locality} {postal},<br>{region}, Mexico</li>
      </ul></div>
    </div>
    <div class="footer-bot">
      <span>&copy; <span id="yr"></span> {name}. All rights reserved.</span>
      <span>Site by {credit}</span>
    </div>
  </div>
</footer>

<div class="mcta" id="mcta">
  <a href="https://wa.me/{wa}" target="_blank" rel="noopener">WhatsApp</a>
  <a href="@@B@@inquire/">Check availability</a>
</div>

<div class="lb" id="lb" role="dialog" aria-modal="true" aria-label="Photo">
  <button class="lb-x" id="lbX" aria-label="Close">&times;</button>
  <button class="lb-arrow lb-prev" id="lbPrev" aria-label="Previous">&lsaquo;</button>
  <img id="lbImg" alt="">
  <button class="lb-arrow lb-next" id="lbNext" aria-label="Next">&rsaquo;</button>
  <div class="lb-cap" id="lbCap"></div>
</div>

<div class="toast" id="toast" role="status" aria-live="polite"></div>
""".format(name=esc(S["name"]), nav=nav, suites=suites,
           tel_mx=S["phone_mx"].replace(" ", ""), tel_us=S["phone_us"].replace(" ", ""),
           phone_mx=esc(S["phone_mx"]), phone_us=esc(S["phone_us"]), email=esc(S["email"]),
           street=esc(S["street"]), locality=esc(S["locality"]), postal=S["postal"],
           region=esc(S["region"]), credit=esc(S["credit"]), wa=S["whatsapp"])


# ── structured data ───────────────────────────────────────────────────────────

AMENITIES = ["Infinity pool", "Tennis court", "Yoga studio", "Air conditioning",
             "High-speed WiFi", "Private chef", "Butler service", "Housekeeping",
             "Concierge", "Free parking", "Ocean view", "Outdoor shower"]


def ld_business():
    return {
        "@context": "https://schema.org",
        "@type": ["LodgingBusiness", "VacationRental"],
        "@id": url("#villa"),
        "name": S["name"],
        "description": C.PAGES["home"]["desc"],
        "url": url(),
        "telephone": S["phone_mx"],
        "email": S["email"],
        "image": [pabs(C.PAGES["home"]["hero"]), pabs("DJI_0738"), pabs("DJI_0765")],
        "address": {
            "@type": "PostalAddress",
            "streetAddress": S["street"],
            "addressLocality": S["locality"],
            "addressRegion": S["region"],
            "postalCode": S["postal"],
            "addressCountry": S["country"],
        },
        "geo": {"@type": "GeoCoordinates", "latitude": S["lat"], "longitude": S["lng"]},
        "checkinTime": S["checkin"],
        "checkoutTime": S["checkout"],
        "petsAllowed": False,
        "smokingAllowed": False,
        "numberOfRooms": len(C.SUITES),
        "occupancy": {"@type": "QuantitativeValue", "maxValue": S["max_guests"], "unitText": "guests"},
        "amenityFeature": [
            {"@type": "LocationFeatureSpecification", "name": a, "value": True} for a in AMENITIES
        ],
        "containsPlace": [
            {"@type": "Accommodation", "name": s["name"], "url": url("suites/%s/" % s["slug"])}
            for s in C.SUITES
        ],
    }


def ld_breadcrumb(trail):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": url(u)}
            for i, (n, u) in enumerate(trail)
        ],
    }


def ld_suite(s):
    return {
        "@context": "https://schema.org",
        "@type": "Accommodation",
        "name": s["name"],
        "description": s["summary"],
        "url": url("suites/%s/" % s["slug"]),
        "image": [pabs(p) for p in s["photos"]],
        "containedInPlace": {"@type": "LodgingBusiness", "name": S["name"], "@id": url("#villa")},
        "amenityFeature": [
            {"@type": "LocationFeatureSpecification", "name": f, "value": True} for f in s["features"]
        ],
    }


# ── the page shell ────────────────────────────────────────────────────────────

SHELL = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#1B1E19">
<link rel="icon" href="@@B@@assets/favicon.png">

<meta property="og:type" content="website">
<meta property="og:site_name" content="{site}">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{ogimage}">
<meta property="og:image:alt" content="{site} — {locality}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{ogimage}">

<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{preconnect}
<link rel="preload" as="image" href="{ogimage}" fetchpriority="high">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;1,300;1,400&family=Jost:wght@300;400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="@@B@@assets/css/site.css">

{jsonld}
</head>
<body class="{bodyclass}">
{nav}
{body}
{footer}
<script>window.CEIBA={cfg};</script>
<script src="@@B@@assets/js/site.js" defer></script>
</body>
</html>
"""


def render(key, body, jsonld, bodyclass="", title=None, desc=None, canonical=None, ogimage=None):
    page = C.PAGES.get(key, {})
    blocks = "\n".join(
        '<script type="application/ld+json">%s</script>' % json.dumps(d, ensure_ascii=False, separators=(",", ":"))
        for d in jsonld)
    cfg = {
        "web3formsKey": C.FORM["web3forms_key"],
        "endpoint": C.FORM["endpoint"],
        "email": S["email"],
        "whatsapp": S["whatsapp"],
        "maxGuests": S["max_guests"],
        "minBedrooms": S["min_bedrooms"],
        "maxBedrooms": S["max_bedrooms"],
        "base": "@@B@@",
    }
    pre = ""
    if C.PHOTO_BASE.startswith("http"):
        host = re.match(r"https?://[^/]+", C.PHOTO_BASE).group(0)
        pre = '<link rel="preconnect" href="%s" crossorigin>' % host
    return SHELL.format(
        title=esc(title or page.get("title", S["name"])),
        desc=esc(desc or page.get("desc", "")),
        canonical=canonical or url(page.get("slug", "") + ("/" if page.get("slug") else "")),
        ogimage=ogimage or pabs(page.get("hero", "DSC_1079")),
        site=esc(S["name"]), locality=esc(S["locality"]),
        preconnect=pre, jsonld=blocks, nav=nav_html(key), body=body,
        footer=footer_html(), cfg=json.dumps(cfg, ensure_ascii=False),
        bodyclass=bodyclass)


def hero(key, full=False):
    p = C.PAGES[key]
    return """
<section class="hero {cls}">
  <img class="hero-img" src="{img}" alt="{alt}" fetchpriority="high">
  <div class="hero-inner">
    <p class="eyebrow">{kicker}</p>
    <h1>{h1}</h1>
    <p class="hero-sub">{sub}</p>
  </div>
  {cue}
</section>""".format(
        cls="full" if full else "page", img=C.P(p["hero"]),
        alt=esc(p["h1"] + " — " + S["name"] + ", " + S["locality"]),
        kicker=esc(p["kicker"]), h1=esc(p["h1"]), sub=esc(p["sub"]),
        cue='<div class="scroll-cue">Scroll</div>' if full else "")


def crumb(trail):
    bits = []
    for i, (n, u) in enumerate(trail):
        if i == len(trail) - 1:
            bits.append("<span aria-current='page'>%s</span>" % esc(n))
        else:
            bits.append('<a href="@@B@@%s">%s</a>' % (u.lstrip("/"), esc(n)))
    return '<nav class="crumb" aria-label="Breadcrumb">%s</nav>' % "<span>/</span>".join(bits)


# ── pages ─────────────────────────────────────────────────────────────────────


def page_home():
    cards = "".join("""
      <article class="card">
        <img src="{img}" alt="{alt}" loading="lazy">
        <span class="badge">{stat}</span>
        <div class="card-body"><h4>{t}</h4><p>{p}</p></div>
      </article>""".format(img=C.P(b["photo"]), alt=esc(b["title"] + " at " + S["name"]),
                           stat=esc(b["stat"]), t=esc(b["title"]), p=esc(b["text"]))
        for b in C.HOUSE_BLOCKS[:3])

    suites = "".join("""
      <a class="suite-card" href="@@B@@suites/{slug}/">
        <div class="shot"><span class="n">{n}</span>
          <img src="{img}" alt="{alt}" loading="lazy"></div>
        <h3>{name}</h3><p>{sum}</p>
      </a>""".format(slug=s["slug"], n="%02d" % (i + 1), img=C.P(s["photos"][0]),
                     alt=esc(s["name"] + " suite at " + S["name"]),
                     name=esc(s["name"]), sum=esc(s["summary"]))
        for i, s in enumerate(C.SUITES))

    beaches = "".join("""
      <article class="card">
        <img src="{img}" alt="{alt}" loading="lazy">
        <span class="badge">{time}</span>
        <div class="card-body"><h4>{n}</h4><p>{note}</p></div>
      </article>""".format(img=C.P(b["photo"]), alt=esc(b["name"] + " near " + S["name"]),
                           time=esc(b["time"]), n=esc(b["name"]), note=esc(b["note"]))
        for b in C.BEACHES)

    body = """
{hero}
{booking}

<section class="section tight">
  <div class="wrap">
    <div class="stats rv">
      <div class="stat"><b>18</b><span>Guests</span></div>
      <div class="stat"><b>8</b><span>Rooms</span></div>
      <div class="stat"><b>4&ndash;7</b><span>Bedrooms rented</span></div>
      <div class="stat"><b>24/7</b><span>Private staff</span></div>
      <div class="stat"><b>7 min</b><span>To the beach</span></div>
    </div>
  </div>
</section>

<section class="section" style="padding-top:clamp(40px,5vw,70px)">
  <div class="wrap">
    <p class="pull rv">The whole house, the whole staff, and no one else.</p>
  </div>
</section>

<div class="break rv"><img src="{break1}" alt="The terrace at Casa La Ceiba at dusk" loading="lazy"></div>

<section class="section">
  <div class="wrap">
    <div class="shead rv">
      <div><p class="eyebrow">The house</p><h2>Where the jungle stops</h2></div>
      <a class="btn btn-outline" href="@@B@@the-house/">See the house</a>
    </div>
    <div class="cards rv">{cards}</div>
  </div>
</section>

<section class="section band">
  <div class="wrap">
    <div class="shead rv">
      <div><p class="eyebrow">The rooms</p><h2>Eight rooms, one house</h2></div>
      <a class="btn btn-light" href="@@B@@suites/">All eight suites</a>
    </div>
    <div class="rail rv" data-rail="suites">{suites}</div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="shead rv">
      <div><p class="eyebrow">The destination</p><h2>Four beaches, fifteen minutes</h2></div>
      <a class="btn btn-outline" href="@@B@@careyes/">Explore Careyes</a>
    </div>
    <div class="cards rv">{beaches}</div>
  </div>
</section>

{cta}
""".format(hero=hero("home", full=True), booking=booking_bar(),
           break1=C.P("DJI_0769"), cards=cards, suites=suites, beaches=beaches,
           cta=cta_band("TERRAZA-DAYBEDS", "Your dates, our proposal",
                        "Tell us when and how many. We reply with availability and a full quote, "
                        "usually within a few hours."))

    return render("home", body, [ld_business()], bodyclass="has-full-hero")


def page_house():
    rows = ""
    for i, b in enumerate(C.HOUSE_BLOCKS):
        rows += """
      <div class="row rv{flip}">
        <div class="row-media">
          <img src="{img}" alt="{alt}" loading="lazy">
          <span class="stat-tag">{stat}</span>
        </div>
        <div class="row-body"><h3>{t}</h3><p>{p}</p></div>
      </div>""".format(flip=" flip" if i % 2 else "", img=C.P(b["photo"]),
                       alt=esc(b["title"] + " at " + S["name"]), stat=esc(b["stat"]),
                       t=esc(b["title"]), p=esc(b["text"]))

    chips = "".join('<span class="chip">%s</span>' % esc(a) for a in AMENITIES)

    body = """
{hero}
{crumb}

<section class="section">
  <div class="wrap narrow" style="text-align:center">
    <p class="eyebrow rv">Diego Villase&ntilde;or, architect</p>
    <p class="lede rv" style="margin:18px auto 0;max-width:46ch">
      The villa was drawn around the ceiba tree that gives it its name. Everything else &mdash;
      the courtyards, the terrace, the pool &mdash; follows the slope down to the water.
    </p>
  </div>
</section>

<section class="section" style="padding-top:0">
  <div class="wrap">{rows}</div>
</section>

<div class="break rv"><img src="{break1}" alt="Casa La Ceiba seen from the terrace" loading="lazy"></div>

<section class="section band">
  <div class="wrap">
    <p class="eyebrow rv">Throughout the house</p>
    <h2 class="rv" style="margin:14px 0 26px">What is here</h2>
    <div class="chips rv">{chips}</div>
  </div>
</section>

{cta}
""".format(hero=hero("the-house"),
           crumb=crumb([("Home", "/"), ("The House", "/the-house/")]),
           rows=rows, break1=C.P("DJI_0738"), chips=chips,
           cta=cta_band("Top-Top", "See it for yourself",
                        "The villa is rented in full, from four to seven bedrooms."))

    return render("the-house", body,
                  [ld_breadcrumb([("Home", ""), ("The House", "the-house/")])])


def page_suites():
    cards = "".join("""
      <a class="suite-card rv" href="@@B@@suites/{slug}/">
        <div class="shot"><span class="n">{n}</span>
          <img src="{img}" alt="{alt}" loading="lazy"></div>
        <h3>{name}</h3><p>{sum}</p>
        <span class="more">See the room</span>
      </a>""".format(slug=s["slug"], n="%02d" % (i + 1), img=C.P(s["photos"][0]),
                     alt=esc(s["name"] + " suite at " + S["name"] + ", " + S["locality"]),
                     name=esc(s["name"]), sum=esc(s["summary"]))
        for i, s in enumerate(C.SUITES))

    body = """
{hero}
{crumb}

<section class="section">
  <div class="wrap">
    <div class="shead rv">
      <div>
        <p class="eyebrow">Every room</p>
        <h2>Five suites, two bedrooms,<br>one media room</h2>
      </div>
      <p>Air conditioning, ceiling fan, spacious closet, Bluetooth speakers and high-speed WiFi
         in every room.</p>
    </div>
    <div class="suite-grid">{cards}</div>
  </div>
</section>

{cta}
""".format(hero=hero("suites"), crumb=crumb([("Home", "/"), ("Suites", "/suites/")]),
           cards=cards,
           cta=cta_band("Terraza-Noche-Cool", "Which rooms do you need?",
                        "The house is rented from four to seven bedrooms. Tell us your group "
                        "and we will put together the right configuration."))

    ld_list = {
        "@context": "https://schema.org", "@type": "ItemList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": s["name"],
             "url": url("suites/%s/" % s["slug"])}
            for i, s in enumerate(C.SUITES)
        ],
    }
    return render("suites", body,
                  [ld_list, ld_breadcrumb([("Home", ""), ("Suites", "suites/")])])


def page_suite(s, idx):
    shots = "".join("""
      <button data-lb="{full}" data-lb-cap="{cap}" aria-label="Open photo">
        <img src="{full}" alt="{alt}" loading="lazy">
      </button>""".format(full=C.P(p), cap=esc(s["name"] + " — " + S["name"]),
                          alt=esc(s["name"] + " suite, photo %d" % (j + 1)))
        for j, p in enumerate(s["photos"]))

    feats = "".join("""
      <div class="icon-cell"><b>{f}</b></div>""".format(f=esc(f)) for f in s["features"])

    others = [x for x in C.SUITES if x["slug"] != s["slug"]][:4]
    more = "".join("""
      <a class="suite-card" href="@@B@@suites/{slug}/">
        <div class="shot"><img src="{img}" alt="{alt}" loading="lazy"></div>
        <h3>{name}</h3><p>{sum}</p>
      </a>""".format(slug=o["slug"], img=C.P(o["photos"][0]),
                     alt=esc(o["name"] + " suite at " + S["name"]),
                     name=esc(o["name"]), sum=esc(o["summary"]))
        for o in others)

    prev_s = C.SUITES[(idx - 1) % len(C.SUITES)]
    next_s = C.SUITES[(idx + 1) % len(C.SUITES)]

    body = """
<section class="hero page">
  <img class="hero-img" src="{hero}" alt="{halt}" fetchpriority="high">
  <div class="hero-inner">
    <p class="eyebrow">Suite {n} of {total}</p>
    <h1>{name}</h1>
    <p class="hero-sub">{summary}</p>
  </div>
</section>
{crumb}

<section class="section">
  <div class="wrap narrow" style="text-align:center">
    <p class="lede rv" style="margin-inline:auto">{intro}</p>
  </div>
</section>

<section class="section" style="padding-top:0">
  <div class="wrap">
    <div class="gallery rv">{shots}</div>
  </div>
</section>

<section class="section band tight">
  <div class="wrap">
    <p class="eyebrow rv" style="margin-bottom:20px">In this room</p>
    <div class="icons rv">{feats}</div>
    <p class="note rv" style="margin-top:22px">
      Every room also has air conditioning, a ceiling fan, a spacious closet,
      Bluetooth speakers and high-speed WiFi.
    </p>
  </div>
</section>

<section class="section tight">
  <div class="wrap" style="display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap">
    <a class="btn btn-outline" href="@@B@@suites/{prev}/">&lsaquo; {prevname}</a>
    <a class="btn btn-dark" href="@@B@@inquire/?suite={q}">Inquire about {name}</a>
    <a class="btn btn-outline" href="@@B@@suites/{next}/">{nextname} &rsaquo;</a>
  </div>
</section>

<section class="section" style="padding-top:0">
  <div class="wrap">
    <div class="shead rv">
      <div><p class="eyebrow">The other rooms</p><h2>Keep looking</h2></div>
      <a class="btn btn-outline" href="@@B@@suites/">All eight</a>
    </div>
    <div class="rail rv" data-rail="more">{more}</div>
  </div>
</section>
""".format(hero=C.P(s["photos"][0]),
           halt=esc(s["name"] + " suite at " + S["name"] + ", " + S["locality"]),
           n=idx + 1, total=len(C.SUITES), name=esc(s["name"]), summary=esc(s["summary"]),
           crumb=crumb([("Home", "/"), ("Suites", "/suites/"), (s["name"], "")]),
           intro=esc(s["intro"]), shots=shots, feats=feats, more=more,
           prev=prev_s["slug"], prevname=esc(prev_s["name"]),
           next=next_s["slug"], nextname=esc(next_s["name"]),
           q=s["name"].replace(" ", "+"))

    title = "%s — Suite at %s, %s" % (s["name"], S["name"], S["locality"])
    desc = "%s %s" % (s["summary"], "Part of Casa La Ceiba, a private villa on Costa Careyes.")
    return render("suites", body,
                  [ld_suite(s),
                   ld_breadcrumb([("Home", ""), ("Suites", "suites/"),
                                  (s["name"], "suites/%s/" % s["slug"])])],
                  title=title, desc=desc,
                  canonical=url("suites/%s/" % s["slug"]),
                  ogimage=pabs(s["photos"][0]))


def page_careyes():
    beaches = "".join("""
      <article class="card">
        <img src="{img}" alt="{alt}" loading="lazy">
        <span class="badge">{time}</span>
        <div class="card-body"><h4>{n}</h4><p>{note}</p></div>
      </article>""".format(img=C.P(b["photo"]), alt=esc(b["name"] + ", Costa Careyes"),
                           time=esc(b["time"]), n=esc(b["name"]), note=esc(b["note"]))
        for b in C.BEACHES)

    exp = "".join("""
      <article class="card">
        <img src="{img}" alt="{alt}" loading="lazy">
        <div class="card-body"><h4>{t}</h4><p>{p}</p></div>
      </article>""".format(img=C.P(e["photo"]), alt=esc(e["title"] + " near " + S["name"]),
                           t=esc(e["title"]), p=esc(e["text"]))
        for e in C.EXPERIENCES)

    dining = "".join("""
      <div class="icon-cell"><b>{n}</b><span>{note}</span></div>""".format(
        n=esc(d["name"]), note=esc(d["note"])) for d in C.DINING)

    nums = "".join("""
      <div class="bignum"><b>{b}</b><span>{l}</span></div>""".format(
        b=esc(g["big"]), l=esc(g["label"])) for g in C.GETTING_HERE)

    body = """
{hero}
{crumb}

<section class="section">
  <div class="wrap narrow" style="text-align:center">
    <p class="lede rv" style="margin-inline:auto">
      Vivid landscapes, empty beaches and the bohemian architecture that made Careyes what it is.
      Hidden coves, world-class cooking, and the sun.
    </p>
  </div>
</section>

<section class="section" style="padding-top:0">
  <div class="wrap">
    <div class="shead rv"><div><p class="eyebrow">The beaches</p><h2>Four, all within fifteen minutes</h2></div></div>
    <div class="cards rv">{beaches}</div>
  </div>
</section>

<div class="break rv"><img src="{break1}" alt="The coastline at Costa Careyes" loading="lazy"></div>

<section class="section">
  <div class="wrap">
    <div class="shead rv"><div><p class="eyebrow">Experiences</p><h2>What there is to do</h2></div></div>
    <div class="cards rv">{exp}</div>
    <p class="note rv" style="margin-top:20px">Everything here is arranged by the concierge. Some activities carry an additional cost.</p>
  </div>
</section>

<section class="section band">
  <div class="wrap">
    <p class="eyebrow rv">Dining nearby</p>
    <h2 class="rv" style="margin:14px 0 30px">Where to eat</h2>
    <div class="icons rv">{dining}</div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <p class="eyebrow rv">Getting here</p>
    <h2 class="rv" style="margin:14px 0 34px">How far is everything</h2>
    <div class="bignums rv">{nums}</div>
    <p class="note rv" style="margin-top:26px">Transfers from either airport are arranged for you.</p>
  </div>
</section>

{cta}
""".format(hero=hero("careyes"), crumb=crumb([("Home", "/"), ("Careyes", "/careyes/")]),
           beaches=beaches, break1=C.P("COAST-SUNSET"), exp=exp, dining=dining, nums=nums,
           cta=cta_band("DSC_2569", "Plan it with us",
                        "Tell us what you want out of the week and the concierge will build it "
                        "before you land."))

    return render("careyes", body,
                  [ld_breadcrumb([("Home", ""), ("Careyes", "careyes/")])])


def page_service():
    inc = "".join("""
      <div class="icon-cell">{i}<b>{t}</b><span>{n}</span></div>""".format(
        i=icon(x["icon"]), t=esc(x["title"]), n=esc(x["note"])) for x in C.SERVICE_INCLUDED)
    extra = "".join("""
      <div class="icon-cell">{i}<b>{t}</b><span>{n}</span></div>""".format(
        i=icon(x["icon"]), t=esc(x["title"]), n=esc(x["note"])) for x in C.SERVICE_EXTRA)

    acc = "".join("""
      <details{op}><summary>{t}</summary><div class="acc-body"><ul>{items}</ul></div></details>""".format(
        op=" open" if i == 0 else "", t=esc(t),
        items="".join("<li>%s</li>" % esc(x) for x in items))
        for i, (t, items) in enumerate(C.POLICIES))

    body = """
{hero}
{crumb}

<section class="section">
  <div class="wrap narrow" style="text-align:center">
    <p class="lede rv" style="margin-inline:auto">
      You will rarely see the team working, and you will never have to ask twice.
    </p>
  </div>
</section>

<section class="section" style="padding-top:0">
  <div class="wrap">
    <p class="eyebrow rv" style="margin-bottom:20px">Included in every stay</p>
    <div class="icons rv">{inc}</div>
  </div>
</section>

<div class="break rv"><img src="{break1}" alt="The staff at Casa La Ceiba" loading="lazy"></div>

<section class="section band">
  <div class="wrap">
    <p class="eyebrow rv" style="margin-bottom:20px">Arranged on request</p>
    <div class="icons rv">{extra}</div>
    <p class="note rv" style="margin-top:22px">
      A food deposit is required by wire transfer before check-in.
    </p>
  </div>
</section>

<section class="section">
  <div class="wrap narrow">
    <p class="eyebrow rv">Need to know</p>
    <h2 class="rv" style="margin:14px 0 30px">Everything clear, before you arrive</h2>
    <div class="acc rv">{acc}</div>
  </div>
</section>

{cta}
""".format(hero=hero("service"), crumb=crumb([("Home", "/"), ("Service", "/service/")]),
           inc=inc, break1=C.P("CORRIDOR-NIGHT"), extra=extra, acc=acc,
           cta=cta_band("TERRAZA-SUNSET", "Tell us how you like to travel",
                        "The house adjusts to you, not the other way round."))

    faq = {
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": t,
             "acceptedAnswer": {"@type": "Answer", "text": " ".join(items)}}
            for t, items in C.POLICIES
        ],
    }
    return render("service", body,
                  [faq, ld_breadcrumb([("Home", ""), ("Service", "service/")])])


def page_inquire():
    body = """
{hero}
{crumb}

<section class="section tight">
  <div class="wrap">{booking}</div>
</section>

<section class="section" style="padding-top:0" id="form">
  <div class="wrap inq">
    <div class="rv">
      <p class="eyebrow">Talk to us</p>
      <h2 style="margin:16px 0 20px">We answer personally</h2>
      <p>Every inquiry is read and answered by the team that runs the house &mdash; usually within
         a few hours, always within 24.</p>
      <div style="margin-top:30px">
        <div class="contact-line"><b>Phone</b><span><a href="tel:{tel_mx}">{phone_mx}</a></span></div>
        <div class="contact-line"><b>US</b><span><a href="tel:{tel_us}">{phone_us}</a></span></div>
        <div class="contact-line"><b>Email</b><span><a href="mailto:{email}">{email}</a></span></div>
        <div class="contact-line"><b>Address</b><span>{street},<br>{locality} {postal}, {region}, Mexico</span></div>
      </div>
    </div>

    <div class="rv">
      <form id="inqForm" novalidate>
        <div class="form-grid">
          <div class="field"><label for="fName">Full name</label>
            <input type="text" id="fName" name="name" autocomplete="name" required>
            <span class="err">Please tell us your name</span></div>
          <div class="field"><label for="fEmail">Email</label>
            <input type="email" id="fEmail" name="email" autocomplete="email" required>
            <span class="err">Please check your email address</span></div>
          <div class="field"><label for="fPhone">Phone / WhatsApp</label>
            <input type="tel" id="fPhone" name="phone" autocomplete="tel"></div>
          <div class="field"><label for="fCountry">Country</label>
            <input type="text" id="fCountry" name="country" autocomplete="country-name"></div>
          <div class="field"><label for="fIn">Arrival</label>
            <input type="date" id="fIn" name="arrival" required>
            <span class="err">Choose a date</span></div>
          <div class="field"><label for="fOut">Departure</label>
            <input type="date" id="fOut" name="departure" required>
            <span class="err">Choose a date after arrival</span></div>
          <div class="field"><label for="fGuests">Guests</label><select id="fGuests" name="guests"></select></div>
          <div class="field"><label for="fRooms">Bedrooms</label><select id="fRooms" name="bedrooms"></select></div>
          <div class="field full"><label for="fMsg">Anything we should know</label>
            <textarea id="fMsg" name="message" placeholder="The occasion, dietary preferences, transfers, anything at all."></textarea></div>
          <input type="text" id="company" name="company" tabindex="-1" autocomplete="off" aria-hidden="true"
                 style="position:absolute;left:-9999px;width:1px;height:1px;opacity:0">
        </div>
        <p class="note" id="nightsNote" style="margin-top:14px"></p>
        <button type="submit" class="btn btn-dark btn-wide" style="margin-top:26px">Send inquiry</button>
        <p class="note" style="margin-top:14px">No obligation. We reply with availability and a full quote.</p>
        <div class="or">or</div>
        <a class="btn btn-outline btn-wide" id="waBtn" href="https://wa.me/{wa}" target="_blank" rel="noopener">Message us on WhatsApp</a>
      </form>
    </div>
  </div>
</section>
""".format(hero=hero("inquire"), crumb=crumb([("Home", "/"), ("Inquire", "/inquire/")]),
           booking=booking_bar(inline=True),
           tel_mx=S["phone_mx"].replace(" ", ""), tel_us=S["phone_us"].replace(" ", ""),
           phone_mx=esc(S["phone_mx"]), phone_us=esc(S["phone_us"]), email=esc(S["email"]),
           street=esc(S["street"]), locality=esc(S["locality"]), postal=S["postal"],
           region=esc(S["region"]), wa=S["whatsapp"])

    return render("inquire", body,
                  [ld_business(), ld_breadcrumb([("Home", ""), ("Inquire", "inquire/")])])


# ── writing it out ────────────────────────────────────────────────────────────


def write(path, text):
    """Write a page, resolving @@B@@ to the right number of ../ for its depth.

    Using a relative prefix instead of a leading / means the identical build
    works both at https://user.github.io/casalaceiba/ (review link) and at
    https://casalaceibacareyes.com/ (the real domain). Nothing to switch.
    """
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    depth = path.count("/")            # index.html → 0, suites/x/index.html → 2
    prefix = "../" * depth
    with open(full, "w", encoding="utf-8") as f:
        f.write(text.replace("@@B@@", prefix))
    print("  ·", path)


REDIRECT_TPL = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name}</title>
<link rel="canonical" href="{canon}">
<meta http-equiv="refresh" content="0; url={to}">
<meta name="robots" content="noindex, follow">
<style>html,body{{height:100%;margin:0;background:#FAF8F4;color:#4C5149;
font:300 15px/1.6 system-ui,sans-serif;display:grid;place-items:center;text-align:center}}
a{{color:#A8794A}}</style>
</head>
<body>
<p>Taking you to {name}&hellip;<br><a href="{to}">Continue</a></p>
<script>location.replace('{to}');</script>
</body>
</html>
"""


def main():
    print("Building Casa La Ceiba…")

    # clean previously generated directories (never touches assets/ or src/)
    for d in ["the-house", "suites", "careyes", "service", "inquire"] + list(C.REDIRECTS):
        p = os.path.join(ROOT, d)
        if os.path.isdir(p):
            shutil.rmtree(p)

    write("index.html", page_home())
    write("the-house/index.html", page_house())
    write("suites/index.html", page_suites())
    for i, s in enumerate(C.SUITES):
        write("suites/%s/index.html" % s["slug"], page_suite(s, i))
    write("careyes/index.html", page_careyes())
    write("service/index.html", page_service())
    write("inquire/index.html", page_inquire())

    # old WordPress paths
    for old, new in C.REDIRECTS.items():
        write("%s/index.html" % old,
              REDIRECT_TPL.format(name=esc(S["name"]),
                                  to="@@B@@" + new.lstrip("/"), canon=url(new)))
    # 404 lives at the root; on a project URL the server serves the account-wide
    # 404, so keep this one absolute-from-root and harmless either way.
    write("404.html", REDIRECT_TPL.format(name=esc(S["name"]), to="@@B@@", canon=url()))

    # sitemap
    paths = ["", "the-house/", "suites/", "careyes/", "service/", "inquire/"] + \
            ["suites/%s/" % s["slug"] for s in C.SUITES]
    entries = "".join(
        "\n  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq>"
        "<priority>%s</priority></url>" % (url(p), TODAY, "1.0" if p == "" else "0.8")
        for p in paths)
    write("sitemap.xml",
          '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s\n</urlset>\n' % entries)

    write("robots.txt",
          "User-agent: *\nAllow: /\n\nSitemap: %s\n" % url("sitemap.xml"))

    # GitHub Pages: do not run Jekyll over the output
    write(".nojekyll", "")

    print("\nDone — %d pages." % (len(paths) + len(C.REDIRECTS) + 1))
    if not C.FORM["web3forms_key"] and not C.FORM["endpoint"]:
        print("\n⚠  No form key set in src/content.py → the inquiry form falls back to")
        print("   opening the visitor's mail app. See README.md to switch it on.")


if __name__ == "__main__":
    main()
