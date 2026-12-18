"""All site copy and page data for tools/build.py. Plain, short sentences.

Rules this file follows (from the brief):
  * Reviews are word for word. First name + last initial.
  * No claims of licensing, insurance, warranties, financing, years in business
    or project counts until confirmed — those stay {{PLACEHOLDERS}} (see STATS).
  * Location pages describe areas only in true, general terms.
"""

PROJECT_TYPES = ["Kitchen Remodel", "Bathroom Remodel", "Basement Finish / Remodel", "Flooring",
                 "Water Damage Restoration", "Drywall / Painting / Trim", "Whole-Home Renovation",
                 "Commercial Build-Out", "Other"]
TIMELINES = ["ASAP / Emergency", "Within 1 month", "1-3 months", "3-6 months", "Just planning"]

# Unconfirmed numbers. The stats band stays hidden until all three are real.
STATS = [("{{YEARS}}", "Years in business"), ("{{PROJECTS}}", "Projects completed"), ("{{STAFF}}", "People on the team")]

REVIEW_CATS = {"water": "Basements & water damage", "bath": "Bathrooms", "floor": "Flooring",
               "carpentry": "Carpentry & home projects", "commercial": "Commercial"}

REVIEWS = {
    "katie": {"name": "Katie H.", "project": "Carpentry & paint", "cat": "carpentry", "text":
        "Hardworking and honest people. We were referred to RDI by our flooring contractors and couldn’t be more pleased with their work. Richard was very responsive reaching out to talk with us. He came over, explained how the work would be done, and provided a quote while we met. It was a fair price and they began work within a week. The work was done very quickly and with great quality. Richard was so easy to work with. He is a family man and we felt very safe with their team in our home! They moved a doorway in our son’s bedroom so that the bathroom would be accessible from the hallway for guests without entering the bedroom. They reused the door and trim and paint matched both colors. They redid our ceiling seamlessly too!"},
    "linda": {"name": "Linda W.", "project": "Basement water-damage remodel", "cat": "water", "text":
        "RDI Luxury Interiors remodeled our basement after a water loss from a recent storm. They replaced dry wall, insulation and did a wonderful job painting. They were such hard workers and very friendly and nice. We hardly knew they were in the house. Everything was very clean after there work was finished, couldn’t really tell there had been dry wall replaced. We will definitely have them back for any construction we may have in our future!"},
    "nicole": {"name": "Nicole K.", "project": "Bathroom tub surround", "cat": "bath", "text":
        "I would love to share my experience with Richard Macedo at Luxury Interior. He installed a new bathtub surround in my home and added water-resistant paint to the bathroom walls. He made the entire experience positive for many reasons. I called him on a Saturday afternoon, and he returned my call quickly. He took the time to talk with me, look at the pictures of the cracks in the previous bathroom surround I sent, and listened as I explained the issue. Even though it was the weekend, he was incredibly patient and went out of his way to assess the situation and determine the best way to address it. … Throughout the entire process, Richard kept me updated with pictures and explanations of each step and why it needed to be done. I always felt informed and confident that the work was being done carefully and correctly. … I would feel completely comfortable trusting Richard with mine again. He is a wonderful person to have working in your home!"},
    "vikram": {"name": "Vikram P.", "project": "Flooring, backsplash & laundry", "cat": "floor", "text":
        "We had luxury vinyl flooring installed in our kitchen, hallway, and front entrance, bathroom & laundry room, even going the extra mile by removing the toilet to make sure the final result looked seamless by RDI Luxury Interiors. They carefully removed all the baseboards and reinstalled and stained them to match the new flooring — something you don’t often see these days. I was impressed that they didn’t try to upsell us on new baseboards, but instead kept the original design of our home intact. They installed a beautiful new backsplash and replaced our old utility sink with a new faucet — everything was done with care and attention to detail. … We highly recommend RDI Luxury Interiors to anyone looking for trustworthy, skilled professionals. Their pricing is very fair, and the quality of their work speaks for itself!"},
    "eric": {"name": "Eric J.", "project": "Window restoration", "cat": "carpentry", "text":
        "Did a very impressive job on my windows that previously were painted over and unable to close properly. They looked good as new and they even cleaned the windows before putting them up. Very respectful of my space (put up tarps, cleaned up after themselves, and put everything back where it was before the restoration). Did the job on time exactly as planned. Overall, an excellent service that I would recommend if you need restoration."},
    "kody": {"name": "Kody H.", "project": "Basement trim after water damage", "cat": "water", "text":
        "We had an issue with water in our basement where we needed all new trim. RDI came and completed the job not only quickly and timely but it looked awesome. They left my home clean and picked up which is not something many home service companies do. They stayed late to work on nights they did not have to in order to help my get my basement back to functional use as quickly as possible. They were very personable and made the inconvenience so much easier to deal with when we were working with good people like them."},
    "brett": {"name": "Brett T.", "project": "Restaurant build-out", "cat": "commercial", "text":
        "I cannot recommend Richard and RDI Luxury Interiors enough! From start to finish, Richard made the process of building my restaurant an absolute breeze. His attention to detail, professionalism, and clear communication throughout the project were outstanding. He took my vision and elevated it to something even better than I had imagined. … He delivered the project on time, within budget, and made sure everything was perfect before we opened our doors. If you’re looking for someone who truly cares about your project and has the expertise to bring it to life, Richard at RDI Luxury Interiors is your guy."},
    "kristine": {"name": "Kristine N.", "project": "Home restoration", "cat": "water", "text":
        "RDI were exceptional to work with. We will forever be grateful for the quality they pored into our restoration. The dependability, promptness, and cleanliness brought such peace of mind! 100% recommend RDI!"},
    "benjamin": {"name": "Benjamin S.", "project": "Home remodel", "cat": "carpentry", "text":
        "Incredibly happy with the work from this team. They were very quick, but incredibly skilled and very attentive to the details. There was excellent communication throughout the process. They also made sure that we were 100% satisfied with the work was done and were very focused on our satisfaction. Would happily recommend their services to anyone in the Champaign/Urbana area."},
    "doug": {"name": "Doug S.", "project": "Home project", "cat": "carpentry", "text":
        "The service provided by RDI was wonderful. High quality, great communication, respect for our home and family, and fair price. Recommend them highly."},
    "malcolm": {"name": "Malcolm H.", "project": "Basement water-damage repair", "cat": "water", "text":
        "RDI did an excellent job on Repairing the water damage in my basement I really enjoyed working with them and would highly recommend them to anyone that is doing remodeling or restoration"},
    "aleida": {"name": "Aleida P.", "project": "Home transformation", "cat": "carpentry", "text":
        "RDI Luxury Interiors is truly the best in the business. They have transformed my home exactly as I envisioned, exceeding all my expectations. Richard's passion, responsibility, patience, and keen attention to detail set him apart. I couldn't have chosen a better team to bring my vision to life. Highly recommended—if I could give more than five stars, I absolutely would!"},
    "terra": {"name": "Terra – Eat Better Food", "project": "First restaurant location", "cat": "commercial", "text":
        "Working with Richard was an absolute pleasure. From start to finish, he was professional, detail-oriented, and incredibly responsive. His expertise and dedication made the construction of our first restaurant location a seamless experience. No matter the challenge, Richard handled it with efficiency and a problem-solving mindset, ensuring we stayed on track. His communication throughout the process was top-notch, and we couldn’t have asked for a better point of contact."},
    "sarah": {"name": "Sarah M.", "project": "Custom project", "cat": "carpentry", "text":
        "I am very impressed with the work I received and the craftsmanship that they put into that work was well thought out and made. They had excellent communication and kept in mind what I wanted with every step that they took. They also were adaptable as I added some extras to my job as well. I will definitely use them again."},
    "lee": {"name": "Lee B.", "project": "Commercial job site", "cat": "commercial", "text":
        "RDI was awesome to work with. The job site was super clean and the prep prior to starting was great to see. They wrapped up all of our equipment to ensure it stay as clean as possible. Overall great experience and highly recommend."},
}

# Built from what clients describe in their reviews.
PROCESS = [
    ("You call", "Richard calls back quickly — even on a Saturday, as one client found out."),
    ("We walk the space", "He comes out, looks at the work, explains how it will be done and gives you a quote while he's there."),
    ("We protect your home", "Floors get covered and belongings get tarped or moved before any work starts."),
    ("You get photo updates", "Richard sends pictures as the job moves, with a plain explanation of each step."),
    ("We clean up every day", "The site is picked up daily, and we finish with a walkthrough together."),
]

VIDEOS = [
    {"slug": "katie", "name": "Katie", "place": "Lexington"},
    {"slug": "diana", "name": "Diana", "place": ""},
    {"slug": "stokes", "name": "Stokes", "place": ""},
    {"slug": "gregory", "name": "Gregory", "place": ""},
    {"slug": "stremming", "name": "Stremming", "place": ""},
    {"slug": "schnittker", "name": "Schinttker", "place": ""},
    {"slug": "nicole", "name": "Nicole", "place": ""},
    {"slug": "jeffrey", "name": "Jeffrey Igana", "place": ""},
    {"slug": "jacie", "name": "Jacie Miller", "place": ""},
    {"slug": "sankar", "name": "Sankar", "place": ""},
    {"slug": "jay", "name": "Jay", "place": "Congerville"},
    {"slug": "david", "name": "David", "place": "Gridley"},
    {"slug": "laura", "name": "Laura", "place": ""},
    {"slug": "shankar", "name": "Shankar", "place": ""},
    # Sarah is filmed behind a bubble-wrapped table; kept off the home page.
    {"slug": "sarah", "name": "Sarah", "place": ""},
    {"slug": "sarah2", "name": "Sarah", "place": ""},
]
# Home page shows these four, in this order. A slot plays once /videos/{slug}.mp4 and its
# poster (/images/video-{slug}-360.webp, -720.webp) exist; until then the slot is filled from VIDEOS.
HOME_VIDEOS = [
    {"slug": "malcolm", "name": "Malcolm Hill", "place": "", "bg": "mulberry-02"},
    {"slug": "ed", "name": "Ed", "place": "", "bg": "ironwood-07"},
    {"slug": "washington", "name": "Washington", "place": "", "bg": "bradford-10"},
    {"slug": "newcomb", "name": "Newcomb", "place": "", "bg": "ruthrauff-07"},
]
HOME_SLIDES = ["bronze-owl-01", "mulberry-01", "murrays-cheese-04", "bradford-02", "arabica-01"]
# Home page photos: finished rooms only, and no photo used twice on the page.
HOME_IMG = {
    "svc_residential": "bradford-10", "svc_commercial": "sea-lab-08",
    "oiji": "oiji-mi-nyc-05", "bronze-owl": "bronze-owl-06", "murrays-cheese": "murrays-cheese-06",
    "green": "green-01", "3642": "ruthrauff-04", "ironwood": "ironwood-06",
    "strip": ["sea-lab-01", "ongi-broadway-02", "murrays-cheese-02", "bradford-04", "coventry-04", "mulberry-04"],
}
HOME_REVIEWS = ["katie", "brett", "linda"]
HOME_PROJECTS = {"commercial": ["oiji", "bronze-owl", "murrays-cheese"],
                 "residential": ["green", "3642", "ironwood"]}
