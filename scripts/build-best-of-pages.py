#!/usr/bin/env python3
"""Builds the "best of 2027" comparison pages (English + Arabic) from the leave listicle template.

    python3 scripts/build-best-of-pages.py

Content lives in scripts/best_of_data_en.py and scripts/best_of_data_ar.py. The head, CSS, nav, footer and
scripts come from best-free-leave-management-apps.html (and its /ar/ twin), so the pages stay in step with the
site. Re-run after editing the data files, then run scripts/build-llms-full.mjs.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import best_of_data_en as EN  # noqa: E402
import best_of_data_ar as AR  # noqa: E402
from fd_prices import mark as mark_fd_prices  # noqa: E402

BASE = "https://www.flexdays.app"
PUBLISHED = "2026-12-14"
MODIFIED = "2026-12-14"
TEMPLATE_SLUG = "best-free-leave-management-apps"

VENDOR_URLS = {
    "Gusto": "https://gusto.com/", "BambooHR": "https://www.bamboohr.com/", "Zoho People": "https://www.zoho.com/people/",
    "Connecteam": "https://connecteam.com/", "Factorial": "https://factorial.com/", "Toggl Track": "https://toggl.com/track/",
    "Clockify": "https://clockify.me/", "Harvest": "https://www.getharvest.com/", "Hubstaff": "https://hubstaff.com/",
    "TimeCamp": "https://www.timecamp.com/", "Jibble": "https://www.jibble.io/", "Homebase": "https://joinhomebase.com/",
    "QuickBooks Time": "https://quickbooks.intuit.com/time-tracking/", "Deputy": "https://www.deputy.com/",
    "LeaveBoard": "https://leaveboard.com/",
}


def plain(s):
    """HTML fragment -> plain text (for meta tags and JSON-LD)."""
    return html.unescape(re.sub(r"<[^>]+>", "", s))


def attr(s):
    return html.escape(plain(s), quote=True)


def page_url(lang, slug):
    return f"{BASE}/{'ar/' if lang == 'ar' else ''}{slug}"


def head_block(lang, slug, d, tpl_head, M):
    en_url, ar_url = page_url("en", slug), page_url("ar", slug)
    url = ar_url if lang == "ar" else en_url
    title = f"{d['title']} | FlexDays"
    favicons = re.search(r"  <!-- Favicons[\s\S]*?(?=\n\n  <!-- Social sharing)", tpl_head).group(0)
    og_alt = re.search(r'<meta property="og:image:alt" content="([^"]*)"', tpl_head).group(1)
    locale = '  <meta property="og:locale" content="ar_AR" />\n' if lang == "ar" else ""
    home = f"{BASE}/ar/" if lang == "ar" else f"{BASE}/"
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebPage", "@id": f"{url}#webpage", "url": url, "name": plain(d["h1"]),
                "description": plain(d["desc"]), "inLanguage": lang, "datePublished": PUBLISHED, "dateModified": MODIFIED,
                "isPartOf": {"@id": f"{BASE}/#website"}, "publisher": {"@id": f"{BASE}/#organization"},
                "author": {"@id": f"{BASE}/#organization"}, "about": {"@id": f"{BASE}/#software"},
                "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": M.L["home"], "item": home},
                    {"@type": "ListItem", "position": 2, "name": plain(d["crumb"]), "item": url},
                ]},
            },
            {
                "@type": "Organization", "@id": f"{BASE}/#organization", "name": "FlexDays", "url": f"{BASE}/",
                "logo": f"{BASE}/flexdays-logo-512.png",
                "sameAs": ["https://www.linkedin.com/company/flexdays/", "https://x.com/flexdays"],
            },
            {
                "@type": "ItemList", "name": plain(d["h1"]), "itemListOrder": "https://schema.org/ItemListOrderAscending",
                "itemListElement": [{"@type": "ListItem", "position": 1, "name": "FlexDays", "url": home}] + [
                    {"@type": "ListItem", "position": i + 2, "name": t["name"], "url": VENDOR_URLS[t["name"]]}
                    for i, t in enumerate(d["tools"])
                ],
            },
        ],
    }
    faq = {
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": plain(q), "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in d["faq"]],
    }
    return (
        f"<title>{html.escape(title)}</title>\n"
        f'  <meta name="description" content="{attr(d["desc"])}" />\n'
        f'  <link rel="canonical" href="{url}" />\n'
        f'  <link rel="alternate" hreflang="en" href="{en_url}" />\n'
        f'  <link rel="alternate" hreflang="ar" href="{ar_url}" />\n'
        f'  <link rel="alternate" hreflang="x-default" href="{en_url}" />\n\n'
        f"{favicons}\n\n"
        "  <!-- Social sharing -->\n"
        '  <meta property="og:type" content="article" />\n'
        '  <meta property="og:site_name" content="FlexDays" />\n'
        f"{locale}"
        f'  <meta property="og:title" content="{attr(title)}" />\n'
        f'  <meta property="og:description" content="{attr(d["desc"])}" />\n'
        f'  <meta property="og:url" content="{url}" />\n'
        f'  <meta property="og:image" content="{BASE}/og-card.png" />\n'
        '  <meta property="og:image:width" content="1200" />\n'
        '  <meta property="og:image:height" content="630" />\n'
        f'  <meta property="og:image:alt" content="{og_alt}" />\n'
        f'  <meta property="article:modified_time" content="{MODIFIED}" />\n'
        '  <meta name="twitter:card" content="summary_large_image" />\n'
        f'  <meta name="twitter:title" content="{attr(title)}" />\n'
        f'  <meta name="twitter:description" content="{attr(d["desc"])}" />\n'
        f'  <meta name="twitter:image" content="{BASE}/og-card.png" />\n'
        f'  <meta name="twitter:image:alt" content="{og_alt}" />\n\n'
        '  <script type="application/ld+json">\n'
        f"  {json.dumps(graph, ensure_ascii=False, indent=2)}\n"
        "  </script>\n"
        '  <script type="application/ld+json">\n'
        f"  {json.dumps(faq, ensure_ascii=False, separators=(',', ':'))}\n"
        "  </script>\n  "
    )


def table(cols_head, rows, first_th=""):
    th = "".join(f'<th class="cmp-good">{c}</th>' if i == 0 else f"<th>{c}</th>" for i, c in enumerate(cols_head))
    body = "\n".join(
        "          <tr><td>" + r[0] + "</td>" + "".join(
            f'<td class="cmp-good">{c}</td>' if i == 0 else f'<td class="cmp-bad">{c}</td>' for i, c in enumerate(r[1:])
        ) + "</tr>" for r in rows
    )
    return (
        '    <div class="cmp-wrap reveal">\n      <table class="cmp-table">\n'
        f"        <thead><tr><th>{first_th}</th>{th}</tr></thead>\n        <tbody>\n{body}\n        </tbody>\n      </table>\n    </div>\n"
    )


def ul(items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def main_block(lang, slug, d, M):
    L = M.L
    pre = "/ar" if lang == "ar" else ""
    tools = [
        f'      <div class="cp-tool is-us reveal">\n'
        f'        <h3>1. FlexDays <span class="tag tag-teal">{L["ours"]}</span></h3>\n'
        f'        <p class="cp-best">{L["best_for"]}{d["fd_best"]}</p>\n'
        f'        <p>{d["fd_p"]}</p>\n'
        f'        <div class="cp-cols">\n'
        f'          <div><h4>{L["free_plan"]}</h4>{ul(M.FD_FREE)}</div>\n'
        f'          <div><h4>{L["worth"]}</h4>{ul(d["fd_worth"])}</div>\n'
        f"        </div>\n      </div>"
    ]
    for i, t in enumerate(d["tools"]):
        link = f'\n        <p><a href="{t["link"][0]}">{L["read"]}{t["link"][1]}</a></p>' if t.get("link") else ""
        tools.append(
            f'      <div class="cp-tool reveal">\n'
            f'        <h3>{i + 2}. {t["name"]}</h3>\n'
            f'        <p class="cp-best">{L["best_for"]}{t["best"]}</p>\n'
            f'        <p>{t["p"]}</p>\n'
            f'        <div class="cp-cols">\n'
            f'          <div><h4>{L["strengths"]}</h4>{ul(t["good"])}</div>\n'
            f'          <div><h4>{L["watch"]}</h4>{ul(t["bad"])}</div>\n'
            f"        </div>{link}\n      </div>"
        )
    pick_other = "".join(f"\n        <li><strong>{n}:</strong> {why}</li>" for n, why in d["pick_other"])
    pick_us = "".join(f"\n        <li>{x}</li>" for x in d["pick_us"])
    pricing_label = "أسعار flexdays.app" if lang == "ar" else "flexdays.app pricing"
    sources = f'<li><a href="{pre}/#pricing">{pricing_label}</a></li>' + "".join(
        f'<li><a href="{u}" rel="nofollow noopener" target="_blank">{label}</a></li>' for u, label in d["sources"]
    )
    faqs = "\n".join(
        f'      <details{" open" if i == 0 else ""}><summary>{q}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(d["faq"])
    )
    related = [(f"{pre}/{s}", t) for s, t in M.RELATED.items() if s != slug] + d.get("extra_related", [])
    related_html = "".join(f'<a href="{h}">{t}</a>' for h, t in related)
    return f"""<main>
