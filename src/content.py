# -*- coding: utf-8 -*-
"""
Casa La Ceiba — all site content lives here.

Edit this file, run `python3 src/build.py`, commit. Nothing else needs touching.
Every page on the site is generated from the data below.
"""

# ── the basics ────────────────────────────────────────────────────────────────
SITE = {
    "name":        "Casa La Ceiba",
    "tagline":     "A private villa above the Pacific",
    "domain":      "https://casalaceibacareyes.com",   # used for canonical URLs + sitemap
    "email":       "ceibaencareyes@gmail.com",
    "phone_mx":    "+52 565 110 0276",
    "phone_us":    "+1 786 612 1412",
    "whatsapp":    "525651100276",                      # digits only
    "street":      "Calle Tejón, Rincón de Careyes",
    "locality":    "Costa Careyes",
    "region":      "Jalisco",
    "postal":      "48892",
    "country":     "MX",
    "lat":         19.4247,
    "lng":        -105.0372,
    "max_guests":  18,
    "min_bedrooms": 4,
    "max_bedrooms": 7,
    "checkin":     "15:00",
    "checkout":    "11:00",
    "credit":      "WD Studio Agency",
}

# Where inquiries go. See README — paste one key and the form sends for real.
FORM = {
    "web3forms_key": "",   # web3forms.com → type the email → key arrives by mail
    "endpoint":      "",   # or any URL that accepts a POST (Formspree etc.)
}

# ── photography ───────────────────────────────────────────────────────────────
# Where the photographs are served from.
#
#   remote  — straight from the WordPress media library (what we use today)
#   local   — "assets/img/villa/" once `src/vendor_photos.py` has copied them
#             into this repository. Switch to local BEFORE moving the domain,
#             or the images disappear with the old site.
PHOTO_BASE = "https://casalaceibacareyes.com/storage/2025/09/compressed_"
# PHOTO_BASE = "assets/img/villa/"

def P(name):
    """URL for a photo, usable in any page at any depth."""
    if PHOTO_BASE.startswith("http"):
        return PHOTO_BASE + name + ".jpg"
    # local: build.py turns @@B@@ into the right number of ../ per page
    return "@@B@@" + PHOTO_BASE.lstrip("/") + name + ".jpg"