# BOM is part of the Oiji job; shown together on the home tile and cross-linked on both pages.
PROJECT_PAIRS = {"oiji": "bom", "bom": "oiji"}

HOME = {
    "lead": "Bespoke residential and commercial interiors crafted with precision, elegance, and purpose across Champaign and Central Illinois.",
    "services_lead": "Kitchens, bathrooms, basements, floors, drywall and paint, and full restaurant build-outs. One family business handles the whole job.",
    "about_img": "bom-06",
    "about": [
        "RDI Luxury Interiors is a family business in Champaign, run by Richard Macedo and his father. When you hire us, the people who quote the job are the people on it.",
        "Before RDI, Richard managed job sites on restaurant build-outs in New York City, from high-end, design-recognized rooms to well-known restaurant brands. That's where the habits come from: protect the site, keep the client posted, clean up every day, finish what you said you'd finish.",
    ],
    "areas_lead": "We're based in Champaign and take on jobs within about an hour's drive. Pick your city for details.",
}

ABOUT = {
    "hero": "bom-01", "img": "ongi-broadway-02",
    "story": """<h2>Family-owned, on the job ourselves</h2>
<p>RDI Luxury Interiors is a remodeling and interiors company in Champaign, Illinois. It's run by Richard Macedo and his father. We're a small team on purpose: the person who walks your house and writes your quote is on site while the work gets done.</p>
<p>We do kitchens, bathrooms, basements, flooring, drywall, paint and trim, plus full commercial and restaurant build-outs. Some jobs are a single doorway. Some are a whole house. We treat them the same way.</p>
<h2>Where Richard learned the trade</h2>
<p>Before starting RDI, Richard was a site manager on restaurant build-outs in New York City. The work ranged from high-end, design-recognized restaurants to well-known restaurant brands. Those jobs run on tight timelines, in occupied buildings, with no room for a messy site. That's the standard we bring to homes here.</p>
<h2>How clients describe us</h2>
<p>Our reviews keep coming back to the same few things: Richard calls back fast, gives a straight quote on the spot, covers everything before work starts, sends photo updates, and leaves the house clean every day. We'd rather be known for that than for anything we say about ourselves.</p>""",
    "process_lead": "This comes straight from what clients tell us in their reviews.",
    "reviews": ["katie", "aleida", "terra"],
}

CONTACT_HERO = "ongi-broadway-09"
CONTACT = """<h2 id="ct-h">Talk to Richard</h2>
<p>The fastest way to reach us is a phone call or a text to <a href="tel:+12175120502">(217) 512-0502</a>. If we miss you, we call back quickly.</p>
<p>Email works too: <a href="mailto:info@rdiluxuryinteriors.com">info@rdiluxuryinteriors.com</a>.</p>
<p>Or fill out the form below. Tell us what needs doing and where you are. Photos help, so mention if you have some and we'll ask for them when we call.</p>
<h2>What happens next</h2>
<p>Richard calls you back, sets a time to come see the space, and gives you a quote while he's there. No pressure, no upsell.</p>
<p>RDI Luxury Interiors · (217) 512-0502 · info@rdiluxuryinteriors.com · Champaign, IL</p>"""

PROJECTS_HERO = "sea-lab-05"
COMMERCIAL_HERO = "bronze-owl-05"
RESIDENTIAL_HERO = "mulberry-02"
TESTIMONIALS_HERO = "mulberry-03"
NOTFOUND_HERO = "ruthrauff-13"
WORKS_LEAD = {"commercial": "Restaurants, cafés, bars and shops we've built out.",
              "residential": "Homes we've remodeled, from one room to the whole house."}
WORKS_FOOT = {"commercial": 'Planning a build-out? See <a href="/commercial-build-outs-champaign-il/">commercial build-outs</a>.',
              "residential": 'Planning a remodel? Start with <a href="/home-remodeling-champaign-il/">home remodeling in Champaign</a> or pick a service from the menu.'}

DESC = {
    "/": "Family-owned remodeling and interiors in Champaign, IL. Kitchens, bathrooms, basements, flooring and restaurant build-outs. 5.0 on Google. Free estimates.",
    "/about/": "RDI Luxury Interiors is a family-owned remodeling company in Champaign, IL, run by Richard Macedo and his father. Learn how we work and what we build.",
    "/contact/": "Contact RDI Luxury Interiors in Champaign, IL. Call or text (217) 512-0502 or email info@rdiluxuryinteriors.com for a free remodeling estimate this week.",
    "/projects/": "Browse RDI Luxury Interiors projects: kitchens, bathrooms, basements, whole-home remodels and restaurant build-outs. Filter by residential or commercial.",
    "/projects/projects-commercial/": "Commercial work by RDI Luxury Interiors: restaurant, café, bar and shop build-outs, including Bronze Owl, Oiji, Murray’s Cheese, Sea Lab and Sushiritto.",
    "/projects/projects-residential/": "Residential remodels by RDI Luxury Interiors: Bradford, Mulberry, Ironwood, Coventry, Green and more family homes. Kitchens, baths, floors and basements.",
    "/testimonials/": "Read 15 real Google reviews of RDI Luxury Interiors, word for word, and watch client interviews. Basements, bathrooms, flooring, carpentry and commercial.",
}


# ---------------------------------------------------------------- projects --
PROJECT_ORDER = ["bronze-owl", "bradford", "murrays-cheese", "mulberry", "oiji", "3647", "ongi", "ironwood",
                 "bom", "coventry", "sea-lab", "green", "sushiritto", "3642", "ess-a-bagel", "pulaski",
                 "mulberry-vine", "metro-marche", "lets-meat-bbq", "arabica", "dr-smood", "oath-pizza",
                 "salad-box", "veggie-grill"]

# type, short summary (for the meta description), scope (from what the photos show), related services
_P = {
    "bradford": ("residential", "a new-build home finished inside: floors, kitchen, baths, fireplace and stairs",
                 ["Full interior finish", "Plank flooring", "Kitchen cabinets", "Tiled shower and vanities", "Fireplace surround and mantel", "Stairs and trim"],
                 ["kitchen-remodeling", "bathroom-remodeling", "flooring-installation", "drywall-and-painting"]),
    "mulberry": ("residential", "an older home remodeled with new floors, drywall and paint, keeping the original trim",
                 ["New flooring throughout", "Drywall", "Paint", "Doors and trim", "Original wood trim kept"],
                 ["flooring-installation", "drywall-and-painting", "interior-design"]),
    "3642": ("residential", "a home with a new kitchen, plank floors, wainscoting and fresh paint",
             ["Kitchen", "Plank flooring", "Wainscoting", "Paint", "Lighting"],
             ["kitchen-remodeling", "flooring-installation", "drywall-and-painting"]),
    "pulaski": ("residential", "an interior remodel with refinished built-in cabinetry and fresh paint",
                ["Interior remodel", "Built-in cabinetry", "Floor prep", "Paint"],
                ["drywall-and-painting", "flooring-installation", "interior-design"]),
    "3647": ("residential", "a home with new plank flooring laid over freshly prepped subfloor",
             ["Floor removal", "Subfloor prep", "Plank flooring", "Trim"],
             ["flooring-installation", "drywall-and-painting"]),
    "ironwood": ("residential", "old tile pulled out and new plank flooring run through the entry, halls and stairs",
                 ["Tile removal", "Plank flooring", "Entry and hallways", "Stair landing", "Trim"],
                 ["flooring-installation", "drywall-and-painting"]),
    "green": ("residential", "a bathroom gutted to the substrate and tiled floor to ceiling",
              ["Bathroom demolition", "Backer board and waterproofing", "Wall tile", "Floor tile"],
              ["bathroom-remodeling", "drywall-and-painting"]),
    "coventry": ("residential", "a finished basement with new carpet, stairs and railing, plus a new deck",
                 ["Basement finish", "Carpet", "Stair treads and railing", "Paint", "Deck and railing"],
                 ["basement-remodeling", "flooring-installation", "drywall-and-painting"]),
    "bom": ("commercial", "an intimate restaurant with a marble dining counter and sculpted lighting",
            ["Restaurant interior", "Marble dining counter", "Millwork", "Lighting"],
            ["commercial-build-outs", "interior-design"]),
    "bronze-owl": ("commercial", "a bar and lounge with leather banquettes, a long back bar and warm lighting",
                   ["Bar and lounge", "Banquettes", "Back bar", "Ceiling and lighting"],
                   ["commercial-build-outs", "interior-design"]),
    "ess-a-bagel": ("commercial", "a bakery and café with service counters, display cases and a signage wall",
                    ["Bakery-café interior", "Service counters", "Display cases", "Signage wall"],
                    ["commercial-build-outs", "flooring-installation"]),
    "lets-meat-bbq": ("commercial", "a Korean barbecue restaurant with table grills, a bar and extraction hoods",
                      ["Restaurant interior", "Bar", "Table grills and hoods", "Lighting"],
                      ["commercial-build-outs", "interior-design"]),
    "metro-marche": ("commercial", "a café with marble counters, a bright dining room and a new storefront",
                     ["Café build-out", "Marble counters", "Dining room", "Storefront"],
                     ["commercial-build-outs", "interior-design"]),
    "mulberry-vine": ("commercial", "a café with banquette seating, a service counter and a new storefront",
                      ["Café build-out", "Banquette seating", "Service counter", "Storefront"],
                      ["commercial-build-outs", "interior-design"]),
    "murrays-cheese": ("commercial", "a cheese bar and shop with bar seating, retail cases and a dining room",
                       ["Cheese bar and shop", "Bar seating", "Retail cases", "Dining room"],
                       ["commercial-build-outs", "interior-design"]),
    "oiji": ("commercial", "a restaurant with lantern lighting, leather banquettes and a marble bar",
             ["Restaurant interior", "Bar", "Banquettes", "Lighting"],
             ["commercial-build-outs", "interior-design"]),
    "ongi": ("commercial", "a restaurant with communal oak tables, banquettes and a slatted ceiling",
             ["Restaurant interior", "Communal tables", "Banquettes", "Slatted ceiling"],
             ["commercial-build-outs", "interior-design"]),
    "sea-lab": ("commercial", "a restaurant with a timber bar, tile, banquettes and rattan lighting",
                ["Restaurant interior", "Bar", "Banquettes", "Tile and lighting"],
                ["commercial-build-outs", "interior-design"]),
    "sushiritto": ("commercial", "a fast-casual restaurant with a service counter, timber walls and mosaic floor",
                   ["Fast-casual restaurant", "Service counter", "Timber wall cladding", "Mosaic tile floor"],
                   ["commercial-build-outs", "flooring-installation"]),
    "arabica": ("commercial", "a café built out from a bare shell to finished counters and floors",
                ["Café build-out from the shell", "Counters", "Floors", "Finishes"],
                ["commercial-build-outs", "flooring-installation"]),
    "dr-smood": ("commercial", "a café with marble counters, herringbone floors and a corner storefront",
                 ["Café build-out", "Marble counters", "Herringbone floor", "Storefront"],
                 ["commercial-build-outs", "flooring-installation"]),
    "oath-pizza": ("commercial", "a fast-casual pizza restaurant with a service line and dining room",
                   ["Fast-casual restaurant", "Service line", "Dining room", "Storefront"],
                   ["commercial-build-outs", "interior-design"]),
    "salad-box": ("commercial", "a fast-casual restaurant with a living plant wall, oak tables and a service line",
                  ["Fast-casual restaurant", "Plant wall", "Service line", "Dining room"],
                  ["commercial-build-outs", "interior-design"]),
    "veggie-grill": ("commercial", "a restaurant dining room with banquette seating and globe lighting",
                     ["Restaurant dining room", "Banquettes", "Lighting"],
                     ["commercial-build-outs", "interior-design"]),
}

