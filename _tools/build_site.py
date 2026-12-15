"""Build the single /services/ page (all 12 services as sections), redirects for old per-service URLs,

Run from the repository root:  python _tools/build_site.py
Safe to run again: generated pages are rewritten, existing pages are patched idempotently.
"""
import html
import json
import os
import re
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(__file__))
from services_data import CATEGORIES, SERVICES, INDUSTRY_SERVICES  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://carerouteautomation.io"
TODAY = date.today().isoformat()
BY_SLUG = {s["slug"]: s for s in SERVICES}
CAT = {c[0]: c for c in CATEGORIES}
WA = "https://wa.me/919889867096?text=Hi%20CareRoute%2C%20I%27d%20like%20a%20free%20automation%20audit"
AUDIT = "/contact.html#enquiry"

e = html.escape


def surl(slug):
    """All services live on one page; each has its own section."""
    return f"/services/#{slug}"


def read(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return f.read()


def write(p, s):
    full = os.path.join(ROOT, p)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)


# ---------------------------------------------------------------- shared chrome


CHROME_CSS = """/* cr-chrome:start */
.bar{position:relative}
.nav-main{margin-left:auto;display:flex;align-items:center;gap:2px;flex-wrap:wrap}
.nav-main>a,.dd>a{color:var(--muted);font-weight:600;font-size:.92rem;padding:8px 11px;border-radius:8px;display:inline-flex;align-items:center}
.nav-main>a:hover,.nav-main>a[aria-current],.dd>a:hover,.dd>a[aria-current]{color:var(--fg);background:rgba(15,181,166,.14)}
.nav-main .nav-cta{background:var(--teal);color:#042d2a;margin-left:8px;border-radius:999px;padding:8px 16px}
.nav-main .nav-cta:hover{background:#14c7b7;color:#042d2a}
.dd{position:relative;display:flex;align-items:center}
.dd-t{background:none;border:0;color:var(--muted);cursor:pointer;padding:8px 6px 8px 0;margin-left:-6px;font:inherit;line-height:1}
.dd-t svg{width:12px;height:12px;transition:transform .2s}
.dd.open .dd-t svg{transform:rotate(180deg)}
.dd-menu{display:none;position:absolute;top:100%;left:50%;transform:translateX(-50%);width:min(620px,94vw);background:#0E2747;border:1px solid var(--line);border-radius:16px;padding:14px;grid-template-columns:1fr 1fr;gap:2px 10px;box-shadow:0 22px 48px rgba(0,0,0,.4);z-index:20}
.dd-menu::before{content:"";position:absolute;left:0;right:0;top:-10px;height:10px}
.dd:hover .dd-menu,.dd:focus-within .dd-menu,.dd.open .dd-menu{display:grid}
.dd-menu a{color:var(--fg);font-size:.9rem;font-weight:500;padding:8px 10px;border-radius:8px;display:block}
.dd-menu a:hover{background:rgba(15,181,166,.14);color:var(--fg)}
.dd-menu .all{grid-column:1/-1;border-top:1px solid var(--line);margin-top:6px;padding-top:12px;color:var(--teal);font-weight:700}
.crumbs{font-size:.86rem;color:var(--muted);margin:0 0 18px}
.crumbs ol{list-style:none;padding:0;margin:0;display:flex;flex-wrap:wrap;gap:6px}
.crumbs li+li::before{content:"\\203A";margin-right:6px;color:var(--muted)}
.crumbs a{color:var(--muted)}
.crumbs a:hover{color:var(--fg)}
.crumbs [aria-current]{color:var(--fg)}
.foot-grid{display:grid;grid-template-columns:1.3fr 1.6fr 1fr 1.2fr;gap:26px;margin-bottom:22px}
.foot-grid h4{color:var(--fg);font:700 .95rem/1.2 'Plus Jakarta Sans',sans-serif;margin:0 0 12px}
.foot-grid ul{list-style:none;padding:0;margin:0}
.foot-grid li{margin:0 0 8px;font-size:.88rem;overflow-wrap:anywhere}
.foot-grid a:hover{color:var(--fg)}
.foot-bottom{border-top:1px solid var(--line);padding-top:18px;display:flex;flex-wrap:wrap;gap:8px 24px;justify-content:space-between;font-size:.82rem}
.svc-links{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 0;padding:0;list-style:none}
.svc-links a{display:inline-block;border:1px solid var(--line);border-radius:999px;padding:5px 12px;font-size:.84rem;color:var(--fg)}
.svc-links a:hover{border-color:var(--teal);color:var(--teal)}
@media(max-width:820px){.foot-grid{grid-template-columns:1fr 1fr}}
@media(max-width:760px){header{position:static}.bar{flex-wrap:wrap;height:auto;padding:12px 0}.nav-main{width:100%;margin:0}.dd{position:static;flex-wrap:wrap}.dd:hover .dd-menu,.dd:focus-within .dd-menu{display:none}.dd.open .dd-menu{display:grid;position:static;transform:none;width:100%;grid-template-columns:1fr;margin:6px 0}.nav-main .nav-cta{margin-left:0}}
@media(max-width:520px){.foot-grid{grid-template-columns:1fr}}
/* cr-chrome:end */"""