# ── the eight suites ──────────────────────────────────────────────────────────
# ⚠ The photo assignment below is our best reading of the shoot. Confirm with
#   Fernando which room is which and just reorder the `photos` lists.
SUITES = [
    {
        "slug": "el-dorado",
        "name": "El Dorado",
        "summary": "The corner suite, with the ocean straight ahead and a terrace of its own.",
        "intro": "Wake to the Pacific. El Dorado sits on the corner of the villa where the "
                 "jungle drops away, so the view runs uninterrupted from the bed to the water.",
        "features": ["Ocean view", "Private terrace", "King bed", "En-suite bathroom"],
        "photos": ["DSC_2981-HDR", "DSC_2935-HDR", "DSC_2941", "DSC_3016"],
    },
    {
        "slug": "el-mero",
        "name": "El Mero",
        "summary": "A hammock by the window and the sound of the sea through it.",
        "intro": "The quietest corner of the house. Doors open onto a balcony with a hammock, "
                 "and the jungle does the rest.",
        "features": ["Hammock", "Balcony", "King bed", "En-suite bathroom"],
        "photos": ["La-Ceiba-Careyes-0100", "DSC_3131-HDR", "DSC_3175", "DSC_1184"],
    },
    {
        "slug": "la-sierra",
        "name": "La Sierra",
        "summary": "A deep window seat facing the hills behind the house.",
        "intro": "Named for the range it looks onto. Cool in the afternoon, and the first room "
                 "to catch the morning.",
        "features": ["Mountain view", "Window seat", "King bed", "En-suite bathroom"],
        "photos": ["Sierra-Ventana", "DSC_1173", "DSC_2953-HDR", "La-Ceiba-Careyes-0020"],
    },
    {
        "slug": "armadillo",
        "name": "Armadillo",
        "summary": "Twin beds under a high white ceiling — the easiest room to share.",
        "intro": "Two beds, a lot of light and a bathroom of its own. The room most families "
                 "end up giving to the children, or to the friends who arrive last.",
        "features": ["Twin beds", "Garden view", "En-suite bathroom", "Spacious closet"],
        "photos": ["DSC_1156", "DSC_3114", "DSC_1733", "DSC_1746-HDR"],
    },
    {
        "slug": "iguanas",
        "name": "Iguanas",
        "summary": "Opening straight onto the garden, where the iguanas sun themselves.",
        "intro": "Ground floor, with doors that fold back to the planting. You will have "
                 "company on the wall outside, and they were here first.",
        "features": ["Garden access", "King bed", "En-suite bathroom", "Ceiling fan"],
        "photos": ["DSC_2979-HDR-Edit-Edit", "DSC_1670", "DSC_3025", "DSC_1452"],
    },
    {
        "slug": "la-huerta",
        "name": "La Huerta",
        "summary": "An outdoor shower, walled in greenery, with the sea beyond.",
        "intro": "The suite people ask for twice. A full bathroom inside and a second shower "
                 "outdoors, open to the sky and screened by the garden it is named after.",
        "features": ["Outdoor shower", "Sea view", "King bed", "En-suite bathroom"],
        "photos": ["DSC_1549", "DSC_1721", "DSC_1813", "DSC_2753-HDR"],
    },
    {
        "slug": "mapache",
        "name": "Mapache",
        "summary": "Tucked into the jungle side, dark and cool through the afternoon.",
        "intro": "Set back from the terrace and shaded all day. The room to choose if you "
                 "intend to sleep late.",
        "features": ["Jungle view", "King bed", "En-suite bathroom", "Air conditioning"],
        "photos": ["DSC_3088-HDR-Edit", "DSC_1129", "DSC_1768", "DSC_2841-HDR"],
    },
    {
        "slug": "tormentas",
        "name": "Tormentas",
        "summary": "The media room — cable, surround sound and a half bath, for the long evenings.",
        "intro": "Not a bedroom but the room everyone ends up in. Cable television, surround "
                 "sound, a half bath, and the best place in the house to sit out a storm.",
        "features": ["Media room", "Surround sound", "Half bath", "Wet bar"],
        "photos": ["La-Ceiba-Careyes-0118", "DSC_1637", "DSC_1330", "DSC_1679"],
    },
]

# ── the house: visual blocks, not lists ───────────────────────────────────────
HOUSE_BLOCKS = [
    {
        "title": "The pool",
        "text": "An infinity edge that reads as the line of the sea. Loungers, shade and, from "
                "about five o'clock, the reason people stop talking.",
        "photo": "DSC_1113",
        "stat": "Infinity edge",
    },
    {
        "title": "The terrace",
        "text": "The widest room in the house has no walls. Hammocks at one end, long table at "
                "the other, and the Pacific all along the front.",
        "photo": "Terraza-Abierta-noche",
        "stat": "Open all day",
    },
    {
        "title": "The table",
        "text": "Fourteen seats indoors, six by the pool, two tables for breakfast. A cook is "
                "here from seven in the morning.",
        "photo": "DSC_1426-HDR",
        "stat": "Seats 14",
    },
    {
        "title": "The courtyards",
        "text": "Palms, stone and shade between the rooms. Every corridor in the house is open "
                "to the sky somewhere along its length.",
        "photo": "DSC_2761-HDR",
        "stat": "Open to the sky",
    },
    {
        "title": "Tennis & yoga",
        "text": "A full court on site, and a studio for the mornings you would rather stretch "
                "than serve.",
        "photo": "DSC_1846",
        "stat": "On site",
    },
    {
        "title": "The ceiba",
        "text": "The tree the house is named for. It was here long before the walls were, and "
                "the plan was drawn around it.",
        "photo": "DSC_3008",
        "stat": "The namesake",
    },
]