# Real before/after pairs for the slider (same room, both photos from the job).
_BA = {
    "bradford": ("bradford-before-06", "bradford-02", "The fireplace wall: framed and raw before, marble surround and mantel after."),
    "mulberry": ("mulberry-before-05", "mulberry-02", "The living room corner: down to the subfloor before, new floor and fresh walls after."),
    "green": ("green-before-01", "green-03", "The bathroom: stripped to the substrate before, tiled floor to ceiling after."),
    "ironwood": ("ironwood-03", "ironwood-11", "The front entry: original tile before, new plank flooring after."),
    "3647": ("macadamia-01", "macadamia-02", "The living room: subfloor exposed during demolition, new floor finished."),
    "arabica": ("arabica-03", "arabica-01", "The café: a bare shell at the start, the finished room at the end."),
}

_TAIL_A = [" See the photos.", " See the project photos.", " See photos of the finished work.",
           " Browse photos of the finished job."]
_TAIL_B = ["", " Call or text (217) 512-0502.", " Free estimates: (217) 512-0502.",
           " Call (217) 512-0502 for a free estimate.", " Family-owned, based in Champaign, IL.",
           " Free estimates from our Champaign, IL team."]


def _desc(name, summary):
    base = f"{name} by RDI Luxury Interiors: {summary}."
    options = [base + a + b for b in _TAIL_B for a in _TAIL_A]
    fits = [o for o in options if 150 <= len(o) <= 160]
    if not fits:
        raise ValueError(f"no description length fits for {name}: base is {len(base)}")
    # prefer one that carries the phone number
    fits.sort(key=lambda o: ("512-0502" not in o, -len(o)))
    return fits[0]


# Near-identical copies of another shot in the same gallery (found by perceptual hash).
DUPLICATE_PHOTOS = {"arabica-13", "bom-07", "bronze-owl-07", "ironwood-02", "mulberry-vine-02",
    "murrays-cheese-10", "murrays-cheese-07", "oiji-mi-nyc-02", "ongi-broadway-05", "ongi-broadway-10",
    "salad-box-02", "sushiritto-03", "ruthrauff-05", "ruthrauff-10"}
# Mid-job shots (drop cloths, tools, wrapped stairs): kept out of finished-work galleries.
MESSY_PHOTOS = {"bradford-01", "bradford-08", "bradford-09", "green-01", "green-04",
    "ironwood-01", "ironwood-03", "ironwood-13", "coventry-01", "coventry-02", "coventry-03", "coventry-08",
    "ruthrauff-01", "macadamia-01", "macadamia-03", "macadamia-04", "macadamia-05",
    "pulaski-01", "pulaski-02", "pulaski-03", "pulaski-04", "pulaski-09", "pulaski-10", "pulaski-12", "pulaski-13",
    "arabica-03", "arabica-06", "arabica-07", "arabica-08", "arabica-09"}
# Cover photo for a project when the first gallery shot isn't the strongest finished view.
PROJECT_COVER = {"3647": "macadamia-07", "pulaski": "pulaski-06", "coventry": "coventry-12"}


def project_records(images, live):
    res_blurbs = live["residential_blurbs"]
    out = []
    for slug in PROJECT_ORDER:
        kind, summary, scope, services = _P[slug]
        name = live["projects"][slug]
        gallery = [k for k, v in images.items() if v["project"] == slug and v["kind"] == "after"
                   and k not in DUPLICATE_PHOTOS and k not in MESSY_PHOTOS]
        before = [k for k, v in images.items() if v["project"] == slug and v["kind"] == "before"]
        blurb = res_blurbs.get(slug) or summary[0].upper() + summary[1:] + "."
        intro = [blurb] if slug in res_blurbs else []
        intro.append(f"In short: {summary}." if slug in res_blurbs else
                     f"{name} is {summary}. The photos show the finished room.")
        intro.append("Want something similar? Richard will walk your space and give you a straight quote.")
        rec = {"slug": slug, "h1": name, "type": kind, "hero": PROJECT_COVER.get(slug, gallery[0]), "gallery": gallery,
               "before": before, "blurb": blurb, "lead": blurb, "intro": intro, "scope": scope,
               "services": [f"{x}-champaign-il" for x in services], "desc": _desc(name, summary)}
        if slug in _BA:
            b, a, cap = _BA[slug]
            if b in images and a in images:
                rec["ba"] = {"before": b, "after": a, "caption": cap}
        out.append(rec)
    return out