PAGE_CSS = """/* cr-svc:start */
.wrap{max-width:1040px}
.hero-cta{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 8px}
.cat{display:inline-block;color:var(--teal);font-weight:700;font-size:.75rem;letter-spacing:.12em;text-transform:uppercase;margin:0 0 8px}
.feat{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:14px;margin:20px 0}
.feat div{border:1px solid var(--line);border-radius:14px;padding:18px 18px 18px 48px;position:relative;background:rgba(255,255,255,.03)}
.feat div::before{content:"";position:absolute;left:18px;top:21px;width:16px;height:16px;border-radius:50%;background:var(--teal) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23042d2a' stroke-width='3.5' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M5 12.5l4.5 4.5L19 7.5'/%3E%3C/svg%3E") center/11px no-repeat}
.feat h3{margin:0 0 4px;font:700 1rem/1.3 'Plus Jakarta Sans',sans-serif}
.feat p{margin:0;color:var(--muted);font-size:.94rem}
.steps{list-style:none;padding:0;margin:20px 0;display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px;counter-reset:s}
.steps li{border:1px solid var(--line);border-radius:14px;padding:18px;background:rgba(255,255,255,.03);counter-increment:s}
.steps li::before{content:"STEP " counter(s);display:block;color:var(--teal);font-weight:800;font-size:.72rem;letter-spacing:.14em;margin-bottom:6px}
.steps h3{margin:0 0 4px;font:700 1rem/1.3 'Plus Jakarta Sans',sans-serif}
.steps p{margin:0;color:var(--muted);font-size:.94rem}
.chips{display:flex;flex-wrap:wrap;gap:8px;list-style:none;padding:0;margin:14px 0}
.chips li,.chips a{border:1px solid var(--line);border-radius:999px;padding:6px 14px;font-size:.88rem;color:var(--fg);background:rgba(255,255,255,.03)}
.chips a:hover{border-color:var(--teal);color:var(--teal)}
.two{display:grid;grid-template-columns:1fr 1fr;gap:28px}
.note{border-left:3px solid var(--teal);background:rgba(15,181,166,.08);border-radius:0 12px 12px 0;padding:16px 18px;color:var(--muted);margin:16px 0}
.note b{color:var(--fg)}
a.card{display:block;color:var(--fg);transition:border-color .2s,transform .2s}
a.card:hover{border-color:var(--teal);transform:translateY(-2px)}
a.card .more{display:inline-block;margin-top:10px;color:var(--teal);font-weight:700;font-size:.9rem}
.band{margin:48px 0 0;border:1px solid var(--line);border-radius:20px;padding:30px;background:linear-gradient(135deg,rgba(15,181,166,.16),rgba(255,255,255,.03))}
.band h2{margin:0 0 8px}
.band p{color:var(--muted);margin:0 0 16px;max-width:620px}
.group{margin-top:34px}
.group>p{color:var(--muted);margin:-4px 0 0}
@media(max-width:760px){.two{grid-template-columns:1fr}}
.jump{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:18px;margin:34px 0 10px;padding:22px;border:1px solid var(--line);border-radius:18px;background:rgba(255,255,255,.03)}
.jump-cat{display:block;color:var(--fg);font:700 .95rem/1.3 'Plus Jakarta Sans',sans-serif;margin-bottom:8px}
.jump ul{list-style:none;margin:0;padding:0}
.jump li{margin:0 0 6px;font-size:.88rem}
.jump li a{color:var(--muted)}
.jump li a:hover,.jump-cat:hover{color:var(--teal)}
.group{margin-top:56px;scroll-margin-top:84px}
.group-head h2{margin:0 0 6px;font-size:1.8rem}
.group-head p{color:var(--muted);margin:0;max-width:640px}
.group-head .eyebrow{margin-bottom:6px}
.svc-sec{margin:22px 0;padding:28px;border:1px solid var(--line);border-radius:20px;background:rgba(255,255,255,.035);scroll-margin-top:84px}
.svc-sec:target{border-color:var(--teal);box-shadow:0 0 0 3px rgba(15,181,166,.18)}
.svc-top h3{font:800 1.45rem/1.2 'Plus Jakarta Sans',sans-serif;margin:0 0 8px}
.svc-lead{color:var(--fg);opacity:.9;font-size:1.05rem;margin:0 0 6px;max-width:760px}
.svc-sec h4{font:700 .8rem/1.2 'Plus Jakarta Sans',sans-serif;letter-spacing:.12em;text-transform:uppercase;color:var(--teal);margin:22px 0 8px}
.svc-sec p{color:var(--muted);margin:0 0 10px}
.checks{list-style:none;padding:0;margin:0}
.checks li{position:relative;padding:0 0 0 28px;margin:0 0 11px;color:var(--muted);font-size:.95rem}
.checks li b{color:var(--fg);font-weight:600}
.checks li::before{content:"";position:absolute;left:0;top:4px;width:16px;height:16px;border-radius:50%;background:var(--teal) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23042d2a' stroke-width='3.5' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M5 12.5l4.5 4.5L19 7.5'/%3E%3C/svg%3E") center/11px no-repeat}
.svc-faq{margin:18px 0 0;border-top:1px solid var(--line);padding-top:12px}
.svc-faq summary{cursor:pointer;color:var(--fg);font-weight:600;list-style:none}
.svc-faq summary::before{content:"+";display:inline-block;width:20px;color:var(--teal);font-weight:800}
.svc-faq[open] summary::before{content:"\2212"}
.svc-faq .q{padding:12px 0 0;border:0}
.svc-faq h4{text-transform:none;letter-spacing:0;color:var(--fg);font-size:1rem;margin:6px 0 4px}
.svc-foot{display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px 18px;margin:16px 0 0!important;font-size:.9rem}
.mini-cta{font-weight:700}
.svc-sec .chips li{font-size:.82rem;padding:4px 11px}
/* cr-svc:end */"""

