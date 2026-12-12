"""Generate /industries/ (hub) and /industries/<slug>/ pages from one template.

Adding an industry is a content change: add an entry to INDUSTRIES and rerun
    python3 scripts/build_industries.py
Facts come from PRODUCT.md. Demo lines are fictional businesses with a real
receptionist. No outcome numbers, testimonials or unsourced statistics.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOK = "https://lnlcrm.com/book/sol-reception"
SALES_TEL, SALES_DIGITS = "+16195771002", "(619) 577-1002"

# Each industry: slug, nav label, h1 (one <em> word), sub, gap (title + moments),
# does (what Sol does on these calls), spanish, routes (what goes to a person),
# lines (demo lines), posts (blog slugs).
INDUSTRIES = [
    {
        "slug": "dental", "name": "Dental", "title": "AI Receptionist for Dental Offices",
        "h1": "The new-patient call shouldn't wait for the <em>front desk</em>.",
        "sub": "Sol answers your dental line in English and Spanish, books new-patient and follow-up visits into your calendar, and routes urgent and clinical calls to your team.",
        "gap": ("When dental calls go unanswered", [
            "The front desk is checking a patient in and the second line rings out.",
            "Lunch, staff meetings and the hour before opening.",
            "Evenings and weekends, when a toothache can't wait for Monday.",
        ]),
        "does": [
            ("Books new and returning patients", "Collects name, date of birth, callback number and insurance plan, then puts the visit on your calendar."),
            ("Answers the common questions", "Hours, services, general fee ranges and which plans you accept, from your own facts."),
            ("Handles reminders and reschedules", "Confirms visits by text and helps patients move an appointment instead of no-showing."),
            ("Flags what's urgent", "Pain, swelling, bleeding or a knocked-out tooth goes to a person right away, not onto next week's schedule."),
        ],
        "spanish": "Many dental patients are more comfortable in Spanish, and an English-only voicemail is where those calls end. Sol answers in the caller's language from the first word and switches when they do, on the same line.",
        "routes": ["Diagnosis and treatment questions", "What a patient's plan will pay", "Balances and billing details", "Anything it doesn't know"],
        "lines": [("Pacific Bay Dental", "+16194734427", "(619) 473-4427", "https://dental.solreception.tech")],
        "posts": ["dental-phone-mistakes-costing-new-patients", "dental-after-hours-emergency-calls", "dental-fill-last-minute-cancellations", "dental-do-you-take-my-insurance-calls", "bilingual-ai-receptionist-spanish-speaking-dental-patients"],
    },
    {
        "slug": "med-spa", "name": "Med spa", "title": "AI Receptionist for Med Spas",
        "h1": "Clients call when they're <em>ready</em>. Be ready when they do.",
        "sub": "Sol answers your med spa line in English and Spanish, books consultations and treatments, and sends clinical questions to your licensed staff instead of guessing.",
        "gap": ("When med spa calls go unanswered", [
            "Your team is with a client in the treatment room.",
            "Evenings and weekends, when most people finally have time to call.",
            "Pricing calls stack up while the front desk is checking someone out.",
        ]),
        "does": [
            ("Books consultations", "Captures what the caller is interested in and puts a consultation on your calendar."),
            ("Answers treatment questions in general terms", "What a treatment is, how long it takes and general fee ranges, from your own facts."),
            ("Confirms and reschedules", "Text confirmations and easy reschedules keep the chair filled."),
            ("Reaches back out", "Reactivation outreach brings past clients back for their next visit."),
        ],
        "spanish": "Spanish-speaking clients get the same consultation booking as everyone else, in their language, on the same line. No callback from the one bilingual staff member.",
        "routes": ["Whether a treatment is right for someone", "Medical history and contraindications", "Reactions after a treatment", "Anything it doesn't know"],
        "lines": [("Lumina Aesthetics", "+16193148483", "(619) 314-8483", "https://medspa.solreception.tech")],
        "posts": ["med-spa-signs-losing-clients-missed-calls", "med-spa-after-hours-consultation-requests", "med-spa-pricing-calls-front-desk-busy", "med-spa-phone-mistakes-losing-new-clients", "med-spa-answer-phones-without-receptionist"],
    },
    {
        "slug": "chiropractic", "name": "Chiropractic", "title": "AI Receptionist for Chiropractic Offices",
        "h1": "Keep the schedule moving while your team is <em>with patients</em>.",
        "sub": "Sol answers your chiropractic line in English and Spanish, books evaluations and follow-up visits, and routes injury cases and urgent calls to the right person.",
        "gap": ("When chiropractic calls go unanswered", [
            "Everyone is mid-adjustment and the phone rings out.",
            "After an auto accident, when the patient calls whoever answers first.",
            "Early mornings and evenings, outside front-desk hours.",
        ]),
        "does": [
            ("Books evaluations and follow-ups", "New patients start with an exam on your calendar; returning patients book their next visit."),
            ("Takes injury details", "For auto-accident and work-injury callers, Sol captures the details and passes the case to your coordinator."),
            ("Confirms and reschedules", "Text confirmations and reschedules cut the gaps in a care plan."),
            ("Screens for danger signs", "Red-flag symptoms go to emergency or medical care, never onto the schedule."),
        ],
        "spanish": "Spanish-speaking patients, often the ones calling after an accident, get the full intake in Spanish on the same line, without waiting for a bilingual callback.",
        "routes": ["Diagnosis and whether to adjust", "Legal questions on injury claims", "What a plan will pay", "Anything it doesn't know"],
        "lines": [("Pacific Spine and Injury Chiropractic", "+16196483308", "(619) 648-3308", "https://chiropractic.solreception.tech")],
        "posts": ["chiropractic-front-desk-missed-calls", "chiropractic-auto-accident-patient-calls", "chiropractic-cut-no-shows-fill-schedule", "chiropractic-new-patients-hang-up-before-booking", "chiropractic-front-desk-calls", "chiropractic-new-patients-from-existing-leads"],
    },
    {
        "slug": "dermatology", "name": "Dermatology", "title": "AI Receptionist for Dermatology Practices",
        "h1": "Medical and cosmetic calls, answered on the <em>first ring</em>.",
        "sub": "Sol answers your dermatology line in English and Spanish, books medical and cosmetic visits, and routes urgent and clinical calls to your team.",
        "gap": ("When dermatology calls go unanswered", [
            "A patient worried about a changing spot can't get through.",
            "Cosmetic inquiries arrive after hours and never call back.",
            "Refill and results calls crowd the line during clinic.",
        ]),
        "does": [
            ("Books medical and cosmetic visits", "New and returning patients, on your calendar, with the right visit type."),
            ("Answers the common questions", "Services, hours, general price ranges and how insurance applies to medical versus cosmetic care."),
            ("Logs refill requests", "Takes the details and passes them to clinical staff. Sol never handles a prescription."),
            ("Routes what's urgent", "Concerning symptoms and post-procedure problems go to a person right away."),
        ],
        "spanish": "Spanish-speaking patients can book a skin check or a cosmetic consult in Spanish, on the same line, with no separate number to call.",
        "routes": ["Diagnosis and treatment questions", "Test results", "Prescriptions", "Anything it doesn't know"],
        "lines": [("Vista Dermatology & Skin Institute", "+16199230073", "(619) 923-0073", "https://dermatology.solreception.tech")],
        "posts": ["questions-to-ask-before-hiring-ai-receptionist"],
    },
    {
        "slug": "family-medicine", "name": "Family medicine", "title": "AI Receptionist for Family Medicine Practices",
        "h1": "Sick-visit calls don't wait for the <em>morning</em>.",
        "sub": "Sol answers your practice line in English and Spanish, books physicals, sick visits and follow-ups, and routes urgent and clinical calls to your team.",
        "gap": ("When family medicine calls go unanswered", [
            "The 8am rush, when every parent calls about a sick child at once.",
            "Lunch and the end of the day.",
            "Evenings, when a refill request sits until tomorrow.",
        ]),
        "does": [
            ("Books the visit", "Physicals, sick visits, follow-ups, well-child checks and vaccines, on your calendar."),
            ("Logs refill requests", "Takes the medication and pharmacy and passes it to clinical staff, with a clear timeline for the caller."),
            ("Confirms and reschedules", "Text confirmations and reschedules keep the day full."),
            ("Routes what's urgent", "Emergencies get 911 guidance first; urgent symptoms go to a person, not onto the schedule."),
        ],
        "spanish": "Families who are more comfortable in Spanish can book, reschedule and ask questions in Spanish on the same line. Sol follows the caller's language and switches when they do.",
        "routes": ["Medical advice and symptoms", "Test results", "Prescriptions", "Anything it doesn't know"],
        "lines": [("Camino Family Medicine", "+16195671450", "(619) 567-1450", "https://family.solreception.tech")],
        "posts": ["questions-to-ask-before-hiring-ai-receptionist"],
    },
    {
        "slug": "home-services", "name": "Home services", "title": "AI Receptionist for HVAC, Plumbing, Electrical and Roofing",
        "h1": "The service call goes to whoever <em>answers first</em>.",
        "sub": "Sol answers your line day and night in English and Spanish, captures the job, books routine service and texts your on-call tech when it's urgent. For HVAC, plumbing, electrical and roofing.",
        "gap": ("When home-service calls go unanswered", [
            "You're on a roof, under a sink or in an attic.",
            "Nights and weekends, when the heat goes out or a pipe bursts.",
            "Storm days, when every line rings at once.",
        ]),
        "does": [
            ("Captures the job", "Name, address, what's wrong and how urgent it is, before the caller hangs up."),
            ("Books routine service", "Tune-ups, estimates and repairs go straight onto your calendar."),
            ("Texts the on-call tech", "Emergencies route to a person right away instead of waiting in voicemail."),
            ("Brings customers back", "Seasonal reminders and reactivation outreach to past customers."),
        ],
        "spanish": "Homeowners who call in Spanish get the same intake and the same booking, on the same line. Dispatch still gets the details in English.",
        "routes": ["Exact quotes and diagnosis", "Safety calls like gas leaks (911 first)", "Billing disputes", "Anything it doesn't know"],
        "lines": [
            ("Costa Comfort Heating & Air (HVAC)", "+16196782521", "(619) 678-2521", "https://hvac.solreception.tech"),
            ("BlueLine Plumbing", "+16193402012", "(619) 340-2012", "https://plumbing.solreception.tech"),
        ],
        "posts": ["hvac-lose-jobs-answer-first", "plumbers-missed-calls-water-damage-clock", "electricians-missed-after-hours-calls", "roofing-storm-call-surge-missed-leads", "hvac-spanish-speaking-callers", "plumbing-ai-receptionist-vs-answering-service"],
    },
    {
        "slug": "real-estate", "name": "Real estate", "title": "AI Receptionist for Real Estate Teams",
        "h1": "A new buyer lead shouldn't wait for a <em>callback</em>.",
        "sub": "Sol answers your line in English and Spanish, captures buyer and seller details, books showings and consultations, and alerts you when a lead needs you now.",
        "gap": ("When real estate calls go unanswered", [
            "You're in the middle of a showing.",
            "Sign calls and listing inquiries after 6pm.",
            "Weekends, when buyers are out looking.",
        ]),
        "does": [
            ("Qualifies the lead", "Buying or selling, timeline, budget and area, captured while the caller is still interested."),
            ("Books the next step", "Showings and consultations go straight onto your calendar."),
            ("Alerts you", "A text with the lead's details when someone needs a person right away."),
            ("Follows up", "Reactivation outreach to past clients and cold leads."),
        ],
        "spanish": "Spanish-speaking buyers and sellers get a full conversation in Spanish on the same line, not a voicemail and a hope.",
        "routes": ["Pricing advice and offers", "Contract and legal questions", "Anything it doesn't know"],
        "lines": [("Coastline Realty Group", "+16199754798", "(619) 975-4798", "https://realestate.solreception.tech")],
        "posts": ["real-estate-missed-calls-during-showings", "real-estate-after-hours-buyer-calls", "real-estate-lead-sources-lost-to-missed-calls", "signs-losing-real-estate-leads-slow-phone-response", "real-estate-spanish-speaking-buyer-seller-calls"],
    },
    {
        "slug": "law", "name": "Law", "title": "AI Receptionist for Law Firms",
        "h1": "The injured caller hires whoever <em>picks up</em>.",
        "sub": "Sol answers your firm's line in English and Spanish, takes new-case intake, books consultations and routes urgent matters to your team. No legal advice, ever.",
        "gap": ("When law firm calls go unanswered", [
            "Attorneys are in court and staff are on other calls.",
            "Nights and weekends, right after an accident.",
            "Intake calls that need more time than the front desk has.",
        ]),
        "does": [
            ("Takes new-case intake", "What happened, when, the injuries and the parties involved."),
            ("Books consultations", "Puts the consultation on your calendar and confirms it by text."),
            ("Handles existing-client calls", "Verifies identity, then takes a detailed message or transfers. It never discusses case details."),
            ("Routes time-critical matters", "Urgent situations go to a person right away."),
        ],
        "spanish": "Spanish-speaking callers can explain what happened in their own language and book a consultation on the same line.",
        "routes": ["Legal advice of any kind", "Case value or outcome predictions", "Case details for existing clients", "Anything it doesn't know"],
        "lines": [("Alvarado Injury Law", "+16193046026", "(619) 304-6026", "https://law.solreception.tech")],
        "posts": ["ai-receptionist-law-firms"],
    },
    {
        "slug": "salon", "name": "Salon", "title": "AI Receptionist for Salons",
        "h1": "Book the appointment while you're <em>behind the chair</em>.",
        "sub": "Sol answers your salon line in English and Spanish, books, moves and cancels appointments, and takes notes for your stylists.",
        "gap": ("When salon calls go unanswered", [
            "Everyone is mid-color or mid-cut.",
            "Evenings, when clients plan their week.",
            "Busy Saturdays, when the phone and the front door compete.",
        ]),
        "does": [
            ("Books, moves and cancels", "Appointments go onto your calendar with the right service and stylist."),
            ("Answers the common questions", "Services, timing and starting-at prices, from your own facts."),
            ("Takes notes for stylists", "Requests and details reach the right person before the visit."),
            ("Confirms visits", "Text confirmations and reminders cut no-shows."),
        ],
        "spanish": "Clients who prefer Spanish can book and ask questions in Spanish on the same line, without waiting for the bilingual stylist to be free.",
        "routes": ["Which service is right for someone's hair or skin", "Reactions after a service", "Exact quotes", "Anything it doesn't know"],
        "lines": [("Marea Salon SoCal", "+16197623642", "(619) 762-3642", "https://salon.solreception.tech")],
        "posts": ["salon-phone-problems-costing-bookings"],
    },
    {
        "slug": "veterinary", "name": "Veterinary", "title": "AI Receptionist for Veterinary Clinics",
        "h1": "Every pet owner's call, answered <em>calmly</em>.",
        "sub": "Sol answers your clinic line in English and Spanish, books wellness and sick visits, and routes emergencies to your on-call team right away.",
        "gap": ("When veterinary calls go unanswered", [
            "The team is in exam rooms and surgery.",
            "Evenings and weekends, when an owner is worried.",
            "Busy mornings, when refill and records calls pile up.",
        ]),
        "does": [
            ("Books the visit", "Wellness, sick visits and follow-ups, on your calendar."),
            ("Routes emergencies first", "Urgent signs go to your on-call team right away, never onto the schedule."),
            ("Takes refill and records requests", "Logs the details for your team after checking who's calling."),
            ("Confirms and reminds", "Text confirmations and reminders for upcoming visits."),
        ],
        "spanish": "Owners who are more comfortable in Spanish get the full call in Spanish on the same line, including the urgent ones.",
        "routes": ["Medical advice and dosing", "Approving refills", "Account details before the caller is verified", "Anything it doesn't know"],
        "lines": [("Dos Robles Veterinary Hospital", "+16193499210", "(619) 349-9210", "https://vet.solreception.tech")],
        "posts": ["questions-to-ask-before-hiring-ai-receptionist"],
    },
]


def blog_title(slug: str) -> str:
    t = (ROOT / "blog" / f"{slug}.html").read_text(encoding="utf-8")
    m = re.search(r"<title>([^<]*)</title>", t)
    title = html.unescape(m.group(1)) if m else slug
    return re.sub(r"\s*[·|]\s*Sol Reception\s*$", "", title).strip()


def nav(up: str, current: str) -> str:
    cur = lambda k: ' aria-current="page"' if k == current else ""
    return f'''  <header class="site">
    <a class="brand" href="{up}index.html" aria-label="Sol Reception home"><img src="{up}SolReception-Logo-Pack 2/svg/horizontal_oncream_tight.svg" alt="Sol Reception"></a>
    <div class="actions">
      <details class="nav-dd">
        <summary>Features</summary>
        <div class="dd-menu">
          <a href="{up}features/receptionist/">24/7 receptionist</a>
          <a href="{up}features/scheduling/">Scheduling &amp; reminders</a>
          <a href="{up}features/communication/">Communication &amp; reactivation</a>
          <a href="{up}features/insurance/">Insurance verification (add-on)</a>
          <a class="dd-only dd-sep" href="{up}industries/"{cur("industries")}>Industries</a>
          <a class="dd-only" href="{up}pricing/">Pricing</a>
          <a class="dd-only" href="{up}faq/">FAQ</a>
          <a class="dd-only" href="{up}sol-missed-call-calculator.html">Calculator</a>
          <a class="dd-only" href="{up}blog/">Blog</a>
        </div>
      </details>
      <a class="link" href="{up}industries/"{cur("industries")}>Industries</a>
      <a class="link" href="{up}pricing/">Pricing</a>
      <a class="link" href="{up}faq/">FAQ</a>
      <a class="link" href="{up}sol-missed-call-calculator.html">Calculator</a>
      <a class="link" href="{up}blog/">Blog</a>
      <a class="call-sol" href="tel:+16195771002" aria-label="Call Sol, our AI sales line, at (619) 577-1002"><span class="cs-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg></span><span class="cs-text"><span class="cs-label">Questions? Ask Sol</span><span class="cs-num">(619) 577-1002</span></span></a>
      <a class="btn btn-sm btn-clay" href="{BOOK}">Book a demo call</a>
    </div>
  </header>'''


def footer(up: str) -> str:
    return f'''  <a class="call-sol-bar" href="tel:+16195771002" aria-label="Call Sol, our AI sales line, at (619) 577-1002"><span class="cs-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg></span><span>Call Sol<small>Questions? Ask our AI</small></span></a>
  <footer class="site">
    <p>&copy; 2026 Sol Reception (LNL AI Agency)</p>
    <p class="foot-links"><a href="{up}index.html">Home</a> &middot; <a href="{up}industries/">Industries</a> &middot; <a href="{up}pricing/">Pricing</a> &middot; <a href="{up}faq/">FAQ</a> &middot; <a href="{up}blog/">Blog</a> &middot; <a href="{up}sol-missed-call-calculator.html">Missed-call calculator</a> &middot; <a href="{up}privacy.html">Privacy Policy</a> &middot; <a href="{up}terms.html">Terms of Service</a></p>
  </footer>

  <script type="module" src="{up}features/nav.js"></script>

  <div id="sol-agent-root" style="position: fixed; bottom: 20px; right: 20px; z-index: 9999;"></div>
  <script type="module" src="/src/main.tsx"></script>

</body>
</html>
'''


def head(up: str, title: str, desc: str, path: str) -> str:
    e = html.escape
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="https://www.solreception.com/{path}">
  <link rel="icon" href="{up}sol-favicon.svg">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Sol Reception">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:url" content="https://www.solreception.com/{path}">
  <meta name="twitter:card" content="summary">
  <link rel="stylesheet" href="{up}features/feature-pages.css">
  <link rel="stylesheet" href="{up}call-sol.css">
</head>
<body>

'''


def demo_lines(lines, up: str) -> str:
    rows = "\n".join(
        f'''          <li class="demo-line">
            <span class="dl-name"><span class="lamp" aria-hidden="true"></span>{html.escape(n)}</span>
            <a class="dl-num" href="tel:{tel}">{digits}</a>
            <a class="dl-site" href="{site}">See the demo site</a>
          </li>''' for n, tel, digits, site in lines)
    return f'''        <ul class="demo-lines">
{rows}
        </ul>'''


def industry_page(ind: dict) -> str:
    up = "../../"
    e = html.escape
    plain_h1 = re.sub(r"<[^>]+>", "", ind["h1"])
    first = ind["lines"][0]
    gap_title, moments = ind["gap"]
    does = "\n".join(f'          <li><h3>{e(t)}</h3><p>{e(d)}</p></li>' for t, d in ind["does"])
    moments_html = "\n".join(f"          <li>{e(m)}</li>" for m in moments)
    routes = "\n".join(f"            <li>{e(r)}</li>" for r in ind["routes"])
    posts = [p for p in ind["posts"] if (ROOT / "blog" / f"{p}.html").exists()]
    posts_html = ""
    if posts:
        cards = "\n".join(
            f'''          <a class="more-card" href="{up}blog/{p}.html"><h3>{e(blog_title(p))}</h3><span class="go">Read article &rarr;</span></a>'''
            for p in posts[:6])
        posts_html = f'''
    <section class="band" aria-labelledby="reading-title">
      <div class="band-inner">
        <h2 id="reading-title">Related <em>reading</em></h2>
        <div class="more-grid">
{cards}
        </div>
      </div>
    </section>
'''
    line_word = "lines" if len(ind["lines"]) > 1 else "line"
    return head(up, f'{ind["title"]} | Sol Reception', f'{ind["sub"]}', f'industries/{ind["slug"]}/') + nav(up, "industries") + f'''

  <main>
    <section class="phero">
      <div class="inner">
        <p class="crumb"><a href="../">Industries</a> / {e(ind["name"])}</p>
        <h1>{ind["h1"]}</h1>
        <p class="sub">{e(ind["sub"])}</p>
        <div class="hero-ctas">
          <a class="btn btn-sun" href="{BOOK}">Book a demo call</a>
          <a class="btn btn-ghost" href="tel:{first[1]}">Call the demo: {first[2]}</a>
        </div>
      </div>
    </section>

    <section class="band ink-band" aria-labelledby="gap-title">
      <div class="band-inner split">
        <h2 id="gap-title">{e(gap_title)}</h2>
        <ul class="moments">
{moments_html}
        </ul>
      </div>
    </section>

    <section class="band" aria-labelledby="does-title">
      <div class="band-inner">
        <h2 id="does-title">What Sol does on these <em>calls</em></h2>
        <ul class="does">
{does}
        </ul>
      </div>
    </section>

    <section class="band soft-band" aria-labelledby="es-title">
      <div class="band-inner included">
        <div>
          <h2 id="es-title">English and <em>español</em>, same line</h2>
          <p class="lede flush">{e(ind["spanish"])}</p>
        </div>
        <div class="terms">
          <h3>What Sol hands to your team</h3>
          <p>Sol works alongside your staff, not instead of them. These calls go to a person:</p>
          <ul class="routes">
{routes}
          </ul>
        </div>
      </div>
    </section>

    <section class="band sand-band" aria-labelledby="demo-title">
      <div class="band-inner">
        <h2 id="demo-title">Hear it on the demo <em>{line_word}</em></h2>
        <p class="lede">A fictional business with a real receptionist. Call any time and try it in English or Spanish.</p>
{demo_lines(ind["lines"], up)}
      </div>
    </section>
{posts_html}
    <section class="cta-band">
      <div class="inner">
        <h2>See Sol on your <em>own</em> line</h2>
        <p>Book a demo call and we'll set Sol up around your calendar, your services and your hours. Plans start at $299 per location per month.</p>
        <div class="cta-row">
          <a class="btn-dark" href="{BOOK}">Book a demo call</a>
          <a class="btn-outline" href="{up}pricing/">See pricing</a>
        </div>
      </div>
    </section>
  </main>

''' + footer(up)


def hub_page() -> str:
    up = "../"
    e = html.escape
    rows = []
    for ind in INDUSTRIES:
        n, tel, digits, _ = ind["lines"][0]
        rows.append(f'''          <li class="ind-row">
            <a class="ind-name" href="{ind["slug"]}/"><span class="lamp" aria-hidden="true"></span>{e(ind["name"])}</a>
            <span class="ind-biz">{e(" and ".join(l[0] for l in ind["lines"]))}</span>
            <a class="dl-num" href="tel:{tel}">{digits}</a>
          </li>''')
        if len(ind["lines"]) > 1:
            for n2, tel2, digits2, _ in ind["lines"][1:]:
                rows[-1] = rows[-1].replace('</li>', f'  <a class="dl-num dl-extra" href="tel:{tel2}">{digits2}</a>\n          </li>')
    return head(up, "AI Receptionist by Industry | Sol Reception",
                "Sol answers calls in English and Spanish for dental, med spa, chiropractic, dermatology, family medicine, home services, real estate, law, salons and vets. Call a demo line for your industry.",
                "industries/") + nav(up, "industries") + f'''

  <main>
    <section class="phero">
      <div class="inner">
        <h1>Call a demo line. Hear your business <em>answered</em>.</h1>
        <p class="sub">Each line is a fictional business with a real receptionist. Pick your industry, call it, and try it in English or Spanish.</p>
        <div class="hero-ctas">
          <a class="btn btn-sun" href="{BOOK}">Book a demo call</a>
          <a class="btn btn-ghost" href="tel:{SALES_TEL}">Questions? {SALES_DIGITS}</a>
        </div>
      </div>
    </section>

    <section class="band sand-band" aria-labelledby="list-title">
      <div class="band-inner">
        <h2 id="list-title" class="sr-only">Industries and demo lines</h2>
        <ul class="ind-table">
          <li class="ind-head" aria-hidden="true"><span>Industry</span><span>Demo business</span><span>Demo line</span></li>
{chr(10).join(rows)}
        </ul>
      </div>
    </section>

    <section class="cta-band">
      <div class="inner">
        <h2>Don't see your <em>industry</em>?</h2>
        <p>Sol answers for any business where a missed call is a missed customer. Book a demo call and tell us how your calls work.</p>
        <div class="cta-row">
          <a class="btn-dark" href="{BOOK}">Book a demo call</a>
          <a class="btn-outline" href="tel:{SALES_TEL}">Questions? {SALES_DIGITS}</a>
        </div>
      </div>
    </section>
  </main>

''' + footer(up)


def main() -> None:
    out = ROOT / "industries"
    out.mkdir(exist_ok=True)
    pages = {out / "index.html": hub_page()}
    for ind in INDUSTRIES:
        pages[out / ind["slug"] / "index.html"] = industry_page(ind)
    for path, body in pages.items():
        assert "—" not in body and "–" not in body, f"dash in {path}"
        path.parent.mkdir(exist_ok=True)
        path.write_text(body, encoding="utf-8")
        print("wrote", path.relative_to(ROOT))


if __name__ == "__main__":
    main()