# ---------------------------------------------------------------- services --
SERVICES = [
 {"slug": "kitchen-remodeling-champaign-il", "name": "Kitchen Remodeling", "h1": "Kitchen Remodeling in Champaign, IL",
  "tile": "ruthrauff-08", "hero": "ruthrauff-07",
  "blurb": "Cabinets, counters, backsplash, floors and lighting.",
  "lead": "New cabinets, counters, backsplash, floors and lighting. Planned with you, built by our own crew, cleaned up every day.",
  "desc": "Kitchen remodeling in Champaign, IL: cabinets, counters, backsplash, flooring and paint from a family-owned crew. Free in-home estimates: (217) 512-0502.",
  "body": """<h2>Kitchen remodels, start to finish</h2>
<p>Most kitchen jobs start with one complaint. The layout fights you, the cabinets are worn out, or the floor is past saving. We look at the whole room before we quote, because fixing one thing usually touches three others.</p>
<p>We handle the work in order: demolition, any wall or drywall changes, cabinets, counters, backsplash, flooring, trim and paint. You deal with one company and one point of contact, and that's Richard.</p>
<h2>Keep what's worth keeping</h2>
<p>Not every kitchen needs to be gutted. If your cabinet boxes are solid, new doors and hardware may be enough. If your floor runs through the whole first level, we can replace it in one go so you don't end up with a seam at the doorway. One client had us install a new backsplash, swap an old utility sink and faucet, and run new flooring through the kitchen and hallway. We reused and stained the original baseboards instead of selling new ones.</p>
<h2>Living through it</h2>
<p>You still have to eat while we work. We plan the order of work so the kitchen is out of commission for as short a time as possible, keep the dust behind plastic, and clean up at the end of every day. Richard sends photo updates, so you know where things stand even when you're at work.</p>
<p>Want to see the finish we aim for? Look at the <a href="/projectposts/bradford/">Bradford</a> kitchen and the <a href="/projectposts/3642/">Ruthrauff</a> kitchen.</p>""",
  "scope": ["Cabinets, new or refreshed", "Countertops", "Backsplash tile", "Flooring", "Drywall, trim and paint", "Lighting", "Sink and faucet swaps", "Layout changes and doorways"],
  "process_h": "How a kitchen job runs",
  "process": [("Walkthrough and quote", "Richard measures, listens to what bugs you about the room, and quotes it on the visit."),
              ("Pick finishes", "We help you choose cabinets, counters, tile and flooring that fit the budget and the house."),
              ("Protect and demo", "Floors and nearby rooms get covered. Then what's going comes out."),
              ("Build", "Cabinets, counters, backsplash, floors, trim and paint, in that order, with photo updates."),
              ("Walkthrough", "We clean up and walk the finished kitchen with you before we call it done.")],
  "reviews": ["vikram", "aleida", "doug"], "projects": ["bradford", "3642", "mulberry"],
  "faqs": [("How long does a kitchen remodel take?", "It depends on the scope and on how long cabinets and counters take to arrive. A refresh with new floors, backsplash and paint moves much faster than a full gut. Richard gives you a timeline with the quote and tells you right away if anything changes."),
           ("Can you keep my cabinets and update the rest?", "Often, yes. If the boxes are solid we can work around them with new doors, hardware, counters, backsplash and floors. We'll tell you honestly whether they're worth keeping."),
           ("Do I need to move out during the remodel?", "Usually not. We seal off the work area, protect your floors and clean up every day. You'll be without a working kitchen for part of the job, and we plan the order of work to keep that stretch short."),
           ("Do you help pick finishes?", "Yes. We help with layout, cabinets, counters, tile and flooring so the pieces work together and fit your budget. If you already know exactly what you want, we'll build that."),
           ("What does a kitchen estimate cost?", "Nothing. Richard comes out, looks at the space, and gives you a quote while he's there.")],
  "related": ["bathroom-remodeling-champaign-il", "flooring-installation-champaign-il", "drywall-and-painting-champaign-il", "interior-design-champaign-il"]},

 {"slug": "bathroom-remodeling-champaign-il", "name": "Bathroom Remodeling", "h1": "Bathroom Remodeling in Champaign, IL",
  "tile": "green-03", "hero": "bradford-04",
  "blurb": "Full remodels, tub surrounds and water-resistant finishes.",
  "lead": "Full bathroom remodels, new tub surrounds and water-resistant finishes, done carefully in a room you can't go without for long.",
  "desc": "Bathroom remodeling in Champaign, IL: full remodels, tile, tub surrounds and water-resistant paint by a family-owned crew. Call (217) 512-0502 for an estimate.",
  "body": """<h2>Bathrooms that hold up to water</h2>
<p>A bathroom only stays good-looking if the parts you can't see are done right. Before tile or a surround goes up, we make sure the walls behind it are sound, the backer is right for a wet room, and the finishes are made for moisture.</p>
<p>We do full remodels down to the studs, and smaller jobs that fix the problem you have: a cracked tub surround, peeling paint, a dated vanity, a floor that has to go. One client called on a Saturday afternoon about cracks in her tub surround. Richard called back that day, looked at the photos she sent, and talked her through the fix. We installed a new surround and put water-resistant paint on the walls.</p>
<h2>What a full remodel includes</h2>
<p>On a full job we take the room down to what's solid, fix what's underneath, then build it back: backer board and waterproofing, wall and floor tile, the tub or shower, vanity, mirror, lighting and paint. On the <a href="/projectposts/green/">Green</a> bathroom we stripped the walls to the substrate and tiled the room floor to ceiling.</p>
<h2>Keeping the house usable</h2>
<p>If it's your only bathroom, tell us when we quote. We plan the order of work to keep your downtime short, keep the dust behind plastic, and keep the rest of the house clean. If new flooring runs into the bathroom, we pull the toilet and run the floor under it, so there's no patched cut line around the base. We did exactly that for one client's luxury vinyl install.</p>""",
  "scope": ["Tub and shower surrounds", "Wall and floor tile", "Backer board and waterproofing", "Vanities and tops", "Water-resistant paint", "Lighting and mirrors", "Flooring run under the toilet", "Full gut remodels"],
  "process_h": "How a bathroom job runs",
  "process": [("Look at the problem", "Send photos or have Richard come out. He'll tell you what's causing it and what it takes to fix."),
              ("Quote and plan", "You get a quote on the visit and a plan that keeps your downtime short."),
              ("Protect and remove", "We cover the path to the bathroom and take out what's failing or dated."),
              ("Build it back", "Backer, waterproofing, tile or surround, fixtures and paint, with photo updates as we go."),
              ("Clean and check", "Daily cleanup, then a final walkthrough together.")],
  "reviews": ["nicole", "vikram", "sarah"], "projects": ["green", "bradford", "coventry"],
  "faqs": [("Can you just replace a cracked tub surround?", "Yes. We look at why it cracked first, then install a new surround and finish the walls around it with water-resistant paint."),
           ("How long will I be without my bathroom?", "A surround or vanity swap is short. A full remodel takes longer because tile has to set and fixtures have to arrive. We plan the work to keep your downtime short and give you the schedule up front."),
           ("Do you do the tile work?", "Yes. Wall and floor tile, backer board and waterproofing are part of our full bathroom remodels."),
           ("What paint do you use in bathrooms?", "Water-resistant paint made for humid rooms, so it stands up to steam and doesn't peel."),
           ("Can you match the flooring in the rest of the house?", "If you want one continuous floor, we run it through the bathroom and under the toilet so every edge looks clean.")],
  "related": ["kitchen-remodeling-champaign-il", "flooring-installation-champaign-il", "water-damage-restoration-champaign-il", "drywall-and-painting-champaign-il"]},

 {"slug": "basement-remodeling-champaign-il", "name": "Basement Remodeling", "h1": "Basement Remodeling in Champaign, IL",
  "tile": "coventry-10", "hero": "coventry-04",
  "blurb": "Finished basements and rebuilds after water.",
  "lead": "Finish an unfinished basement or rebuild one after water. Insulation, drywall, trim, paint, flooring and stairs.",
  "desc": "Basement remodeling in Champaign, IL: finishing, insulation, drywall, flooring, stairs and rebuilds after water damage. Family-owned. Call (217) 512-0502 today.",
  "body": """<h2>Finishing a basement</h2>
<p>A finished basement is some of the most useful space you can add to a house without adding on. We frame where it's needed, insulate, hang and finish drywall, run trim, paint, and put down flooring that suits a room below grade. On the <a href="/projectposts/coventry/">Coventry</a> house we finished the basement living space with new carpet, rebuilt the stairs with new treads and railing, and painted throughout.</p>
<h2>Rebuilding after water</h2>
<p>A lot of our basement work starts with water: a storm, a backup, a slow leak nobody noticed. Wet drywall and insulation have to come out. Once the space is dry, we put it back together with new insulation, drywall, trim and paint. Done right, you shouldn't be able to tell anything happened. One client told us exactly that after we replaced the drywall and insulation in her basement after a storm.</p>
<p>If water is still getting in, that has to be fixed first. We'll tell you what we see. We don't want to finish a room that's going to get wet again, and neither do you.</p>
<h2>Getting your space back</h2>
<p>A basement that's out of use is a real hassle when it's where the laundry, the storage or the kids' room lives. On one job we stayed late on nights we didn't have to, so the family could use their basement again sooner. We protect the stairs and the rest of the house, keep the work area contained, and pick up every day.</p>""",
  "scope": ["Framing where needed", "Insulation", "Drywall hang and finish", "Trim and doors", "Paint", "Carpet or vinyl plank", "Stair treads and railings", "Rebuilds after water"],
  "process_h": "How a basement job runs",
  "process": [("Check for water", "Before anything else, we look for signs of moisture so we're not finishing a room that will get wet again."),
              ("Walk and quote", "Richard walks the space with you and gives you a quote on the spot."),
              ("Protect the house", "Stairs, floors and the path in and out get covered."),
              ("Build it out", "Framing, insulation, drywall, trim, paint and flooring, with photo updates."),
              ("Walkthrough", "We clean up daily and walk the finished room with you.")],
  "reviews": ["linda", "kody", "malcolm"], "projects": ["coventry", "mulberry", "ironwood"],
  "faqs": [("Can you finish a basement that's had water problems?", "Only once the source is dealt with. We look for signs of moisture, tell you what we see, and build once the space is staying dry."),
           ("What flooring works best in a basement?", "Luxury vinyl plank does well below grade because it doesn't mind some moisture. Carpet is warmer and quieter for a family room. We'll talk through which fits how you use the space."),
           ("Do you insulate the walls?", "Yes. Insulation goes in before drywall on finished walls, and we replace any that got wet."),
           ("Can you redo the basement stairs?", "Yes. New treads, risers, railing and paint are a common part of our basement jobs."),
           ("How fast can you start after water damage?", "Call us. Richard calls back quickly, and we know a wet basement can't wait. Tell us what happened and we'll get out to look as soon as we can.")],
  "related": ["water-damage-restoration-champaign-il", "flooring-installation-champaign-il", "drywall-and-painting-champaign-il", "bathroom-remodeling-champaign-il"]},

 {"slug": "water-damage-restoration-champaign-il", "name": "Water Damage Restoration", "h1": "Water Damage Restoration in Champaign, IL",
  "tile": "mulberry-08", "hero": "coventry-09",
  "blurb": "Wet drywall, insulation and trim, rebuilt like new.",
  "lead": "Storm, leak or backup. We tear out what's ruined and rebuild the room: insulation, drywall, trim, paint and floors.",
  "desc": "Water damage restoration in Champaign, IL: we tear out wet drywall and insulation and rebuild the room with new trim, paint and floors. Call (217) 512-0502.",
  "body": """<h2>Putting the room back together</h2>
<p>Water damage happens in two stages. First the water has to stop and the space has to dry out. Then the room has to be rebuilt. Our part is the rebuild: taking out wet drywall and insulation, replacing them, and finishing the room with trim and paint so it looks like nothing happened.</p>
<p>If the space is still wet when you call, tell us. We'll come look, tell you what we see, and let you know if it needs drying or another trade before we start closing walls.</p>
<h2>What we replace</h2>
<p>Most of the water jobs we see are basements after storms, but leaks happen anywhere: under a sink, behind a toilet, through a ceiling. We cut out damaged drywall, replace insulation, hang and finish new drywall, replace trim and baseboards, and paint. Where floors are ruined, we replace those too. On one basement we replaced all the trim after a water problem and stayed late on nights we didn't have to, so the family had their space back sooner.</p>
<h2>Keeping a record</h2>
<p>Richard sends photos as the job moves. If you're going through insurance, keep them: they show the damage and the repair step by step. We'll tell you plainly what we found and what we did. We won't tell you what your policy covers, because that's between you and your insurer.</p>
<p>Basement water is the most common call we get. If that's yours, see <a href="/basement-remodeling-champaign-il/">basement remodeling</a> too.</p>""",
  "scope": ["Wet drywall removal", "Insulation replacement", "Drywall hang and finish", "Trim and baseboards", "Paint", "Flooring replacement", "Ceiling repairs", "Daily cleanup"],
  "process_h": "How a water-damage rebuild runs",
  "process": [("Call us", "Tell us what happened. Richard calls back quickly."),
              ("Assess", "We look at what's damaged and whether the space is dry enough to rebuild."),
              ("Tear out", "Damaged drywall, insulation and trim come out, and the rest of the house gets protected."),
              ("Rebuild", "New insulation, drywall, trim, paint and floors where needed, with photo updates."),
              ("Clean and walk", "We leave it clean and walk the finished room with you.")],
  "reviews": ["linda", "kody", "malcolm", "kristine"], "projects": ["coventry", "mulberry", "3642"],
  "faqs": [("Do you dry out the water?", "Our part is the rebuild. If the space is still wet, we'll tell you, and let you know it needs drying before we close up walls."),
           ("How do I know if drywall needs replacing?", "If it's soft, stained, swollen or smells musty, it usually has to come out, along with the insulation behind it. We'll check and show you."),
           ("Can you match my existing paint and trim?", "Yes. We match paint and trim so the repair blends in. Clients regularly tell us they can't see where the work was done."),
           ("Do you work with insurance claims?", "We don't manage claims, and we won't guess at your coverage. The photos Richard sends during the job document the damage and the repair, which is worth keeping for your records."),
           ("How soon can you come out?", "Call (217) 512-0502. Water damage doesn't wait, so we get out to look as soon as we can.")],
  "related": ["basement-remodeling-champaign-il", "drywall-and-painting-champaign-il", "flooring-installation-champaign-il", "bathroom-remodeling-champaign-il"]},

 {"slug": "flooring-installation-champaign-il", "name": "Flooring Installation", "h1": "Flooring Installation in Champaign, IL",
  "tile": "ironwood-10", "hero": "macadamia-08",
  "blurb": "Vinyl plank with baseboards reinstalled and stained to match.",
  "lead": "Luxury vinyl plank, carpet and tile, installed with the baseboards pulled, reinstalled and stained to match.",
  "desc": "Flooring installation in Champaign, IL: luxury vinyl plank, carpet and tile, with baseboards removed, reinstalled and stained to match. Call (217) 512-0502.",
  "body": """<h2>Floors done the careful way</h2>
<p>The difference between a good floor job and a quick one shows at the edges. We pull the baseboards instead of nailing quarter round over the gap, install the floor, then put the baseboards back and stain them to match. Where a toilet sits on the floor, we pull it and run the new floor underneath, so there's no cut line around the base.</p>
<p>One client had us put luxury vinyl plank through the kitchen, hallway, front entrance, bathroom and laundry room. We reused and stained the original baseboards instead of selling new ones. That's how we like to work: keep what's good about your house.</p>
<h2>What we install</h2>
<p>Most of our floors are luxury vinyl plank. It's tough, handles moisture well in kitchens, baths, laundry rooms and basements, and comes in good-looking wood tones. We also install carpet for bedrooms and basements, and tile in bathrooms.</p>
<h2>Prep is half the job</h2>
<p>A floor is only as flat as what's under it. On the <a href="/projectposts/ironwood/">Ironwood</a> house we pulled up the old tile in the entry before running new plank through the halls. On <a href="/projectposts/3647/">Macadamia</a> we took the old floor down to the subfloor and prepped it before the new floor went in. If the subfloor needs repair, we show you before we cover it up.</p>
<h2>Picking a floor for each room</h2>
<p>Think about what each room puts the floor through. Entries and kitchens take grit, spills and heavy traffic. Bathrooms and laundry rooms take water. Bedrooms want something quiet and warm underfoot. Basements need a floor that won't mind a little moisture. We'll walk the house with you and suggest one floor that can run through most of it, plus anything that needs to be different, so you get fewer transitions and a house that reads as one.</p>""",
  "scope": ["Luxury vinyl plank", "Carpet", "Tile", "Old floor removal", "Subfloor prep and repair", "Baseboards removed and reinstalled", "Trim stained to match", "Transitions between rooms"],
  "process_h": "How a flooring job runs",
  "process": [("Measure and quote", "Richard measures the rooms and gives you a quote on the visit."),
              ("Pick the floor", "We help you choose a floor for each room's traffic and moisture."),
              ("Move and protect", "We plan for what needs moving and protect the rooms we're not working in."),
              ("Remove and prep", "The old floor and baseboards come up, and the subfloor gets fixed where needed."),
              ("Install and trim", "New floor down, baseboards back on and stained to match, then a walkthrough.")],
  "reviews": ["vikram", "katie", "doug"], "projects": ["3647", "ironwood", "mulberry"],
  "faqs": [("Do you remove the baseboards or use quarter round?", "We remove the baseboards, install the floor, and reinstall them, staining them to match where needed. It's more work, and it looks much better."),
           ("Is luxury vinyl plank good for kitchens and bathrooms?", "Yes. It handles spills and humidity well, which is why we use it in kitchens, baths, laundry rooms and basements."),
           ("Can you run one floor through several rooms?", "Yes. One continuous floor through the kitchen, hall and entry looks cleaner and avoids extra transitions."),
           ("Do I need to move my furniture first?", "Tell us what's in the rooms when we quote, and we'll plan for moving what has to move."),
           ("What if my subfloor is damaged?", "We find it when the old floor comes up, show you, and fix it before the new floor goes down.")],
  "related": ["kitchen-remodeling-champaign-il", "bathroom-remodeling-champaign-il", "basement-remodeling-champaign-il", "drywall-and-painting-champaign-il"]},

 {"slug": "drywall-and-painting-champaign-il", "name": "Drywall and Painting", "h1": "Drywall and Painting in Champaign, IL",
  "tile": "ruthrauff-09", "hero": "ruthrauff-14",
  "blurb": "Drywall, ceilings, paint, trim and carpentry.",
  "lead": "Drywall repair, ceilings, paint and trim, plus carpentry like moving a doorway or freeing painted-shut windows.",
  "desc": "Drywall and painting in Champaign, IL: drywall and ceiling repair, interior paint, trim and carpentry like moving doorways. Family-owned. Call (217) 512-0502.",
  "body": """<h2>Walls and ceilings that look untouched</h2>
<p>Good drywall work disappears. Whether it's a patch after a plumber has been in the wall, a whole room after water damage, or a ceiling full of cracks, the goal is the same: when we're done, you shouldn't be able to find it. One client had us redo a ceiling, and you can't tell where the old surface ended.</p>
<h2>Carpentry and trim</h2>
<p>A lot of our smaller jobs are carpentry. We moved a doorway in one family's house so guests could reach the bathroom from the hallway without walking through their son's bedroom. We reused the original door and trim and matched both paint colors. For another client we freed windows that had been painted shut, cleaned them, and put them back so they open and close properly.</p>
<p>We also install and replace baseboards, casing, wainscoting and doors. On the <a href="/projectposts/3642/">Ruthrauff</a> house, wainscoting and two-tone paint gave plain rooms some character.</p>
<h2>Painting</h2>
<p>We paint walls, ceilings and trim, and use water-resistant paint in bathrooms and other humid rooms. Before a can opens, furniture is moved or covered, floors are tarped and edges are taped. At the end of each day the room is picked up and things go back where they were.</p>
<h2>Older walls need a lighter touch</h2>
<p>A lot of houses around here have plaster walls, original wood trim and windows that have been painted many times over. Those need a different approach than new drywall. We patch plaster so the repair doesn't crack back out, match the texture of the wall around it, and work around original trim instead of tearing it off. If something in an old house is worth keeping, we'll say so before we pull it out.</p>""",
  "scope": ["Drywall patches and full rooms", "Ceiling repair", "Interior paint", "Trim, baseboards and casing", "Wainscoting", "Moving or adding doorways", "Window restoration", "Door installs"],
  "process_h": "How a drywall and paint job runs",
  "process": [("Walk the rooms", "Richard looks at the damage or the change you want and quotes it on the spot."),
              ("Cover everything", "Floors get tarped and furniture is moved or covered before work starts."),
              ("Fix and finish", "Drywall, mud, sand and prime, or the carpentry change, with photo updates."),
              ("Paint", "Walls, ceilings and trim, matched to what you have or what you pick."),
              ("Put it back", "We clean up, put things back where they were, and walk it with you.")],
  "reviews": ["katie", "eric", "benjamin"], "projects": ["3642", "mulberry", "bradford"],
  "faqs": [("Can you match my existing paint color?", "Yes. We match existing colors so a repair blends in with the rest of the room. On one job we matched two colors on either side of a moved doorway."),
           ("Can you fix windows that are painted shut?", "Yes. We free them, clean them and reinstall them so they open and close the way they should."),
           ("Do you take small drywall jobs?", "Yes. A single patch or a cracked ceiling is worth a call. We quote it like any other job."),
           ("Can you move a doorway?", "Often, yes. We look at what's in the wall first. When we can, we reuse the existing door and trim so it matches the rest of the house."),
           ("How do you keep the dust down?", "Floors get covered, furniture gets moved or tarped, and we clean up at the end of every day.")],
  "related": ["water-damage-restoration-champaign-il", "basement-remodeling-champaign-il", "flooring-installation-champaign-il", "kitchen-remodeling-champaign-il"]},

 {"slug": "commercial-build-outs-champaign-il", "name": "Commercial Build-Outs", "h1": "Commercial Build-Outs in Champaign, IL",
  "tile": "bronze-owl-02", "hero": "mulberry-vine-03",
  "blurb": "Restaurants, cafés, bars and shops, built to open on time.",
  "lead": "Restaurant, café and retail build-outs, run by someone who managed restaurant job sites in New York City.",
  "desc": "Commercial build-outs in Champaign, IL: restaurants, cafés, bars and shops, run by a former NYC restaurant site manager. Free walkthrough: (217) 512-0502.",
  "body": """<h2>Built by someone who's run restaurant jobs</h2>
<p>Before RDI, Richard managed job sites on restaurant build-outs in New York City, from high-end, design-recognized rooms to well-known restaurant brands. Those jobs have no slack. The opening date is set, and every day late costs the owner money. That's the experience we bring to commercial work here.</p>
<p>We build out restaurants, cafés, bars and shops: walls, ceilings, millwork, counters and bars, flooring, finishes, and the punch list before you open. See <a href="/projectposts/bronze-owl/">Bronze Owl</a>, <a href="/projectposts/murrays-cheese/">Murray’s Cheese</a> and <a href="/projectposts/sushiritto/">Sushiritto</a> in our portfolio.</p>
<h2>What owners tell us matters</h2>
<p>Restaurant owners who've worked with us talk about the same few things: clear communication, staying on track, and a clean site. One owner said Richard delivered his restaurant on time and within budget, and made sure everything was right before the doors opened. Another said we wrapped up their equipment so it stayed clean while we worked.</p>
<h2>Working in a space that's open</h2>
<p>Not every commercial job is an empty shell. If you're operating during the work, tell us when we walk the space. We'll plan the work around your business, cover equipment and stock, and leave the space clean enough to serve in.</p>
<h2>One point of contact</h2>
<p>On a build-out you shouldn't have to chase anyone for answers. Richard is your point of contact from the first walkthrough to the punch list. You'll get regular photo updates and straight answers about where the job stands, what's next, and anything that could affect your opening date. When something comes up, and on commercial jobs something always does, you hear about it early, along with how we plan to handle it.</p>""",
  "scope": ["Restaurant and café build-outs", "Bars and counters", "Banquettes and millwork", "Walls and ceilings", "Flooring", "Finishes and paint", "Equipment protection", "Punch list before opening"],
  "process_h": "How a build-out runs",
  "process": [("Walk the space", "Richard walks it with you and your plans, and talks through timeline and budget."),
              ("Plan the schedule", "We work back from the date you need to open."),
              ("Protect and build", "Equipment and finished areas get covered, then walls, ceilings, millwork and finishes go in."),
              ("Keep you posted", "Regular photo updates, so you know where things stand."),
              ("Punch list", "We walk it with you and finish the list before you open.")],
  "reviews": ["brett", "terra", "lee"], "projects": ["bronze-owl", "murrays-cheese", "sushiritto"],
  "faqs": [("Do you build from an architect's or designer's drawings?", "Yes. We build from your design team's plans, or help with layout and finishes if you don't have a designer."),
           ("Can you work around my opening date?", "That's how we plan commercial jobs: we start from the date you need to open and work backward."),
           ("Can you work while we're open?", "Tell us when we walk the space. We plan around your business and cover equipment and stock so it stays clean."),
           ("What kinds of businesses do you build out?", "Mostly restaurants, cafés, bars and shops. Our commercial portfolio shows examples."),
           ("Where does Richard's commercial experience come from?", "Before starting RDI, he managed restaurant build-outs in New York City, from high-end, design-recognized spaces to well-known restaurant brands.")],
  "related": ["interior-design-champaign-il", "flooring-installation-champaign-il", "drywall-and-painting-champaign-il", "kitchen-remodeling-champaign-il"]},

 {"slug": "interior-design-champaign-il", "name": "Interior Design", "h1": "Interior Design in Champaign, IL",
  "tile": "oiji-02", "hero": "oiji-mi-nyc-03",
  "blurb": "Design consulting and space planning, by the people who build it.",
  "lead": "Design consulting and space planning: layout, finishes and materials, planned by the people who'll build it.",
  "desc": "Interior design in Champaign, IL: design consulting, space planning and finish selection from a team that also builds it. Homes and restaurants. (217) 512-0502.",
  "body": """<h2>Design you can actually build</h2>
<p>We're builders who design, not designers who hand you off. When we help plan a room, we're thinking about how it goes together: what's behind the wall, how long a material takes to arrive, what holds up to kids and dogs. You get a plan that looks right and can be built on your budget.</p>
<h2>What design help looks like</h2>
<p>Sometimes it's space planning: where a doorway should go, how to make a kitchen work better, whether a wall can come out. Sometimes it's finishes: flooring, tile, cabinet colors, paint and lighting that work together. We talk through the options and give you a straight opinion when you ask for one.</p>
<p>Clients tell us the result matched what they had in mind, and sometimes went past it. One said the house turned out exactly as she'd envisioned. A restaurant owner said Richard took his vision and made it better than he'd imagined.</p>
<h2>Commercial interiors</h2>
<p>For a restaurant or shop, the room is part of the brand. Guests notice the lighting, the seating, the materials at the bar. Look at <a href="/projectposts/oiji/">Oiji</a>, <a href="/projectposts/bom/">BOM</a> and <a href="/projectposts/ongi/">Ongi</a> for the kind of rooms we've worked on. If you're planning one, see <a href="/commercial-build-outs-champaign-il/">commercial build-outs</a>.</p>
<h2>Where a little planning saves a lot</h2>
<p>The most expensive mistakes in a remodel get made before any work starts: a kitchen layout that leaves no counter by the stove, lighting that leaves the corners dark, a floor that doesn't run cleanly from room to room. An hour of planning on site catches most of these. We'll point them out while they're still easy to change, and tell you which upgrades are worth the money in your house and which ones aren't.</p>""",
  "scope": ["Space planning", "Layout changes", "Finish and material selection", "Flooring, tile and paint colors", "Cabinet and counter choices", "Lighting plans", "Commercial interiors"],
  "process_h": "How design help works",
  "process": [("Talk it through", "Tell us what isn't working and how you want the room to feel."),
              ("Look at the space", "Richard walks it with you and points out what's easy, what's possible and what's costly."),
              ("Plan", "Layout and finishes, matched to your budget."),
              ("Build", "Our crew builds it, so nothing gets lost between the plan and the job."),
              ("Finish", "Final walkthrough with you, punch list done.")],
  "reviews": ["aleida", "brett", "sarah"], "projects": ["oiji", "bom", "ongi"],
  "faqs": [("Can you help if I already have a design?", "Yes. If you have a designer or plans, we build from them and flag anything that will cause trouble during construction."),
           ("What does design consulting cover?", "Layout and space planning, plus choosing finishes and materials: flooring, tile, cabinets, counters, paint and lighting."),
           ("Do you work on commercial interiors?", "Yes. Restaurants, cafés and shops are a big part of our work."),
           ("Can you work within a set budget?", "Yes. Tell us the number up front. We'll plan around it and tell you where the money does the most."),
           ("How do we get started?", "Call (217) 512-0502 or send the form. Richard will set a time to see the space.")],
  "related": ["kitchen-remodeling-champaign-il", "bathroom-remodeling-champaign-il", "commercial-build-outs-champaign-il", "flooring-installation-champaign-il"]},
]
SVC = {s["slug"]: s for s in SERVICES}