CHEVRON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>'
LOGO = '<svg width="34" height="34" viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" rx="11" fill="#12305a"/><path d="M6 23h7l3-8 4.5 14 3-9H34" fill="none" stroke="#0FB5A6" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/><circle cx="34" cy="20" r="2.6" fill="#F2FBFA"/></svg>'

NAV_JS = """<script>/* cr-nav */document.querySelectorAll('.dd-t').forEach(function(b){b.addEventListener('click',function(){var d=b.closest('.dd');var o=d.classList.toggle('open');b.setAttribute('aria-expanded',o)})});document.addEventListener('keydown',function(ev){if(ev.key==='Escape'){document.querySelectorAll('.dd.open').forEach(function(d){d.classList.remove('open');d.querySelector('.dd-t').setAttribute('aria-expanded','false')})}});</script>"""


def header(active=""):
    def cur(k):
        return ' aria-current="page"' if k == active else ""
    return (
        '<header><div class="wrap"><div class="bar">\n'
        f'<a class="brand" href="/">{LOGO}<div>Care<span>Route</span> Automation</div></a>\n'
        '<nav class="nav-main" aria-label="Main">'
        f'<a href="/"{cur("home")}>Home</a>'
        f'<a href="/services/"{cur("services")}>Services</a>'
        f'<a href="/industries.html"{cur("industries")}>Industries</a>'
        f'<a href="/about.html"{cur("about")}>About</a>'
        f'<a href="/faq.html"{cur("faq")}>FAQ</a>'
        f'<a href="/contact.html"{cur("contact")}>Contact</a>'
        f'<a class="nav-cta" href="{AUDIT}">Free audit</a>'
        '</nav>\n</div></div></header>'
    )


def footer():
    svc = "".join(f'<li><a href="/services/#{k}">{e(n)}</a></li>' for k, n, _ in CATEGORIES)
    return (
        '<footer><div class="wrap">\n<div class="foot-grid">\n'
        '<div><div class="brand" style="color:var(--fg)">Care<span style="color:var(--teal)">Route</span> Automation</div>'
        '<p>AI &amp; workflow automation for clinics, hospitals, labs, pharmacies, telehealth and billing teams. Automate the admin. Elevate the care.</p>'
        '<p>Mohali, Punjab, India &middot; Serving clients worldwide.</p></div>\n'
        f'<div><h4><a href="/services/" style="color:var(--fg)">Services</a></h4><ul>{svc}</ul></div>\n'
        '<div><h4>Company</h4><ul><li><a href="/">Home</a></li><li><a href="/services/">All services</a></li>'
        '<li><a href="/industries.html">Industries</a></li><li><a href="/about.html">About</a></li><li><a href="/faq.html">FAQ</a></li>'
        '<li><a href="/contact.html">Contact</a></li><li><a href="/contact.html#enquiry">Free automation audit</a></li>'
        '<li><a href="/app/">Android app</a></li><li><a href="/privacy.html">Privacy policy</a></li></ul></div>\n'
        '<div><h4>Contact</h4><ul><li><a href="mailto:carerouteautomation@gmail.com">carerouteautomation@gmail.com</a></li>'
        '<li><a href="https://wa.me/919889867096">WhatsApp +91 98898 67096</a></li>'
        '<li><a href="https://www.linkedin.com/company/carerouteautomation" rel="noopener">LinkedIn</a></li>'
        '<li>Mohali, Chandigarh, India</li></ul></div>\n'
        '</div>\n<div class="foot-bottom"><span>&copy; 2026 CareRoute Automation &middot; carerouteautomation.io</span>'
        '<span>HIPAA-aware and GDPR-aware workflow design, not a certification. We provide automation services, not medical advice.</span></div>\n'
        '</div></footer>'
    )