<!-- ── Hero ── -->
<section class="cp-hero">
  <div class="container">
    <span class="tag tag-blue">{L["comparison"]}</span>
    <h1>{d["h1"]}</h1>
    <p class="cp-lede">{d["lede"]}</p>
    <p class="cp-meta">{L["meta"]}</p>
    <div class="cp-answer">
      <h2>{L["short"]}</h2>
      <p>{d["short"]}</p>
    </div>
  </div>
</section>
<section class="cp-section">
  <div class="container">
    <div class="reveal"><span class="tag tag-blue">{L["glance"]}</span><h2 class="section-title">{d["glance_title"]}</h2></div>
    <p class="cp-intro">{d["glance_intro"]}</p>
{table(d["cols"], d["rows"])}  </div>
</section>
<section class="cp-section alt">
  <div class="container">
    <div class="reveal"><span class="tag tag-blue">{L["apps"]}</span><h2 class="section-title">{L["apps_title"]}</h2></div>
    <div class="cp-tools">
{chr(10).join(tools)}
    </div>
  </div>
</section>
<section class="cp-section">
  <div class="container">
    <div class="reveal"><span class="tag tag-blue">{L["costs"]}</span><h2 class="section-title">{L["costs_title"]}</h2></div>
    <p class="cp-intro">{d["costs_intro"]}</p>
{table(d["cost_cols"][1:], d["cost_rows"], d["cost_cols"][0])}    <p class="cp-foot">{d["costs_foot"]}</p>
  </div>