# --------------------------------------------------------------- locations --
def _loc(city, slug_city, hero, lead, desc, body, reviews, projects, faqs, nearby):
    return {"slug": f"home-remodeling-{slug_city}-il", "city": city, "h1": f"Home Remodeling in {city}, IL",
            "hero": hero, "lead": lead, "desc": desc, "body": body, "reviews": reviews,
            "reviews_h": "What our clients say", "projects": projects, "faqs": faqs, "nearby": nearby}


LOCATIONS = [
 _loc("Champaign", "champaign", "ironwood-14",
  "Our shop is here. Kitchens, bathrooms, basements, floors, drywall and paint, done by a family business that lives in town.",
  "Home remodeling in Champaign, IL from a family-owned local crew: kitchens, bathrooms, basements, flooring, drywall and paint. Free estimates: (217) 512-0502.",
  """<h2>Remodeling in Champaign, from people who live here</h2>
<p>RDI Luxury Interiors is based in Champaign. That makes this the easiest place for us to work: Richard can usually get out to look at a job quickly, and when something on site needs a fast answer, we're close by.</p>
<p>We take on whole-house remodels and single rooms, and we treat both the same way. You get one point of contact, a quote at the first visit, photo updates while we work, and a clean house at the end of every day.</p>
<h2>What we see in Champaign homes</h2>
<p>Champaign has a real mix of houses: older homes with plaster walls and original trim, mid-century ranches, newer subdivisions, and plenty of rental properties. The jobs vary just as much. Some clients want a kitchen that finally works. Some need a basement put back together after a storm. Landlords call us to turn a worn unit around between tenants: new floors, patched and painted walls, a refreshed bath.</p>
<p>Basements are a big part of our work here. Heavy spring storms put water where it shouldn't be, and wet drywall and insulation have to come out. We rebuild the room once it's dry, with new insulation, drywall, trim and paint, so it looks like nothing happened.</p>
<h2>Start with one room or the whole house</h2>
<p>If you're not sure where to start, start with what's bothering you most. Richard will walk the house with you, tell you what he'd tackle first, and price it while he's there. No pressure, and no upsell.</p>
<p>See <a href="/kitchen-remodeling-champaign-il/">kitchen remodeling</a>, <a href="/bathroom-remodeling-champaign-il/">bathroom remodeling</a> or <a href="/basement-remodeling-champaign-il/">basement remodeling</a> for details on each.</p>""",
  ["benjamin", "katie", "doug"], ["ironwood", "bradford", "coventry"],
  [("How quickly can you come out in Champaign?", "Champaign is home base, so it's where we can get to fastest. Call (217) 512-0502 and Richard will set a time, usually within a few days and sooner for water damage."),
   ("Do you work on rental properties?", "Yes. We turn units around between tenants with new flooring, drywall patches, paint and bathroom updates, and we keep the job on a tight schedule."),
   ("Can you remodel an older Champaign home without losing its character?", "Yes. We patch plaster, keep original trim where it's worth keeping, and free up windows that have been painted shut, so the house still feels like itself."),
   ("Do you handle small jobs?", "Yes. A moved doorway, a cracked ceiling or one room of flooring is worth a call. We quote it like any other job."),
   ("Who will I deal with?", "Richard. He walks the job, writes the quote, and stays your point of contact until the final walkthrough.")],
  ["home-remodeling-urbana-il", "home-remodeling-danville-il", "home-remodeling-decatur-il", "home-remodeling-bloomington-il"]),

 _loc("Urbana", "urbana", "mulberry-09",
  "Careful remodeling for Urbana homes, especially older ones: plaster, original trim, stuck windows and tired floors.",
  "Home remodeling in Urbana, IL: careful work on older homes, from plaster and trim repair to kitchens, baths and new floors. Family-owned. Call (217) 512-0502.",
  """<h2>Remodeling in Urbana</h2>
<p>Urbana sits right next to our shop in Champaign, so getting to your house is quick. We work throughout Urbana on everything from single repairs to full remodels: kitchens, bathrooms, basements, floors, drywall, paint and trim.</p>
<h2>Older houses need a lighter hand</h2>
<p>Many Urbana homes have been around a long time, and they show it in good ways and bad. Original wood trim and old windows are worth keeping. Plaster walls crack. Windows get painted shut after a few too many coats. Floors wear through.</p>
<p>We work with what the house has instead of tearing it out. We patch plaster so the repair holds and matches the wall around it. We free windows that have been painted shut, clean them and reinstall them so they open again. One client had us do exactly that and said they looked good as new. When we lay new floors, we pull the baseboards and reinstall them rather than covering the gap with quarter round.</p>
<h2>Updating without starting over</h2>
<p>An older house doesn't have to be gutted to feel new. A kitchen can often get new counters, backsplash, floors and paint around solid cabinets. A bathroom can get a new tub surround and water-resistant paint. A dark room can get better lighting and a lighter floor. We'll show you where the money goes furthest, and we'll tell you when something really does need to be replaced.</p>
<p>On the <a href="/projectposts/mulberry/">Mulberry</a> house, an older home, we kept the original wood trim and windows while putting in new floors, drywall and paint throughout.</p>""",
  ["benjamin", "eric", "aleida"], ["mulberry", "3642", "pulaski"],
  [("Do you work on older homes in Urbana?", "Yes, and we like them. We patch plaster, keep original trim and windows where we can, and match new work to what's already there."),
   ("Can you fix windows that are painted shut?", "Yes. We free them, clean them and reinstall them so they open and close properly again."),
   ("How far is Urbana from you?", "Right next door. Our shop is in Champaign, so we can get to Urbana quickly for a walkthrough or a water-damage call."),
   ("Will new floors look right in an old house?", "Yes, if they're installed carefully. We pull and reinstall the baseboards, stain them to match, and run the floor so the transitions look clean."),
   ("Do you give free estimates in Urbana?", "Yes. Richard comes out, looks at the work and gives you a quote on the visit.")],
  ["home-remodeling-champaign-il", "home-remodeling-danville-il", "home-remodeling-mattoon-il"]),

 _loc("Bloomington", "bloomington", "bradford-12",
  "Kitchens, basements, bathrooms and floors for Bloomington homes, with the same crew and the same care as at home in Champaign.",
  "Home remodeling in Bloomington, IL: kitchens, basements, bathrooms and flooring by a family-owned crew from Champaign. Free in-home estimates: (217) 512-0502.",
  """<h2>Remodeling in Bloomington</h2>
<p>Bloomington is about an hour west of our shop in Champaign, and we take on remodeling jobs there regularly. The drive doesn't change how we work: Richard still walks the job himself, quotes it on the visit, and stays your point of contact until it's done.</p>
<h2>How we run a job out of town</h2>
<p>On jobs farther from Champaign we plan the schedule tightly so the crew is on your project in solid blocks of days, not scattered visits. Materials are ordered ahead so nobody's waiting on a delivery. You'll get photo updates as the job moves, so you can see progress even on days you're not home.</p>
<p>The rest is the same as anywhere: floors and belongings covered before work starts, the site picked up every day, and a walkthrough together at the end.</p>
<h2>Bloomington homes</h2>
<p>Bloomington has older homes near the center of town and plenty of newer subdivisions further out. The newer houses often come with unfinished basements that are begging to be used. Finishing one is some of the most useful space you can add without building on: insulation, drywall, trim, paint, flooring and stairs. On the <a href="/projectposts/coventry/">Coventry</a> house we finished the basement with new carpet and rebuilt the stairs and railing.</p>
<p>Older houses tend to need kitchens and bathrooms brought up to date, floors replaced, and walls patched and painted. We handle all of it, so you're not juggling separate trades.</p>
<p>If you own a restaurant or shop in Bloomington, see our <a href="/commercial-build-outs-champaign-il/">commercial build-outs</a> too.</p>""",
  ["linda", "sarah", "vikram"], ["coventry", "bradford", "3647"],
  [("Do you really travel to Bloomington?", "Yes. It's about an hour from our Champaign shop, and we schedule jobs there regularly."),
   ("Will Richard come out himself?", "Yes. He does the walkthrough and the quote himself, and he's your point of contact for the whole job."),
   ("Can you finish my basement?", "Yes. Insulation, drywall, trim, paint, flooring and stairs. If there's any sign of water, we look at that first."),
   ("How do you keep an out-of-town job on schedule?", "We order materials ahead and keep the crew on your job in solid blocks of days, with photo updates so you always know where things stand."),
   ("How do I get an estimate in Bloomington?", "Call (217) 512-0502 or send the form. Richard will set a time to come out and quote it on the visit.")],
  ["home-remodeling-champaign-il", "home-remodeling-decatur-il", "home-remodeling-kankakee-il"]),

 _loc("Decatur", "decatur", "mulberry-06",
  "Remodeling and repair for Decatur homes: water-damaged basements, worn-out floors, dated kitchens and bathrooms.",
  "Home remodeling in Decatur, IL: basement and water-damage repair, flooring, kitchens and bathrooms from a family-owned crew. Free estimates: (217) 512-0502.",
  """<h2>Remodeling in Decatur</h2>
<p>Decatur is under an hour from our shop in Champaign, and it's a regular part of our service area. We take on whole remodels and single repairs, and we run them the same way we do at home: one point of contact, a quote at the first visit, photo updates during the work, and daily cleanup.</p>
<h2>Fixing what's worn out</h2>
<p>Plenty of Decatur homes have good bones and tired finishes. Floors that have worn through. Bathrooms with cracked surrounds and peeling paint. Kitchens that haven't changed in decades. These jobs don't always need a full gut. A new tub surround and water-resistant paint can fix a failing bathroom. New luxury vinyl plank through the main floor, with the baseboards pulled and reinstalled, can make a whole house feel different.</p>
<h2>Basements and water</h2>
<p>Basements take a beating after heavy rain, especially in houses that have stood for a few decades. When water gets in, wet drywall and insulation have to come out before mold has a chance to start. Once the space is dry, we rebuild it: new insulation, drywall, trim and paint, plus flooring if needed. If water is still getting in, we'll tell you so before we close anything up. There's no point finishing a room that's going to get wet again.</p>
<h2>Built-ins and original details</h2>
<p>Older houses often have built-in cabinets, hutches and trim that are worth saving. On the <a href="/projectposts/pulaski/">Pulaski</a> house, the built-in cabinetry stayed. We'd rather refinish something solid than replace it with something that won't last as long.</p>""",
  ["malcolm", "kody", "nicole"], ["pulaski", "coventry", "ironwood"],
  [("How far is Decatur from your shop?", "Under an hour from Champaign. We schedule jobs in Decatur regularly."),
   ("Can you repair a basement after water damage?", "Yes. We remove wet drywall and insulation, then rebuild with new insulation, drywall, trim, paint and flooring once the space is dry."),
   ("Do I need a full bathroom remodel?", "Not always. If the surround is cracked or the paint is failing, a new surround and water-resistant paint may be all it needs. Richard will tell you honestly."),
   ("Can you save the built-ins in my house?", "Often. If the cabinetry is solid, refinishing it usually looks better and costs less than replacing it."),
   ("How do I get started in Decatur?", "Call (217) 512-0502 or send the form. Richard will come out, look at the work and quote it on the visit.")],
  ["home-remodeling-champaign-il", "home-remodeling-bloomington-il", "home-remodeling-mattoon-il"]),

 _loc("Mattoon", "mattoon", "mulberry-10",
  "Floors, bathrooms, basements and kitchens for Mattoon homes, from a Champaign family business that makes the trip.",
  "Home remodeling in Mattoon, IL: flooring, bathrooms, basements, kitchens and repairs from a family-owned Champaign crew. Free estimates: call (217) 512-0502.",
  """<h2>Remodeling in Mattoon</h2>
<p>Mattoon is about an hour south of our shop in Champaign. It's part of our regular service area, and Mattoon homeowners get the same crew and the same care as clients down the street from us.</p>
<h2>Why the drive doesn't change anything</h2>
<p>Richard walks every job himself before we quote it. He'll come down, look at the work with you, and give you a price while he's there. Once the job is scheduled, we plan it so the crew is on site for solid stretches of days, and we bring what's needed so nobody's waiting on a run to the store. Photo updates keep you posted on the days you're at work.</p>
<h2>The jobs we do</h2>
<p>A lot of the work in smaller towns around Central Illinois is about getting more life out of a house that's been well used. New floors are often the biggest change for the money. On the <a href="/projectposts/3647/">Macadamia</a> house we took the old floor down to the subfloor, prepped it, and laid new plank flooring through the living space. On the <a href="/projectposts/ironwood/">Ironwood</a> house we pulled up old tile and ran new plank through the entry and halls.</p>
<p>We also remodel bathrooms, finish and repair basements, update kitchens, and handle drywall, paint and trim. If you need more than one of those, one crew does all of it, so you're not coordinating separate trades.</p>
<h2>Small jobs are welcome</h2>
<p>Not every call is a big remodel. If you have a single room of flooring, a bathroom that needs a new surround, or water damage in one corner of the basement, call anyway. We'll tell you straight what it takes.</p>""",
  ["vikram", "kristine", "doug"], ["3647", "ironwood", "green"],
  [("Do you work in Mattoon?", "Yes. It's about an hour south of our Champaign shop and part of our regular service area."),
   ("Will you come out for a small job in Mattoon?", "Yes. Call and tell us what's going on. If it's small, we'll say so, and still give you a straight quote."),
   ("What kind of flooring do you install?", "Mostly luxury vinyl plank, plus carpet and tile. We pull and reinstall the baseboards and stain them to match."),
   ("How do you schedule jobs outside Champaign?", "We plan the crew in solid blocks of days on your job and bring the materials with us, so the work keeps moving."),
   ("How do I get a quote?", "Call (217) 512-0502 or send the form. Richard will come down and quote it on the visit.")],
  ["home-remodeling-champaign-il", "home-remodeling-decatur-il", "home-remodeling-urbana-il"]),

 _loc("Danville", "danville", "ironwood-08",
  "Drywall, paint, trim, floors, kitchens and baths for Danville homes, done carefully and cleaned up every day.",
  "Home remodeling in Danville, IL: drywall, paint, trim, flooring, kitchens and bathrooms by a family-owned crew from Champaign. Free estimates: (217) 512-0502.",
  """<h2>Remodeling in Danville</h2>
<p>Danville is less than an hour east of our shop in Champaign, and we work there as part of our regular service area. Richard walks each job himself, gives you a quote on the visit, and stays your point of contact until the final walkthrough.</p>
<h2>Walls, trim and the details</h2>
<p>A lot of houses in and around Danville are older, and older houses need detail work. Cracked plaster and drywall. Trim that's been painted over too many times. Doors that stick. Windows that haven't opened in years. These are the jobs a big remodeling company doesn't want, and they're the ones that make a house feel cared for again. We're happy to take them on, one room or one window at a time.</p>
<p>We patch and refinish walls and ceilings so you can't see where the repair was. We replace or restore trim and baseboards. We've moved doorways, reusing the original door and trim and matching the paint on both sides so the change looks like it was always there.</p>
<h2>Bigger projects, same care</h2>
<p>When a house needs more, we do that too: new kitchens, bathroom remodels, floors through the whole main level, basements finished or rebuilt after water. On the <a href="/projectposts/3642/">Ruthrauff</a> house we did a new kitchen, plank flooring, wainscoting and paint, room by room.</p>
<h2>Protecting your house while we work</h2>
<p>Before we start, floors get covered and furniture is moved or tarped. At the end of every day the site gets picked up. When we're done, things go back where they were. Clients notice that more than anything, and it's how we'd want our own houses treated.</p>""",
  ["eric", "katie", "sarah"], ["3642", "mulberry", "bradford"],
  [("Do you work in Danville?", "Yes. It's less than an hour east of our Champaign shop and part of our regular service area."),
   ("Do you take small repair jobs?", "Yes. Drywall patches, trim, sticking doors and painted-shut windows are all worth a call."),
   ("Can you match my existing trim and paint?", "Yes. We match paint colors and trim profiles so repairs blend in with the rest of the house."),
   ("Can you do a whole kitchen or bathroom in Danville?", "Yes. Full kitchens, bathrooms, floors and basements are all part of what we do here."),
   ("How do I get an estimate?", "Call (217) 512-0502 or use the form. Richard will come out and quote it on the visit.")],
  ["home-remodeling-urbana-il", "home-remodeling-champaign-il", "home-remodeling-kankakee-il"]),

 _loc("Kankakee", "kankakee", "coventry-14",
  "Basements, floors, bathrooms and kitchens for Kankakee homes, from a Champaign family business that travels for the right job.",
  "Home remodeling in Kankakee, IL: basements, water-damage repair, flooring, bathrooms and kitchens from a family-owned crew. Free estimates: (217) 512-0502.",
  """<h2>Remodeling in Kankakee</h2>
<p>Kankakee is the northern edge of our service area, a little over an hour up I-57 from our shop in Champaign. We take on remodeling work there, and Kankakee homeowners get the same process as everyone else: Richard walks the job, quotes it on the visit, and stays your contact until it's done.</p>
<h2>Making a longer trip work</h2>
<p>For jobs this far out, planning matters. We confirm the scope and the materials before the crew arrives, so the time on site is spent working, not waiting. We schedule the crew in solid stretches so the job moves steadily, and you get photo updates along the way so you're never guessing.</p>
<h2>Basements after heavy rain</h2>
<p>Basement water is one of the most common reasons people call us. After a heavy rain or a backup, wet drywall and insulation need to come out. Once the space is dry, we rebuild: new insulation, drywall, trim, paint, and new flooring where the old floor is ruined. One client told us they couldn't tell drywall had been replaced once we were done. If water is still coming in, we'll tell you before we build, so you're not paying to finish a room twice.</p>
<h2>Everything else inside the house</h2>
<p>We also do kitchens, bathrooms, flooring, drywall, paint, trim and carpentry. Outside the basement, the work we do most is new floors through the main level and bathrooms brought up to date. On the <a href="/projectposts/coventry/">Coventry</a> house, besides finishing the basement, we built a new deck with black balusters.</p>
<p>If you're weighing whether a job is worth the trip, call and ask. We'll tell you straight.</p>""",
  ["linda", "kristine", "malcolm"], ["coventry", "ironwood", "3647"],
  [("Do you work in Kankakee?", "Yes. It's the north end of our service area, a little over an hour from our Champaign shop."),
   ("Can you repair a basement after water damage in Kankakee?", "Yes. We remove what's ruined and rebuild with new insulation, drywall, trim, paint and flooring once the space is dry."),
   ("Is my project big enough for you to travel?", "Call and describe it. We'll tell you honestly whether it makes sense, and if it does, we'll plan it so the crew's time on site is well used."),
   ("How do you keep the job moving from Champaign?", "We confirm scope and materials before we arrive, keep the crew on your job in solid stretches, and send photo updates as we go."),
   ("How do I get an estimate?", "Call (217) 512-0502 or send the form. Richard will set a time to come up and quote it on the visit.")],
  ["home-remodeling-champaign-il", "home-remodeling-bloomington-il", "home-remodeling-danville-il"]),
]