def crumbs(items):
    """items: list of (name, path or None for current)."""
    lis = []
    for name, path in items:
        if path:
            lis.append(f'<li><a href="{path}">{e(name)}</a></li>')
        else:
            lis.append(f'<li><span aria-current="page">{e(name)}</span></li>')
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{"".join(lis)}</ol></nav>'


def crumbs_ld(items):
    out = []
    for i, (name, path) in enumerate(items, 1):
        out.append({"@type": "ListItem", "position": i, "name": name, "item": SITE + path})
    return {"@type": "BreadcrumbList", "itemListElement": out}


ORG_REF = {"@type": "Organization", "@id": SITE + "/#org", "name": "CareRoute Automation", "url": SITE + "/",
           "logo": SITE + "/brand-logo.png", "email": "carerouteautomation@gmail.com", "telephone": "+91-9889867096",
           "address": {"@type": "PostalAddress", "addressLocality": "Mohali", "addressRegion": "Punjab", "addressCountry": "IN"},
           "sameAs": ["https://www.linkedin.com/company/carerouteautomation"]}
WEBSITE_REF = {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "CareRoute Automation",
               "publisher": {"@id": SITE + "/#org"}}


def ld(graph):
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False) + "</script>"


def base_css():
    src = read("about.html")
    m = re.search(r"<style>(.*?)</style>", src, re.S)
    css = m.group(1)
    css = re.sub(r"/\* cr-chrome:start \*/.*?/\* cr-chrome:end \*/", "", css, flags=re.S).strip()
    return css


def head(title, desc, path, extra_ld):
    url = SITE + path
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="CareRoute Automation">
<meta property="og:image" content="{SITE}/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{SITE}/og-image.png">
<link rel="icon" href="/favicon.ico" sizes="16x16 32x32 48x48">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48x48.png">
<link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png">
<link rel="icon" type="image/png" sizes="192x192" href="/favicon-192x192.png">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#0B1F3A">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap">
{extra_ld}
<style>
{BASE}
{CHROME_CSS}
{PAGE_CSS}
</style>
</head>
<body>
"""


METRICOOL = """<!-- Metricool web analytics -->
<script>function loadScript(a){var b=document.getElementsByTagName("head")[0],c=document.createElement("script");c.type="text/javascript",c.src="https://tracker.metricool.com/resources/be.js",c.onreadystatechange=a,c.onload=a,b.appendChild(c)}loadScript(function(){beTracker.t({hash:"8a5a94fdbbbb12a15370eca55c73bb"})});</script>"""


def tail():
    return f"{footer()}\n{NAV_JS}\n{METRICOOL}\n</body>\n</html>\n"


def cta_row(label="Book your free automation audit"):
    return (f'<div class="hero-cta"><a class="cta" href="{AUDIT}">{label}</a> '
            f'<a class="cta ghost" href="{WA}">Chat on WhatsApp</a></div>')


def band(h, p):
    return (f'<section class="band"><h2>{h}</h2><p>{p}</p>{cta_row()}</section>')


PRIVACY_NOTE = ('<div class="note"><b>Privacy-first by design.</b> Every workflow collects only the data it needs, uses encrypted connections, '
                'limits access by role and keeps a log of automated actions. We design workflows to be HIPAA-aware and GDPR-aware; '
                'this is our approach, not a certification. We sign NDAs, and Business Associate Agreements where your regulations require them. '
                'Clinical decisions always stay with clinicians. <a href="/privacy.html">Read our privacy policy</a>.</div>')


# ---------------------------------------------------------------- old per-service URLs -> sections of /services/
def service_redirect(s):
    target = surl(s["slug"])
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>{e(s["name"])} | CareRoute Automation</title>
<link rel="canonical" href="{SITE}/services/">
<meta name="robots" content="noindex, follow">
<meta http-equiv="refresh" content="0; url={target}">
<script>location.replace('{target}')</script>
</head><body><p>This service is now described on our <a href="{target}">services page</a>.</p></body></html>
"""