# ── careyes ───────────────────────────────────────────────────────────────────
BEACHES = [
    {"name": "Playa Rosa",     "note": "Golden sand, calm water",       "time": "7 min",  "photo": "DSC_1473"},
    {"name": "Playa Teopa",    "note": "Cliffs, and almost no one",     "time": "10 min", "photo": "DSC_1479-2"},
    {"name": "Playa Careyitos","note": "Reef, clear water, snorkelling","time": "15 min", "photo": "DSC_2596"},
    {"name": "Caleta Blanca",  "note": "A cove to yourselves",          "time": "10 min", "photo": "DSC_1656"},
]

EXPERIENCES = [
    {"title": "On the water", "text": "Snorkelling and diving over the reefs, kayaks and paddleboards, "
                                      "and humpbacks offshore in season.", "photo": "DSC_2808"},
    {"title": "Into the jungle", "text": "Guided hikes to the viewpoints above the coast, and "
                                         "horseback along the beach at the end of the day.", "photo": "DSC_2841-HDR"},
    {"title": "Wellness", "text": "Yoga as the sun goes down, spa treatments at the house, and "
                                  "a picnic set up on the sand for two.", "photo": "DSC_2569"},
    {"title": "Art & architecture", "text": "The Copa de Sol, the Careyes art scene and workshops "
                                            "with the craftspeople who supply it.", "photo": "DSC_2715"},
]

DINING = [
    {"name": "Pueblo 25",            "note": "Seafood, book ahead"},
    {"name": "Playa Rosa Restaurant","note": "Mediterranean, on the sand"},
    {"name": "La Duna Careyes",      "note": "Gourmet, local produce"},
    {"name": "La Coscolina",         "note": "Artisan pizza and tapas"},
    {"name": "Casa de Nada",         "note": "Mexican cantina"},
    {"name": "Barracuda Bar & Grill","note": "Grill with an ocean view"},
    {"name": "Careyes Club House",   "note": "Fine dining"},
    {"name": "Lilo Beach Club",      "note": "Beach club, tropical drinks"},
]

GETTING_HERE = [
    {"big": "1 h 15", "label": "Manzanillo airport (ZLO)"},
    {"big": "3 h",    "label": "Puerto Vallarta airport (PVR)"},
    {"big": "10 min", "label": "Careyes Plaza"},
    {"big": "7 min",  "label": "Playa Rosa"},
]

# ── service ───────────────────────────────────────────────────────────────────
SERVICE_INCLUDED = [
    {"icon": "chef",       "title": "Daily cook",        "note": "7 am – 9 pm"},
    {"icon": "butler",     "title": "Butler",            "note": "Throughout your stay"},
    {"icon": "glass",      "title": "Bartender & waiter","note": "On hand"},
    {"icon": "bed",        "title": "Housekeeping",      "note": "Daily"},
    {"icon": "bell",       "title": "Concierge",         "note": "Everything arranged"},
    {"icon": "leaf",       "title": "Gardener",          "note": "Daily"},
]

SERVICE_EXTRA = [
    {"icon": "basket", "title": "Grocery pre-stocking", "note": "Ready on arrival"},
    {"icon": "car",    "title": "Airport transfers",    "note": "Either airport"},
    {"icon": "map",    "title": "Excursions",           "note": "Planned for you"},
    {"icon": "shirt",  "title": "Laundry",              "note": "On request"},
    {"icon": "music",  "title": "Events",               "note": "Quote on request"},
    {"icon": "spa",    "title": "Spa & wellness",       "note": "At the house"},
]