# A further section per city, each written for that page alone.
_EXTRA = {
 "Champaign": """<h2>Kitchens and bathrooms</h2>
<p>The rooms people use most wear out first. In a kitchen that might mean new counters and a backsplash around solid cabinets, or a full layout change with new cabinets, floors and lighting. In a bathroom it might be a cracked tub surround and peeling paint, or a gut down to the studs with new tile, vanity and fixtures. Because we're local, Richard can stop by mid-job to check details, and you can see samples in your own light before anything is ordered. Both rooms get covered floors, plastic on the doorways, and a daily cleanup so the rest of the house stays livable.</p>""",
 "Urbana": """<h2>Basements in older houses</h2>
<p>Older basements were built for storage and furnaces, not family rooms. Many have low spots, old paint flaking off the walls, and signs that water has come in at some point. Before we finish one, we look for those signs and talk through them with you. If the space stays dry, we can insulate, hang drywall, run trim, paint and lay a floor that suits a room below grade. If it doesn't, we'll say so plainly. You don't want to pay to finish a basement twice, and we don't want to build something we'd have to tear out after the next heavy rain.</p>""",
 "Bloomington": """<h2>Getting ready for the walkthrough</h2>
<p>To make the first visit count, have a rough idea of what you want done and what you'd like to spend. Pictures you've saved help, and so do photos of any damage. Richard will look at the rooms, ask how you use them, point out anything he sees that you should know about, and give you a quote while he's there. If the job is bigger than one visit can price, he'll say what he needs to finish the number and get it back to you quickly. Either way, you'll know what the work involves before you decide.</p>""",
 "Decatur": """<h2>Floors that run through the house</h2>
<p>New flooring is often the change Decatur homeowners notice most. Running one floor through the kitchen, hallway, entry, bathroom and laundry room cuts down on transitions and makes the house feel bigger. We pull the baseboards instead of covering the gap with quarter round, lay the floor, then reinstall the baseboards and stain them to match. Where a toilet sits on the floor, we pull it and run the new floor underneath. It takes longer than the shortcut, and we think it's worth the time. It's also the difference between a floor that looks installed and one that looks like it was always there.</p>""",
 "Mattoon": """<h2>Bathrooms that hold up</h2>
<p>A bathroom gets more water and steam than any other room, so the work behind the finish matters most. When a tub surround cracks or paint starts peeling, we look at why before we fix it. A new surround and water-resistant paint solve a lot of problems. A full remodel takes the room down to what's solid, adds proper backer and waterproofing, and builds it back with tile, a vanity, lighting and paint. If it's your only bathroom, tell us when we quote, and we'll plan the work so you're without it for as short a time as possible.</p>""",
 "Danville": """<h2>Basements and water</h2>
<p>Heavy rain finds its way into a lot of basements in this part of the state. When it does, wet drywall and insulation have to come out quickly, before a small problem turns into a musty, moldy one. Once the space has dried, we rebuild it with new insulation, drywall, trim and paint, and replace the floor if it's ruined. If water is still getting in, we'll tell you before we close up any walls. Clients regularly tell us that once we're finished, they can't see where the damage was. That's the goal every time, whether it's one wall or the whole basement.</p>""",
 "Kankakee": """<h2>What happens on the first call</h2>
<p>When you call, tell us what's going on, what you'd like done and roughly when you need it. If you have photos, mention them; they help Richard understand the job before he makes the drive. He'll set a time to come up, walk the house with you, and give you a quote on the spot. If something he sees changes the picture, like moisture behind a wall or a subfloor that needs work, he'll show you and explain the options. You'll get a straight answer about what it takes, with no pressure and no upsell.</p>""",
}
for _l in LOCATIONS:
    _l["body"] += "\n" + _EXTRA[_l["city"]]