# ---------------------------------------------------------------- the single services page
def service_section(s):
    cat = CAT[s["cat"]]
    feats = "".join(f"<li><b>{e(t)}.</b> {e(d)}</li>" for t, d in s["features"])
    tools = "".join(f"<li>{e(t)}</li>" for t in s["tools"])
    who = ", ".join(e(t) for t in s["for"])
    faqs = "".join(f'<div class="q"><h4>{e(q)}</h4><p>{e(a)}</p></div>' for q, a in s["faqs"])
    rel = " &middot; ".join(f'<a href="{surl(r)}">{e(BY_SLUG[r]["short"])}</a>' for r in s["related"])
    return f"""<article class="svc-sec" id="{s["slug"]}" aria-labelledby="{s["slug"]}-h">
<div class="svc-top"><span class="cat">{e(cat[1])}</span><h3 id="{s["slug"]}-h">{e(s["name"])}</h3><p class="svc-lead">{e(s["lead"])}</p></div>
<div class="two">
<div><h4>The problem it solves</h4><p>{e(s["problem"][0])}</p><p>{e(s["problem"][1])}</p>
<h4>Built for</h4><p>{who}</p>
<h4>Works with</h4><ul class="chips">{tools}</ul></div>
<div><h4>What's included</h4><ul class="checks">{feats}</ul></div>
</div>
<details class="svc-faq"><summary>Questions about {e(s["short"])}</summary>{faqs}</details>
<p class="svc-foot"><span>Pairs well with: {rel}</span><a class="mini-cta" href="{AUDIT}">Discuss this in a free audit &rarr;</a></p>
</article>"""


def hub_page():
    path = "/services/"
    title = "Healthcare Automation Services | CareRoute Automation"
    desc = ("Healthcare automation services for clinics, hospitals, labs and billing teams: patient intake, reminders, "
            "AI receptionist, billing, EHR integration, lab reports and dashboards.")
    trail = [("Home", "/"), ("Services", path)]
    all_faqs = [qa for s in SERVICES for qa in s["faqs"]]
    graph = [
        {"@type": "WebPage", "@id": SITE + path, "url": SITE + path, "name": title, "description": desc,
         "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": SITE + "/#org"},
         "breadcrumb": {"@id": SITE + path + "#breadcrumb"}, "mainEntity": {"@id": SITE + path + "#catalog"}},
        {"@type": "OfferCatalog", "@id": SITE + path + "#catalog", "name": "CareRoute Automation services",
         "numberOfItems": len(SERVICES),
         "itemListElement": [{"@type": "Offer", "position": i, "itemOffered": {
             "@type": "Service", "@id": SITE + path + "#" + s["slug"], "name": s["name"], "description": s["desc"],
             "url": SITE + path + "#" + s["slug"], "category": CAT[s["cat"]][1], "areaServed": "Worldwide",
             "provider": {"@id": SITE + "/#org"}}} for i, s in enumerate(SERVICES, 1)]},
        dict(crumbs_ld(trail), **{"@id": SITE + path + "#breadcrumb"}),
        {"@type": "FAQPage", "@id": SITE + path + "#faq", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in all_faqs]},
        dict(ORG_REF, hasOfferCatalog={"@id": SITE + path + "#catalog"}), WEBSITE_REF,
    ]
    jump = "".join(
        f'<div class="jump-col"><a class="jump-cat" href="#{k}">{e(n)}</a><ul>'
        + "".join(f'<li><a href="#{s["slug"]}">{e(s["short"])}</a></li>' for s in SERVICES if s["cat"] == k)
        + "</ul></div>" for k, n, _ in CATEGORIES)
    groups = "".join(
        f'<section class="group" id="{k}" aria-labelledby="{k}-h"><div class="group-head"><p class="eyebrow">{i:02d} &middot; {len([s for s in SERVICES if s["cat"] == k])} services</p>'
        f'<h2 id="{k}-h">{e(n)}</h2><p>{e(b)}</p></div>'
        + "".join(service_section(s) for s in SERVICES if s["cat"] == k) + "</section>"
        for i, (k, n, b) in enumerate(CATEGORIES, 1))
    body = f"""{header("services")}
<main><div class="wrap">
{crumbs([("Home", "/"), ("Services", None)])}
<p class="eyebrow">Our services</p>
<h1>Healthcare automation services</h1>
<p class="lead">Twelve services across five areas of your practice, each designed to take repetitive admin off your team so they can spend their time on patients. Start with the one that hurts most; every service works on its own and connects to the others as you grow.</p>
{cta_row()}

<nav class="jump" aria-label="Services on this page">{jump}</nav>

{groups}

<section class="group" id="process" aria-labelledby="process-h">
<div class="group-head"><p class="eyebrow">How we work</p><h2 id="process-h">One route for every project</h2><p>Whichever service you start with, the engagement follows the same four steps.</p></div>
<ol class="steps">
<li><h3>Discover</h3><p>A free automation audit call. We learn how your practice runs today and where time and revenue leak.</p></li>
<li><h3>Map the Route</h3><p>We map the patient and task journey step by step and pick the automations with the biggest payoff.</p></li>
<li><h3>Automate</h3><p>We build, connect and test the workflows with your real tools, then train your team.</p></li>
<li><h3>Optimize</h3><p>We monitor results, fix what slows down and add the next workflow when you are ready.</p></li>
</ol>
<h3 style="margin-top:28px">Safe and accountable</h3>
{PRIVACY_NOTE}
<p>See the <a href="/industries.html">care teams we work with</a>, or read the <a href="/faq.html">FAQ</a> on cost, timelines and data safety.</p>
</section>

{band("Not sure where to start?", "Book a free automation audit. We will look at your current workflows and recommend the two or three automations worth doing first, with a clear quote and no obligation.")}
</div></main>
"""
    return head(title, desc, path, ld(graph)) + body + tail()