# ── need to know ──────────────────────────────────────────────────────────────
POLICIES = [
    ("The stay", [
        "Check-in 3:00 pm · check-out 11:00 am",
        "Maximum 18 guests",
        "Rented in full, from four to seven bedrooms",
        "Minimum three nights; eight nights between 20 December and 10 January",
        "Children welcome · no pets · no smoking",
    ]),
    ("Rates and taxes", [
        "Rates on request — they depend on dates, bedrooms and party size",
        "Service charge 5% · lodging tax 16% · government tax 3%",
        "Refundable security deposit of USD $4,000",
        "Rates subject to change without notice",
        "Events accepted for an additional fee",
    ]),
    ("Food and drink", [
        "Daily cook service is included; groceries are charged separately",
        "A food deposit is required by wire transfer before check-in",
        "Pre-stocking can be arranged so the kitchen is full when you walk in",
    ]),
]

# ── pages ─────────────────────────────────────────────────────────────────────
# slug, nav label, <title>, meta description, hero photo, hero kicker/heading
PAGES = {
    "home": {
        "slug": "", "nav": "Home",
        "title": "Casa La Ceiba — Private Villa in Costa Careyes, Jalisco",
        "desc": "A private oceanfront villa on Costa Careyes. Eight suites for up to 18 guests, "
                "infinity pool, tennis court, and a full staff with chef and butler included.",
        "hero": "DSC_1079",
        "kicker": "Costa Careyes · Jalisco, Mexico",
        "h1": "Casa La Ceiba",
        "sub": "A private villa above the Pacific, staffed and yours alone.",
    },
    "the-house": {
        "slug": "the-house", "nav": "The House",
        "title": "The House — Casa La Ceiba, Costa Careyes",
        "desc": "Designed by Diego Villaseñor: infinity pool, open terraces, courtyards, a "
                "tennis court and a yoga studio above the Mexican Pacific.",
        "hero": "DSC_1087",
        "kicker": "The house",
        "h1": "Built around a tree",
        "sub": "Soft lines, high ceilings and no clear line between inside and out.",
    },
    "suites": {
        "slug": "suites", "nav": "Suites",
        "title": "Suites & Bedrooms — Casa La Ceiba, Costa Careyes",
        "desc": "Five suites, two bedrooms and a media room, for up to 18 guests. Every room "
                "with air conditioning, ceiling fan, closet and high-speed WiFi.",
        "hero": "DSC_1220",
        "kicker": "The rooms",
        "h1": "Eight rooms, one house",
        "sub": "Rented from four to seven bedrooms, never shared with anyone else.",
    },
    "careyes": {
        "slug": "careyes", "nav": "Careyes",
        "title": "Careyes & Costalegre — What to Do Near Casa La Ceiba",
        "desc": "Beaches, restaurants and experiences on Costa Careyes: Playa Rosa, Teopa, "
                "Careyitos, Caleta Blanca, and the Careyes art and architecture scene.",
        "hero": "DSC_1473",
        "kicker": "The destination",
        "h1": "Careyes",
        "sub": "An exclusive stretch of coast where luxury meets untamed nature.",
    },
    "service": {
        "slug": "service", "nav": "Service",
        "title": "Service & Staff — Casa La Ceiba, Costa Careyes",
        "desc": "Chef, butler, bartender, housekeeping, concierge and gardener included. "
                "Transfers, excursions, spa and events arranged on request.",
        "hero": "DSC_2497-Edit",
        "kicker": "The service",
        "h1": "The house works quietly",
        "sub": "A professional team, from early morning until late.",
    },
    "inquire": {
        "slug": "inquire", "nav": "Inquire",
        "title": "Check Availability — Casa La Ceiba, Costa Careyes",
        "desc": "Tell us your dates and your group. We reply with availability and a full "
                "quote, usually within a few hours and always within 24.",
        "hero": "DSC_1611",
        "kicker": "Inquire",
        "h1": "Tell us your dates",
        "sub": "A proposal built around your group, within 24 hours.",
    },
}

NAV = ["the-house", "suites", "careyes", "service"]

# Old WordPress paths → where they now live
REDIRECTS = {
    "thehouse": "/the-house/",
    "rooms": "/suites/",
    "careyes-and-costalegre": "/careyes/",
    "the-staff": "/service/",
    "contact-us": "/inquire/",
}