</section>
<section class="cp-section alt">
  <div class="container">
    <div class="reveal"><span class="tag tag-blue">{L["choose"]}</span><h2 class="section-title">{L["choose_title"]}</h2></div>
    <div class="cp-verdict">
      <div class="is-us reveal"><h3>{L["pick_us"]}</h3><ul>{pick_us}</ul></div>
      <div class="reveal"><h3>{L["pick_other"]}</h3><ul>{pick_other}</ul></div>
    </div>
    <p class="cp-foot">{L["sources"]}</p>
    <ul class="cp-sources">{sources}</ul>
  </div>
</section>
<!-- ── FAQ ── -->
<section class="lp-faq">
  <div class="container">
    <div class="text-center reveal"><span class="tag tag-blue">{L["faq"]}</span><h2 class="section-title mt-sm">{L["faq_title"]}</h2></div>
    <div class="faqwrap" data-stagger>
{faqs}
    </div>
    <div class="cp-related" style="justify-content:center">{related_html}</div>
  </div>
</section>

"""


PRODUCT_LINE_EN = '<span>FlexDays is a product of <a href="https://www.beanvoid.com/" target="_blank" rel="noopener">beanvoid</a>.</span>'


def build(lang, slug, d, M):
    tpl_path = ROOT / ("ar" if lang == "ar" else "") / f"{TEMPLATE_SLUG}.html"
    tpl = tpl_path.read_text(encoding="utf-8")
    head_start = tpl.index("<title>")
    head_end = tpl.index("<script>document.documentElement")
    main_start = tpl.index("<main>")
    tail_start = tpl.index("<!-- ── Get started ── -->")
    out = tpl[:head_start] + head_block(lang, slug, d, tpl[head_start:head_end], M) + tpl[head_end:main_start] \
        + main_block(lang, slug, d, M) + tpl[tail_start:]
    out = out.replace(f'href="/{TEMPLATE_SLUG}" lang="en"', f'href="/{slug}" lang="en"').replace(f'href="/ar/{TEMPLATE_SLUG}" lang="ar"', f'href="/ar/{slug}" lang="ar"')  # lang-menu-list + footer
    out = re.sub(r'\n\s*<p class="wl-founders">[\s\S]*?</p>', "", out)
    out = re.sub(r"<span>Built with <svg[\s\S]*?for modern HR teams\.</span>", PRODUCT_LINE_EN, out)
    if lang == "ar":
        out = out.replace(f'<a href="/{TEMPLATE_SLUG}" lang="en" hreflang="en">', f'<a href="/{slug}" lang="en" hreflang="en">')
    else:
        out = out.replace(f'<a href="/ar/{TEMPLATE_SLUG}" lang="ar" hreflang="ar">', f'<a href="/ar/{slug}" lang="ar" hreflang="ar">')
    body_at = out.index("<body")
    out = out[:body_at] + mark_fd_prices(out[body_at:])
    assert "—" not in main_block(lang, slug, d, M), f"em dash in {lang}/{slug}"
    dest = ROOT / ("ar" if lang == "ar" else "") / f"{slug}.html"
    dest.write_text(out, encoding="utf-8")
    return dest


if __name__ == "__main__":
    for M, lang in ((EN, "en"), (AR, "ar")):
        assert M.PAGES.keys() == EN.PAGES.keys()
        for slug, d in M.PAGES.items():
            print("wrote", build(lang, slug, d, M).relative_to(ROOT))