# ---------------------------------------------------------------- patch existing subpages
def patch_subpage(fname, active, crumb_name):
    s = read(fname)
    s = re.sub(r"<header>.*?</header>", lambda m: header(active), s, count=1, flags=re.S)
    s = re.sub(r"<footer>.*?</footer>", lambda m: footer(), s, count=1, flags=re.S)
    s = re.sub(r"/\* cr-chrome:start \*/.*?/\* cr-chrome:end \*/\n?", "", s, flags=re.S)
    s = s.replace("</style>", CHROME_CSS + "\n</style>", 1)
    if 'class="crumbs"' not in s:
        s = s.replace('<main><div class="wrap">', '<main><div class="wrap">\n' + crumbs([("Home", "/"), (crumb_name, None)]), 1)
    if "/* cr-nav */" not in s:
        s = s.replace("<!-- Metricool web analytics -->", NAV_JS + "\n<!-- Metricool web analytics -->", 1)
    s = s.replace('href="/services.html"', 'href="/services/"').replace("https://carerouteautomation.io/services.html", SITE + "/services/")
    return s


def svc_links(slugs):
    return '<ul class="svc-links">' + "".join(f'<li><a href="{surl(x)}">{e(BY_SLUG[x]["short"])}</a></li>' for x in slugs) + "</ul>"


def patch_industries(s):
    for heading, slugs in INDUSTRY_SERVICES.items():
        pat = re.compile(r"(<h3>" + re.escape(heading) + r"</h3><p>.*?</p>)(<ul class=\"svc-links\">.*?</ul>)?", re.S)
        s = pat.sub(lambda m: m.group(1) + svc_links(slugs), s, count=1)
    marker = "<!-- cr-ind-svc -->"
    if marker not in s:
        add = (f'{marker}<p style="margin-top:28px">Every service can be adapted to your care setting. <a href="/services/">See all our services &rarr;</a></p>\n')
        s = s.replace('<p style="margin-top:40px"><a class="cta"', add + '<p style="margin-top:40px"><a class="cta"', 1)
    return s


FAQ_EXTRA = [
    ("What services does CareRoute Automation offer?",
     "Twelve healthcare automation services: patient intake and digital forms, scheduling and reminders, an AI voice receptionist and 24/7 chat, insurance eligibility and prior authorisation, medical billing and revenue cycle, EHR/EMR integrations, lab and report delivery, follow-up and recall, lead generation and CRM, reviews and reputation, staff and HR workflows, and real-time dashboards.",
     '<a href="/services/">See all services</a>'),
    ("Can you integrate with our EHR or practice software?",
     "Usually, yes, if the system offers an API, HL7/FHIR interface, exports or an integration tool. We check your specific system during the free audit and tell you honestly what is possible.",
     '<a href="/services/#ehr-emr-integrations">EHR/EMR &amp; System Integrations</a>'),
    ("Do you offer an AI receptionist for clinics?",
     "Yes. Our AI voice receptionist and chat answer common questions, book and reschedule appointments, and hand clinical or urgent requests to your staff. It does not give medical advice.",
     '<a href="/services/#ai-voice-receptionist">AI Voice Receptionist &amp; 24/7 Chat</a>'),
    ("Can you help reduce no-shows?",
     "Yes. Automated SMS, WhatsApp and email reminders with one-tap confirm or reschedule, plus waitlist backfill, help keep your calendar full.",
     '<a href="/services/#smart-scheduling-reminders">Smart Scheduling &amp; Reminders</a>'),
    ("Do you work with medical billing companies?",
     "Yes. We automate claim checks, denial follow-up, eligibility checks and reporting for billing teams. We build automation; we do not provide outsourced billing.",
     '<a href="/services/#medical-billing-revenue-cycle">Medical Billing &amp; Revenue Cycle</a>'),
]