# ------------------------------------------------------------- legal pages ---
# A2P 10DLC / CTIA web-form opt-in. The privacy clause on SMS data is required
# verbatim by carriers — do not reword it.
_PRIV_SMS_CLAUSE = ("All the above categories exclude text messaging originator opt-in data and consent; "
                    "this information will not be shared with any third parties, excluding aggregators and "
                    "providers of the Text Messaging services.")

LEGAL = {
    "/privacy-policy/": {
        "desc": ("How RDI Luxury Interiors collects, uses and protects the information you share through our "
                 "website and estimate forms, including SMS text message consent."),
        "lead": "How we collect, use and protect your information.",
        "body": f"""<p><strong>Effective date:</strong> December 8, 2026</p>
<p>This Privacy Policy explains how RDI Luxury Interiors LLC (“RDI Luxury Interiors,” “we,” “us”) collects, uses and
shares information when you visit rdiluxuryinteriors.com, fill out one of our forms, or call, text or email us.</p>

<h2>Information we collect</h2>
<ul>
<li><strong>Information you give us:</strong> your name, phone number, email address, city, project type, timeline,
and any project details you include in a form, call, text or email.</li>
<li><strong>SMS consent:</strong> whether you opted in to transactional or marketing text messages, and when.</li>
<li><strong>Usage information:</strong> basic technical data such as browser type, pages visited and referring site,
collected through cookies and similar tools (for example, website analytics and advertising pixels).</li>
</ul>

<h2>How we use your information</h2>
<ul>
<li>To respond to your request, schedule visits and prepare estimates.</li>
<li>To communicate with you about your project, including appointment reminders and project updates.</li>
<li>To send marketing or promotional messages, only if you have opted in.</li>
<li>To understand how our website is used and improve it.</li>
<li>To meet legal obligations and protect our rights.</li>
</ul>

<h2>How we share your information</h2>
<p>We do not sell your personal information. We share it only with:</p>
<ul>
<li><strong>Service providers</strong> who help us run the business, such as our customer relationship management
(CRM) software, email delivery, website hosting and analytics providers. They may use it only to provide services
to us.</li>
<li><strong>Legal and safety:</strong> when required by law, or to protect the rights, property or safety of
RDI Luxury Interiors, our customers or others.</li>
<li><strong>Business transfers:</strong> as part of a merger, sale or transfer of our business.</li>
</ul>
<p><strong>{_PRIV_SMS_CLAUSE}</strong></p>
<p>Mobile phone numbers and SMS consent are never shared with, sold or rented to third parties or affiliates for
their marketing or promotional purposes.</p>

<h2>Text messages (SMS)</h2>
<p>If you opt in, we may text you about your request and project, and, if you choose, about promotions. Consent is
optional and is not a condition of purchase. Message frequency varies. Message and data rates may apply. Reply STOP
to cancel at any time, or HELP for help. See our <a href="/sms-terms/">SMS Terms &amp; Conditions</a> for details.</p>

<h2>Cookies</h2>
<p>You can block or delete cookies in your browser settings. Some parts of the site may not work as intended without
them.</p>

<h2>How we protect your information</h2>
<p>We use reasonable administrative and technical safeguards to protect your information. No method of transmission
or storage is completely secure.</p>

<h2>Your choices</h2>
<p>You can ask us to access, correct or delete the personal information we hold about you, or to stop contacting
you, by emailing <a href="mailto:info@rdiluxuryinteriors.com">info@rdiluxuryinteriors.com</a> or calling
<a href="tel:+12175120502">(217) 512-0502</a>.</p>

<h2>Children</h2>
<p>Our website and services are not directed to children under 13, and we do not knowingly collect their
information.</p>

<h2>Changes to this policy</h2>
<p>We may update this policy from time to time. The effective date above shows when it last changed.</p>

<h2>Contact us</h2>
<p>RDI Luxury Interiors LLC · Champaign, IL ·
<a href="mailto:info@rdiluxuryinteriors.com">info@rdiluxuryinteriors.com</a> ·
<a href="tel:+12175120502">(217) 512-0502</a></p>""",
    },
    "/sms-terms/": {
        "desc": ("SMS Terms and Conditions for RDI Luxury Interiors text alerts and promotions: what we send, how "
                 "often, how to get help, and how to opt out by replying STOP."),
        "lead": "RDI Luxury Interiors SMS alerts and promotions.",
        "body": """<p><strong>Effective date:</strong> December 8, 2026</p>

<h2>1. Program name and description</h2>
<p><strong>RDI Luxury Interiors SMS alerts and promotions.</strong> When you opt in on our website forms, RDI Luxury
Interiors LLC may send you text messages. There are two separate, optional programs:</p>
<ul>
<li><strong>Transactional and customer care messages:</strong> replies to your estimate request, appointment
reminders, scheduling and project updates.</li>
<li><strong>Marketing and promotional messages:</strong> offers, seasonal promotions and company news. You receive
these only if you check the marketing opt-in box.</li>
</ul>
<p>Consent to receive text messages is not a condition of purchase.</p>

<h2>2. How to opt out</h2>
<p>You can cancel at any time. Reply <strong>STOP</strong> to any message to cancel. After you send STOP, we will send
one message confirming you have been unsubscribed, and you will receive no further messages unless you opt in
again.</p>

<h2>3. How to get help</h2>
<p>Reply <strong>HELP</strong> to any message for help, or contact customer support at
<a href="mailto:info@rdiluxuryinteriors.com">info@rdiluxuryinteriors.com</a> or
<a href="tel:+12175120502">(217) 512-0502</a>.</p>

<h2>4. Carrier liability</h2>
<p>Carriers are not liable for delayed or undelivered messages.</p>

<h2>5. Rates and frequency</h2>
<p>Message and data rates may apply. Message frequency varies.</p>

<h2>6. Privacy</h2>
<p>We do not share your mobile number or SMS consent with third parties for their marketing purposes. See our
<a href="/privacy-policy/">Privacy Policy</a> for how we handle your information.</p>""",
    },
}