def patch_faq(s):
    marker = "<!-- cr-faq-svc -->"
    if marker not in s:
        blocks = "".join(f'<div class="q"><h3>{q}</h3><p>{e(a)} {link}.</p></div>' for q, a, link in FAQ_EXTRA)
        add = f'{marker}<h2>About our services</h2>{blocks}\n'
        s = s.replace('<p style="margin-top:40px"><a class="cta"', add + '<p style="margin-top:40px"><a class="cta"', 1)
        # extend FAQPage JSON-LD
        m = re.search(r'<script type="application/ld\+json">(\{"@context":"https://schema.org","@type":"FAQPage".*?)</script>', s, re.S)
        if m:
            data = json.loads(m.group(1))
            for q, a, _ in FAQ_EXTRA:
                data["mainEntity"].append({"@type": "Question", "name": html.unescape(q), "acceptedAnswer": {"@type": "Answer", "text": a}})
            s = s.replace(m.group(1), json.dumps(data, ensure_ascii=False))
    return s


# ---------------------------------------------------------------- home page
HOME_DD_CSS = """/* cr-home-dd:start */
.nav-links .has-dd{position:relative}
.nav-links .dd-panel{display:none;position:absolute;top:100%;left:-12px;width:min(600px,92vw);padding:12px;border-radius:16px;background:var(--surface);border:1px solid var(--line);box-shadow:var(--shadow);grid-template-columns:1fr 1fr;gap:2px 8px;z-index:60}
.nav-links .dd-panel::before{content:"";position:absolute;left:0;right:0;top:-12px;height:12px}
.nav-links .has-dd:hover .dd-panel,.nav-links .has-dd:focus-within .dd-panel{display:grid}
.nav-links .dd-panel a{display:block;padding:8px 10px;border-radius:10px;font-size:.9rem;font-weight:500;color:var(--fg);white-space:normal}
.nav-links .dd-panel a:hover{background:var(--surface-2)}
.nav-links .dd-panel .all{grid-column:1/-1;border-top:1px solid var(--line);margin-top:4px;padding-top:10px;color:var(--accent-ink);font-weight:700}
.svc .svc-more{display:inline-flex;align-items:center;gap:6px;margin-top:12px;font-weight:700;font-size:.9rem;color:var(--accent-ink);text-decoration:none}.svc .svc-more .icon{width:16px;height:16px}
.svc-index{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;list-style:none;padding:0;margin:22px auto 0;max-width:980px}
.svc-index a{display:inline-block;padding:6px 14px;border-radius:999px;border:1px solid var(--line);font-size:.86rem;color:var(--fg);background:var(--surface)}
.svc-index a:hover{border-color:var(--accent);color:var(--accent-ink)}
/* cr-home-dd:end */"""


def patch_home(s):
    s = s.replace('href="/services.html"', 'href="/services/"')
    s = s.replace("https://carerouteautomation.io/services.html", SITE + "/services/")
    # desktop nav dropdown
    if False:
        panel = "".join(f'<a href="{surl(x["slug"])}">{e(x["name"])}</a>' for x in SERVICES)
        s = s.replace('<ul class="nav-links">\n        <li><a href="/services/">Services</a></li>',
                      '<ul class="nav-links">\n        <li class="has-dd"><a href="/services/">Services</a>'
                      f'<div class="dd-panel">{panel}<a class="all" href="/services/">View all services &rarr;</a></div></li>', 1)
    # CSS
    s = re.sub(r"/\* cr-home-dd:start \*/.*?/\* cr-home-dd:end \*/\n?", "", s, flags=re.S)
    s = s.replace("</style>", HOME_DD_CSS + "\n</style>", 1)
    # static, crawlable list of service links under the JS grid
    if False:
        idx = '<ul class="svc-index" aria-label="All services">' + "".join(
            f'<li><a href="{surl(x["slug"])}">{e(x["short"])}</a></li>' for x in SERVICES) + "</ul>"
        s = s.replace('<div class="svc-grid" id="svcGrid"></div>', '<div class="svc-grid" id="svcGrid"></div>\n    ' + idx, 1)
    # JS cards link to their pages
    ids = {"intake": "ai-patient-intake", "remind": "smart-scheduling-reminders", "voice": "ai-voice-receptionist",
           "insurance": "insurance-eligibility-prior-authorization", "billing": "medical-billing-revenue-cycle",
           "ehr": "ehr-emr-integrations", "lab": "lab-report-delivery", "followup": "patient-follow-up-recall",
           "leads": "lead-generation-crm", "reviews": "reviews-reputation", "staff": "staff-ops-hr-workflows",
           "dash": "healthcare-dashboards-reporting"}
    if "SVC_URL" not in s:
        s = s.replace("$(\"#svcGrid\").innerHTML = SERVICES.map(s => `",
                      "const SVC_URL = " + json.dumps(ids) + ";\n$(\"#svcGrid\").innerHTML = SERVICES.map(s => `", 1)
        s = s.replace("""      <ul>${s.pts.map(p => `<li>${ico("check")}<span>${p}</span></li>`).join("")}</ul>
    </details>""", """      <ul>${s.pts.map(p => `<li>${ico("check")}<span>${p}</span></li>`).join("")}</ul>
    </details>
    <a class="svc-more" href="/services/#${SVC_URL[s.id]}" aria-label="${s.t.replace("&", "&amp;")}: full service details">Full service details ${ico("arrow")}</a>""", 1)
    # footer: add a Services column
    if "<h4>Services</h4>" not in s:
        col = ('<div>\n        <h4>Services</h4>\n        <ul>\n' + "".join(
            f'          <li><a href="/services/#{k}">{e(n)}</a></li>\n' for k, n, _ in CATEGORIES) + "        </ul>\n      </div>\n      ")
        s = s.replace('<div>\n        <h4>Pages</h4>', col + '<div>\n        <h4>Pages</h4>', 1)
    return s


# ---------------------------------------------------------------- sitemap / llms
def sitemap():
    rows = [("/", "1.0", "monthly"), ("/services/", "0.9", "monthly")]
    rows += [("/industries.html", "0.8", "monthly"), ("/about.html", "0.7", "monthly"), ("/faq.html", "0.7", "monthly"),
             ("/contact.html", "0.7", "monthly"), ("/app/", "0.5", "monthly"), ("/privacy.html", "0.3", "yearly")]
    body = "".join(f"  <url><loc>{SITE}{p}</loc><lastmod>{TODAY}</lastmod><changefreq>{c}</changefreq><priority>{pr}</priority></url>\n"
                   for p, pr, c in rows)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}</urlset>\n'


def llms():
    svc = "\n".join(f"- [{s['name']}]({SITE}{surl(s['slug'])}): {s['desc']}" for s in SERVICES)
    return f"""# CareRoute Automation

> CareRoute Automation builds healthcare workflow and AI automation for clinics, hospitals, diagnostic labs, pharmacies, telehealth teams and medical billing companies. Slogan: "Automate the admin. Elevate the care." Based in Mohali, Punjab, India; serves clients worldwide.

CareRoute Automation designs HIPAA-aware and GDPR-aware workflows (an approach, not a certification): it collects only the data a process needs. Every project starts with a free automation audit, then follows four steps: Discover, Map the Route, Automate, Optimize.

## Services

- [All services]({SITE}/services/): overview of the twelve services.
{svc}

## Company

- [Industries]({SITE}/industries.html): who the services are built for.
- [About]({SITE}/about.html): the company and its founder, Saurabh Dubey.
- [FAQ]({SITE}/faq.html): common questions about scope, cost, data handling and onboarding.
- [Contact]({SITE}/contact.html): free automation audit form and email, carerouteautomation@gmail.com.

## Optional

- [Privacy policy]({SITE}/privacy.html)
- [Sitemap]({SITE}/sitemap.xml)
"""


REDIRECT = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>Services | CareRoute Automation</title>
<link rel="canonical" href="{SITE}/services/">
<meta name="robots" content="noindex, follow">
<meta http-equiv="refresh" content="0; url=/services/">
<script>location.replace('/services/'+location.hash)</script>
</head><body><p>Our services have moved to <a href="/services/">carerouteautomation.io/services/</a>.</p></body></html>
"""


def main():
    global BASE
    BASE = base_css()
    globals()["BASE"] = BASE
    write("services/index.html", hub_page().replace("{BASE}", BASE))
    for s in SERVICES:
        write(f"services/{s['slug']}.html", service_redirect(s))
    for fname, active, name in [("about.html", "about", "About"), ("faq.html", "faq", "FAQ"),
                                ("industries.html", "industries", "Industries"), ("contact.html", "contact", "Contact")]:
        s = patch_subpage(fname, active, name)
        if fname == "industries.html":
            s = patch_industries(s)
        if fname == "faq.html":
            s = patch_faq(s)
        write(fname, s)
    write("services.html", REDIRECT)
    write("index.html", patch_home(read("index.html")))
    write("sitemap.xml", sitemap())
    write("llms.txt", llms())
    # make sure every other file pointing at the old hub is updated
    for fname in ["privacy.html", "404.html", "index-v2.html", "app/index.html"]:
        if os.path.exists(os.path.join(ROOT, fname)):
            t = read(fname)
            t2 = t.replace('href="/services.html"', 'href="/services/"')
            if t2 != t:
                write(fname, t2)
    print("built", len(SERVICES), "service pages + hub")


BASE = ""
if __name__ == "__main__":
    main()
