"""Builds the US and Europe pages that are not comparisons:

  pto-accrual-calculator.html          (US: "pto accrual", "pto accrual calculator")
  holiday-entitlement-calculator.html  (UK: "holiday entitlement calculator")
  hr-software-europe.html              (EU: leave, attendance and time tracking for European companies)
  blog/{germany,france,netherlands,ireland}-public-holidays-2027.html

Tool pages reuse pto-tracker.html (head, nav, footer and styles); holiday posts reuse
blog/uk-bank-holidays-2027.html. Facts were checked on 18 December 2026 on the official pages linked in each page.
Rules: no em dashes, no founder story, signed "the FlexDays team", sources linked.
Run: python3 scripts/build-us-eu-pages.py, then python3 scripts/fd_prices.py on the tool pages.
"""
import datetime as dt
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.flexdays.app"
TODAY = "2026-12-18"
UPDATED = "18 December 2026"


def ext(url, text):
    return f'<a href="{url}" rel="nofollow noopener" target="_blank">{text}</a>'


# ────────────────────────────────────────────── tool pages (template: pto-tracker.html)
TPL = (ROOT / "pto-tracker.html").read_text(encoding="utf-8")

CALC_CSS = """<style id="calc-css">
  .calc { background: var(--white); border: 1px solid var(--border); border-radius: 18px; padding: 26px 28px; margin-top: 30px; display: grid; grid-template-columns: 1.15fr .85fr; gap: 28px; text-align: left; }
  .calc-tabs { grid-column: 1 / -1; display: flex; flex-wrap: wrap; gap: 8px; }
  .calc-tab { font: inherit; font-size: 14.5px; font-weight: 600; padding: 9px 16px; border-radius: 999px; border: 1px solid var(--border); background: var(--white); color: var(--dark); cursor: pointer; }
  .calc-tab[aria-selected="true"] { background: var(--blue); border-color: var(--blue); color: #fff; }
  .calc-fields { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; align-content: start; }
  .calc-fields .wide { grid-column: 1 / -1; }
  .calc label { display: flex; flex-direction: column; gap: 6px; font-size: 14px; font-weight: 600; color: var(--dark); }
  .calc input, .calc select { font: inherit; font-size: 16px; padding: 10px 12px; border: 1px solid var(--border); border-radius: 10px; background: var(--white); color: var(--dark); width: 100%; min-width: 0; }
  .calc input:focus, .calc select:focus { outline: 2px solid rgba(22,121,215,.35); border-color: var(--blue); }
  .calc .hint { font-weight: 400; color: var(--mid); font-size: 12.5px; line-height: 1.5; }
  .calc-out { background: var(--bg); border-radius: 14px; padding: 20px 22px; display: grid; gap: 12px; align-content: start; }
  .calc-out .lbl { font-size: 13.5px; color: var(--mid); }
  .calc-out .big { font-family: var(--font-display); font-size: 34px; font-weight: 700; color: var(--blue); line-height: 1.1; }
  .calc-out .row { display: flex; justify-content: space-between; gap: 12px; font-size: 15px; color: #3a3a44; border-top: 1px solid var(--border); padding-top: 10px; }
  .calc-out .row b { color: var(--dark); white-space: nowrap; }
  .calc-out .note { font-size: 13px; color: var(--mid); line-height: 1.6; }
  [hidden] { display: none !important; }
  @media (max-width: 760px) { .calc { grid-template-columns: 1fr; padding: 22px; } .calc-fields { grid-template-columns: 1fr; } }
</style>
"""

GET_STARTED = TPL[TPL.index("<!-- ── Get started ── -->"):TPL.index("</main>")]
GET_STARTED = re.sub(r"\n\s*<p class=\"wl-founders\">.*?</p>\n", "\n", GET_STARTED, flags=re.S)


def head_tool(slug, title, desc, crumb, faq):
    url = f"{SITE}/{slug}"
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebPage", "@id": f"{url}#webpage", "url": url, "name": crumb, "description": desc, "inLanguage": "en",
             "datePublished": TODAY, "dateModified": TODAY, "isPartOf": {"@id": f"{SITE}/#website"},
             "publisher": {"@id": f"{SITE}/#organization"}, "author": {"@id": f"{SITE}/#organization"},
             "about": {"@id": f"{SITE}/#software"},
             "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [
                 {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
                 {"@type": "ListItem", "position": 2, "name": crumb, "item": url}]}},
            {"@type": "Organization", "@id": f"{SITE}/#organization", "name": "FlexDays", "url": f"{SITE}/",
             "logo": f"{SITE}/flexdays-logo-512.png", "sameAs": ["https://www.linkedin.com/company/flexdays/", "https://x.com/flexdays"]},
        ],
    }
    faqld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in faq]}
    t, d = escape(title), escape(desc)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{t}</title>
  <meta name="description" content="{d}" />
  <link rel="canonical" href="{url}" />
  <link rel="alternate" hreflang="en" href="{url}" />
  <link rel="alternate" hreflang="x-default" href="{url}" />

  <!-- Favicons & app icons -->
  <link rel="icon" href="/favicon.ico?v=2" sizes="any" />
  <link rel="icon" type="image/png" sizes="192x192" href="/favicon-192.png?v=2" />
  <link rel="icon" type="image/png" sizes="512x512" href="/favicon-512.png?v=2" />
  <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png?v=2" />
  <link rel="manifest" href="/site.webmanifest" />
  <meta name="theme-color" content="#1679d7" />

  <!-- Social sharing -->
  <meta property="og:type" content="article" />
  <meta property="og:site_name" content="FlexDays" />
  <meta property="og:title" content="{t}" />
  <meta property="og:description" content="{d}" />
  <meta property="og:url" content="{url}" />
  <meta property="og:image" content="{SITE}/og-card.png" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:image:alt" content="FlexDays | Less Delays, More FlexDays." />
  <meta property="article:modified_time" content="{TODAY}" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{t}" />
  <meta name="twitter:description" content="{d}" />
  <meta name="twitter:image" content="{SITE}/og-card.png" />
  <meta name="twitter:image:alt" content="FlexDays | Less Delays, More FlexDays." />

  <script type="application/ld+json">
  {json.dumps(graph, indent=2, ensure_ascii=False)}
  </script>
  <script type="application/ld+json">
  {json.dumps(faqld, ensure_ascii=False)}
  </script>
"""


def faq_html(faq):
    items = "\n".join(
        f'      <details{" open" if i == 0 else ""}><summary>{q}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(faq))
    return f"""<!-- ── FAQ ── -->
<section class="lp-faq">
  <div class="container">
    <div class="text-center reveal"><span class="tag tag-blue">FAQ</span><h2 class="section-title mt-sm">Questions, answered.</h2></div>
    <div class="faqwrap" data-stagger>
{items}
    </div>
  </div>
</section>
"""


def related_html(links):
    a = "".join(f'<a href="{h}">{t}</a>' for h, t in links)
    return f"""<section class="cp-section alt">
  <div class="container">
    <div class="reveal"><span class="tag tag-blue">Keep reading</span><h2 class="section-title">Related guides</h2></div>
    <div class="cp-related reveal">{a}</div>
  </div>
</section>
"""


def section(title, tag, body, alt=False):
    return f"""<section class="cp-section{' alt' if alt else ''}">
  <div class="container">
    <div class="reveal"><span class="tag tag-blue">{tag}</span><h2 class="section-title">{title}</h2></div>
{body}
  </div>
</section>
"""


def table(head, rows, good_col=None):
    good = ' class="cmp-good"'
    th = "".join(f'<th{good if i == good_col else ""}>{h}</th>' for i, h in enumerate(head))
    trs = "\n".join("          <tr>" + "".join(
        f'<td{good if i == good_col else ""}>{c}</td>' for i, c in enumerate(r)) + "</tr>" for r in rows)
    return f"""    <div class="cmp-wrap reveal">
      <table class="cmp-table">
        <thead><tr>{th}</tr></thead>
        <tbody>
{trs}
        </tbody>
      </table>
    </div>"""


def verdict(us_title, us_items, other_title, other_items):
    li = lambda xs: "".join(f"\n        <li>{x}</li>" for x in xs)
    return f"""    <div class="cp-verdict">
      <div class="is-us reveal"><h3>{us_title}</h3><ul>{li(us_items)}</ul></div>
      <div class="reveal"><h3>{other_title}</h3><ul>{li(other_items)}</ul></div>
    </div>"""


def bullets(items):
    li = "".join(f"\n        <li>{x}</li>" for x in items)
    return f"""    <div class="cp-verdict">
      <div class="reveal" style="grid-column:1/-1"><ul>{li}</ul></div>
    </div>"""


def build_tool(p):
    tpl = TPL
    rest = tpl[tpl.index("  <script>document.documentElement.classList.add('js');</script>"):tpl.index("<main>")]
    rest = rest.replace('<a href="/pto-tracker" lang="en"', f'<a href="/{p["slug"]}" lang="en"')
    rest = rest.replace('  <link rel="stylesheet" href="css/animations.css" />', CALC_CSS + '  <link rel="stylesheet" href="css/animations.css" />')
    hero = f"""<!-- ── Hero ── -->
<section class="cp-hero">
  <div class="container">
    <span class="tag tag-blue">{p["tag"]}</span>
    <h1>{p["h1"]}</h1>
    <p class="cp-lede">{p["lede"]}</p>
    <p class="cp-meta">{p["meta"]}</p>
    <div class="cp-answer">
      <h2>Short answer</h2>
      <p>{p["short"]}</p>
    </div>
{p.get("calc", "")}
  </div>
</section>
"""
    main = "<main>\n" + hero + "".join(p["sections"]) + faq_html(p["faq"]) + related_html(p["related"]) + "\n" + GET_STARTED + "</main>"
    after = tpl[tpl.index("</main>") + len("</main>"):]
    if p.get("js"):
        after = after.replace("</body>", f"<script>\n{p['js']}\n</script>\n</body>")
    out = head_tool(p["slug"], p["title"], p["desc"], p["crumb"], p["faq"]) + rest + main + after
    if p.get("lang"):
        out = out.replace('<html lang="en">', f'<html lang="{p["lang"]}">', 1)
    assert "—" not in out[out.index("<body"):], p["slug"] + ": em dash"
    (ROOT / f'{p["slug"]}.html').write_text(out, encoding="utf-8")
    return p["slug"] + ".html"


# ── 1. PTO accrual calculator (US)
def accr_rows():
    rows = []
    for days in (10, 15, 20, 25):
        h = days * 8
        rows.append([f"{days} days ({h} hours)", f"{h/52:.2f}", f"{h/26:.2f}", f"{h/24:.2f}", f"{h/12:.2f}", f"{h/2080:.4f}"])
    return rows


PTO = {
    "slug": "pto-accrual-calculator",
    "title": "PTO Accrual Calculator: Per Pay Period & Per Hour | FlexDays",
    "desc": "Free PTO accrual calculator: turn yearly PTO into hours per pay period, month or hour worked, with a cap. Weekly, biweekly, semimonthly and monthly pay.",
    "crumb": "PTO accrual calculator",
    "tag": "Free calculator",
    "h1": "PTO accrual calculator",
    "lede": "Work out how much paid time off an employee earns each pay period, each month or for every hour worked, from a yearly PTO allowance.",
    "meta": f"Updated {UPDATED}. Written by the FlexDays team. US rules are taken from the US Department of Labor and the California Labor Commissioner. This page is a guide, not legal advice.",
    "short": "To find the PTO accrual rate per pay period, divide the yearly PTO allowance by the number of pay periods in a year: 52 weekly, 26 biweekly, 24 semimonthly or 12 monthly. For example, 15 days (120 hours) a year paid biweekly accrues <strong>4.62 hours per pay period</strong>. To accrue per hour worked, divide the yearly PTO hours by the hours worked in a year: 120 ÷ 2,080 = <strong>0.0577 hours for every hour worked</strong>.",
    "calc": """    <div class="calc reveal" id="calc">
      <div class="calc-fields">
        <label>Yearly PTO allowance<input id="c-allow" type="number" min="0" step="0.5" value="15" inputmode="decimal" /></label>
        <label>Allowance is in<select id="c-unit"><option value="days" selected>Days</option><option value="hours">Hours</option></select></label>
        <label>Hours in a workday<input id="c-hpd" type="number" min="1" max="24" step="0.5" value="8" inputmode="decimal" /></label>
        <label>Pay frequency<select id="c-freq"><option value="52">Weekly</option><option value="26" selected>Biweekly</option><option value="24">Twice a month</option><option value="12">Monthly</option></select></label>
        <label>Hours worked per week<input id="c-hpw" type="number" min="1" max="80" step="0.5" value="40" inputmode="decimal" /><span class="hint">For the rate per hour worked</span></label>
        <label>Accrual cap (hours)<input id="c-cap" type="number" min="0" step="1" placeholder="No cap" inputmode="decimal" /><span class="hint">Optional maximum balance</span></label>
        <label class="wide">Pay periods completed so far<input id="c-done" type="number" min="0" max="60" step="1" value="0" inputmode="numeric" /><span class="hint">Shows the balance earned so far, before any time is used</span></label>
      </div>
      <div class="calc-out" aria-live="polite">
        <span class="lbl">PTO earned each pay period</span>
        <span class="big" id="o-period">4.62 hours</span>
        <div class="row"><span>In days</span><b id="o-period-days">0.58 days</b></div>
        <div class="row"><span>Per month</span><b id="o-month">10.00 hours</b></div>
        <div class="row"><span>Per hour worked</span><b id="o-hour">0.0577 hours</b></div>
        <div class="row"><span>Hours worked to earn 1 hour</span><b id="o-ratio">17.3 hours</b></div>
        <div class="row"><span>Earned so far</span><b id="o-sofar">0.00 hours</b></div>
        <p class="note" id="o-capnote" hidden></p>
      </div>
    </div>""",
    "js": r"""(function(){
  var $=function(i){return document.getElementById(i)};
  var f2=function(n){return (Math.round(n*100)/100).toFixed(2)};
  function run(){
    var allow=parseFloat($('c-allow').value)||0, hpd=parseFloat($('c-hpd').value)||8, unit=$('c-unit').value;
    var periods=parseInt($('c-freq').value,10), hpw=parseFloat($('c-hpw').value)||40;
    var cap=parseFloat($('c-cap').value), done=parseInt($('c-done').value,10)||0;
    var yearH = unit==='days' ? allow*hpd : allow;
    var per = yearH/periods, perHour = yearH/(hpw*52);
    $('o-period').textContent=f2(per)+' hours';
    $('o-period-days').textContent=f2(per/hpd)+' days';
    $('o-month').textContent=f2(yearH/12)+' hours';
    $('o-hour').textContent=(Math.round(perHour*10000)/10000).toFixed(4)+' hours';
    $('o-ratio').textContent= perHour>0 ? (Math.round(10/perHour)/10).toFixed(1)+' hours' : 'n/a';
    var sofar=per*done, note=$('o-capnote');
    if(!isNaN(cap) && cap>0 && sofar>cap){ sofar=cap; note.hidden=false; note.textContent='The cap is reached after '+Math.ceil(cap/per)+' pay periods; accrual pauses until some time is used.'; }
    else if(!isNaN(cap) && cap>0){ note.hidden=false; note.textContent='At this rate the '+f2(cap)+'-hour cap is reached after '+Math.ceil(cap/per)+' pay periods.'; }
    else { note.hidden=true; }
    $('o-sofar').textContent=f2(sofar)+' hours';
  }
  ['c-allow','c-unit','c-hpd','c-freq','c-hpw','c-cap','c-done'].forEach(function(i){var e=$(i);e.addEventListener('input',run);e.addEventListener('change',run);});
  run();
})();""",
    "sections": [
        section("PTO accrual rates for common allowances", "Quick reference", f"""    <p class="cp-intro reveal">Hours of PTO earned per pay period for an 8-hour day and a 40-hour week (2,080 hours a year).</p>
{table(["Yearly PTO", "Weekly (52)", "Biweekly (26)", "Semimonthly (24)", "Monthly (12)", "Per hour worked"], accr_rows())}
    <p class="cp-foot reveal">Hours per pay period = yearly PTO hours ÷ pay periods. Per hour worked = yearly PTO hours ÷ 2,080. Rounded to two or four decimals.</p>"""),
        section("Three ways to give employees PTO", "PTO basics", bullets([
            "<strong>Accrual per pay period.</strong> Employees earn the same amount every payday, so a new hire builds a balance over their first months. The rate is the yearly allowance divided by the number of pay periods.",
            "<strong>Accrual per hour worked.</strong> Common for hourly and part-time staff: every hour worked earns a fraction of an hour of PTO, so people who work more earn more.",
            "<strong>Front-loading.</strong> The whole yearly allowance is given on the first day of the PTO year, or on the hire date. It is the simplest to run, but a new hire can take time off they haven't earned yet.",
            "<strong>Caps and carryover.</strong> A cap sets the most PTO a balance can hold. Once it is reached, accrual pauses until the employee takes time off. A carryover limit decides how much unused PTO moves into the next year.",
        ]), alt=True),
        section("US rules to check before you set a rate", "US law", bullets([
            f"<strong>Federal law doesn't require paid vacation.</strong> The Fair Labor Standards Act doesn't require pay for time not worked, such as vacations, sick leave or holidays, according to the {ext('https://www.dol.gov/general/topic/workhours/vacation_leave', 'US Department of Labor')}.",
            f"<strong>Some states treat earned vacation as wages.</strong> In California, earned vacation counts as wages, a \"use it or lose it\" policy is not allowed, a reasonable cap is allowed, and unused vacation is paid out when employment ends, according to the {ext('https://www.dir.ca.gov/dlse/faq_vacation.htm', 'California Labor Commissioner')}.",
            f"<strong>Paid sick leave often has a minimum accrual rate.</strong> In California, employees accrue at least 1 hour of paid sick leave for every 30 hours worked ({ext('https://www.dir.ca.gov/dlse/paid_sick_leave.htm', 'California paid sick leave FAQ')}). Other states and cities have their own rules.",
            f"<strong>Check your state.</strong> Look up your {ext('https://www.dol.gov/agencies/whd/state', 'state labor department')} before you write a PTO policy, especially for payout at termination and caps.",
        ])),
        section("PTO accrual in FlexDays", "In FlexDays", verdict("What you get", [
            "<strong>Accrual on any time-off type.</strong> Turn on accrual for Vacation, Sick or any custom type and set how many days employees earn each week, every two weeks, each month or each year.",
            "<strong>Starts from the hire date.</strong> Each employee accrues from their own hire date, and changing a hire date recalculates their balance.",
            "<strong>Caps and carryover.</strong> Set a maximum accrual limit and a carry-over limit, and reset balances on the calendar year, a fiscal year or each work anniversary.",
            "<strong>Rate changes keep what was earned.</strong> If you change the accrual rate, days already earned stay in the balance and the new rate applies from then on.",
            "<strong>Requests and approvals.</strong> Employees see their balance and request time off from the app or the web; managers approve in one tap.",
        ], "Worth knowing", [
            "Accrual is set in days per period. FlexDays doesn't accrue from hours worked, so for an hourly rule, convert it to a rate per pay period with the calculator above.",
            "It doesn't run payroll or pay out PTO. Export balances, time off and timesheets to Excel or CSV for payroll.",
            "It doesn't check your policy against state law.",
        ]), alt=True),
    ],
    "faq": [
        ("How do you calculate PTO accrual?", "Divide the yearly PTO allowance in hours by the number of pay periods in a year. For 15 days of 8 hours (120 hours) paid every two weeks, that is 120 ÷ 26 = 4.62 hours per pay period. For an accrual per hour worked, divide by the hours worked in a year instead: 120 ÷ 2,080 = 0.0577 hours per hour worked."),
        ("How much PTO is 80 hours a year per pay period?", "80 hours a year is 3.08 hours per pay period if you pay every two weeks, 1.54 hours weekly, 3.33 hours twice a month and 6.67 hours monthly. Per hour worked, it is 0.0385 hours, or about 1 hour of PTO for every 26 hours worked."),
        ("What is a PTO accrual cap?", "A cap is the most PTO a balance can hold. When the balance reaches it, the employee stops earning more until they take time off. In California, the Labor Commissioner says a reasonable cap is allowed, but vacation already earned can't be taken away."),
        ("Is PTO accrual required by law in the US?", "Federal law doesn't require paid vacation, according to the US Department of Labor. Many states and cities do require paid sick leave with a minimum accrual rate, such as at least 1 hour for every 30 hours worked in California, so check your state."),
        ("Can FlexDays accrue PTO automatically?", "Yes. Turn on accrual for a time-off type, set the days earned each week, every two weeks, each month or each year and an optional cap. Balances build up from each employee's hire date with no spreadsheet. FlexDays is free for up to 10 employees, then $2 per employee per month."),
        ("Does unused PTO have to be paid out?", "It depends on the state. In California, earned and unused vacation must be paid out at the final rate of pay when employment ends. Other states set different rules, and some leave it to the employer's written policy."),
    ],
    "related": [("/pto-tracker", "Free PTO tracker"), ("/best-free-pto-tracker", "Best free PTO trackers (2027)"), ("/gusto-alternatives", "Gusto alternatives"), ("/blog/us-federal-holidays-2027", "US federal holidays 2027"), ("/free-leave-tracker", "Free PTO tracker spreadsheet"), ("/time-tracking-software", "Time tracking software")],
}

# ── 2. UK holiday entitlement calculator
UK_ROWS = [[f"{d} {'day' if d == 1 else 'days'}", f"{min(5.6 * d, 28):g} days", f"{min(5.6 * d, 28) * 8:g} hours"] for d in (1, 2, 3, 4, 5, 6)]
UK = {
    "slug": "holiday-entitlement-calculator",
    "lang": "en-GB",
    "title": "UK Holiday Entitlement Calculator: Days & Hours | FlexDays",
    "desc": "Free UK holiday entitlement calculator: statutory leave in days or hours for full-time, part-time and irregular hours staff (12.07%), and mid-year starters.",
    "crumb": "Holiday entitlement calculator",
    "tag": "Free calculator (UK)",
    "h1": "UK holiday entitlement calculator",
    "lede": "Work out the statutory minimum annual leave for full-time, part-time and irregular-hours staff, in days or hours, including starters part way through the leave year.",
    "meta": f"Updated {UPDATED}. Written by the FlexDays team. Rules are taken from GOV.UK and apply in England, Scotland and Wales. This page is a guide, not legal advice.",
    "short": "Most workers in the UK are entitled to <strong>5.6 weeks of paid holiday a year</strong>. For a 5-day week that is <strong>28 days</strong>, and the statutory entitlement is capped at 28 days. Part-time workers get the same 5.6 weeks pro rata, so 3 days a week gives <strong>16.8 days</strong>. For irregular-hours and part-year workers, in leave years starting on or after 1 April 2024, holiday builds up at <strong>12.07% of the hours worked</strong> in each pay period. Employers can include bank holidays in the total.",
    "calc": """    <div class="calc reveal" id="calc">
      <div class="calc-tabs" role="tablist">
        <button type="button" class="calc-tab" role="tab" aria-selected="true" data-mode="days">Days per week</button>
        <button type="button" class="calc-tab" role="tab" aria-selected="false" data-mode="hours">Hours per week</button>
        <button type="button" class="calc-tab" role="tab" aria-selected="false" data-mode="irregular">Irregular hours</button>
      </div>
      <div class="calc-fields">
        <label data-for="days hours">Days worked per week<input id="u-days" type="number" min="0.5" max="7" step="0.5" value="5" inputmode="decimal" /></label>
        <label data-for="hours" hidden>Hours worked per week<input id="u-hours" type="number" min="1" max="80" step="0.5" value="37.5" inputmode="decimal" /></label>
        <label data-for="days hours">Months of the leave year worked<input id="u-months" type="number" min="1" max="12" step="1" value="12" inputmode="numeric" /><span class="hint">12 for a full year; fewer for a starter or leaver</span></label>
        <label data-for="irregular" hidden class="wide">Hours worked in the pay period<input id="u-worked" type="number" min="0" step="0.5" value="120" inputmode="decimal" /><span class="hint">Leave years starting on or after 1 April 2024</span></label>
      </div>
      <div class="calc-out" aria-live="polite">
        <span class="lbl" id="o-lbl">Statutory holiday entitlement</span>
        <span class="big" id="o-main">28 days</span>
        <div class="row" id="o-row1"><span>In weeks</span><b id="o-weeks">5.6 weeks</b></div>
        <div class="row" id="o-row2"><span>Full-year entitlement</span><b id="o-full">28 days</b></div>
        <p class="note" id="o-note">Bank holidays can be included in this total.</p>
      </div>
    </div>""",
    "js": r"""(function(){
  var $=function(i){return document.getElementById(i)}, mode='days';
  var r1=function(n){return String(Math.round(n*10)/10)}, r2=function(n){return String(Math.round(n*100)/100)};
  function run(){
    var days=Math.min(Math.max(parseFloat($('u-days').value)||0,0),7), months=Math.min(Math.max(parseInt($('u-months').value,10)||12,1),12);
    var note=$('o-note'); $('o-row1').hidden=false; $('o-row2').hidden=false;
    if(mode==='irregular'){
      var w=parseFloat($('u-worked').value)||0;
      $('o-lbl').textContent='Holiday earned in this pay period';
      $('o-main').textContent=r2(w*0.1207)+' hours';
      $('o-row1').hidden=true; $('o-row2').hidden=true;
      note.textContent='12.07% of the hours worked in the pay period, for leave years starting on or after 1 April 2024.';
      return;
    }
    var fullDays=Math.min(5.6*days,28), share=months/12;
    if(mode==='days'){
      $('o-lbl').textContent='Statutory holiday entitlement';
      $('o-main').textContent=r1(fullDays*share)+' days';
      $('o-row1').firstElementChild.textContent='In weeks';
      $('o-weeks').textContent='5.6 weeks';
      $('o-full').textContent=r1(fullDays)+' days';
    } else {
      var hrs=parseFloat($('u-hours').value)||0, perDay= days>0 ? hrs/days : 0;
      var fullH=Math.min(5.6*hrs, 28*perDay);
      $('o-lbl').textContent='Statutory holiday entitlement';
      $('o-main').textContent=r1(fullH*share)+' hours';
      $('o-row1').firstElementChild.textContent='In days';
      $('o-weeks').textContent=r1(fullDays*share)+' days';
      $('o-full').textContent=r1(fullH)+' hours';
    }
    note.textContent = (days>5 ? 'Capped at 28 days, the statutory maximum. ' : '') + (months<12 ? 'Pro rata for '+months+' of 12 months. ' : '') + 'Bank holidays can be included in this total.';
  }
  document.querySelectorAll('.calc-tab').forEach(function(b){b.addEventListener('click',function(){
    mode=b.dataset.mode;
    document.querySelectorAll('.calc-tab').forEach(function(x){x.setAttribute('aria-selected', x===b?'true':'false')});
    document.querySelectorAll('[data-for]').forEach(function(l){l.hidden = l.dataset['for'].split(' ').indexOf(mode)<0});
    run();
  })});
  ['u-days','u-hours','u-months','u-worked'].forEach(function(i){$(i).addEventListener('input',run)});
  run();
})();""",
    "sections": [
        section("Statutory holiday entitlement by days worked", "Quick reference", f"""    <p class="cp-intro reveal">Full-year statutory minimum for a full leave year, with hours shown for an 8-hour day.</p>
{table(["Days worked per week", "Holiday entitlement", "In hours (8-hour days)"], UK_ROWS)}
    <p class="cp-foot reveal">Entitlement = 5.6 × days worked per week, capped at 28 days. Source: {ext('https://www.gov.uk/holiday-entitlement-rights', 'GOV.UK holiday entitlement')}.</p>"""),
        section("How UK holiday entitlement works", "UK rules", bullets([
            f"<strong>5.6 weeks for most workers.</strong> Almost all workers are entitled to 5.6 weeks of paid holiday a year. A 5-day week gives at least 28 days, and the statutory entitlement is limited to 28 days, so a 6-day week still gives 28 ({ext('https://www.gov.uk/holiday-entitlement-rights', 'GOV.UK')}).",
            "<strong>Part-time is pro rata.</strong> Multiply the days worked per week by 5.6: 3 days a week gives 16.8 days. For hours, multiply weekly hours by 5.6.",
            f"<strong>Irregular hours and part-year workers.</strong> For leave years starting on or after 1 April 2024, holiday is 12.07% of the hours worked in each pay period ({ext('https://www.gov.uk/holiday-entitlement-rights/calculate-leave-entitlement', 'GOV.UK: calculate leave entitlement')}).",
            "<strong>Bank holidays.</strong> Employers can include bank holidays in the 5.6 weeks. A contract of \"20 days plus bank holidays\" gives 28 days in a year with 8 bank holidays.",
            "<strong>Starting or leaving part way through.</strong> Entitlement is worked out pro rata for the part of the leave year worked. Your contract and the GOV.UK guidance set how to round it.",
            f"<strong>Northern Ireland.</strong> Northern Ireland has its own guidance on {ext('https://www.nidirect.gov.uk/articles/holiday-entitlements', 'nidirect')}.",
        ]), alt=True),
        section("Holiday tracking in FlexDays", "In FlexDays", verdict("What you get", [
            "<strong>Allowances per leave type.</strong> Set annual leave, sick and any custom type with its own yearly allowance and carry-over limit.",
            "<strong>Part-time schedules and part days.</strong> Each employee follows a work schedule, and half days can be allowed per leave type.",
            "<strong>Bank holidays set automatically.</strong> Public holidays are applied by country and location and left out of leave balances and timesheets.",
            "<strong>Requests and approvals.</strong> Staff book holiday from their phone, managers approve in one tap, and everyone can see who's off.",
            "<strong>Hosted in the EU.</strong> FlexDays and its database are hosted in the European Union, and the privacy policy covers UK GDPR rights.",
        ], "Worth knowing", [
            "FlexDays doesn't work out statutory entitlement for you. Use the calculator above, then set each allowance to match your contracts.",
            "It doesn't build up holiday from hours worked at 12.07%.",
            "It doesn't run payroll or calculate holiday pay.",
        ])),
    ],
    "faq": [
        ("How many days holiday am I entitled to in the UK?", "Most workers are entitled to 5.6 weeks of paid holiday a year. For a 5-day week that is 28 days, which can include bank holidays. The statutory entitlement is capped at 28 days, so working 6 days a week still gives 28."),
        ("How much holiday do I get if I work 3 days a week?", "5.6 × 3 = 16.8 days a year. Part-time workers get the same 5.6 weeks as full-time staff, pro rata to the days they work."),
        ("How is holiday calculated for irregular hours?", "For irregular-hours and part-year workers, in leave years starting on or after 1 April 2024, holiday builds up at 12.07% of the hours worked in each pay period. 120 hours worked in a month earns 14.48 hours of holiday."),
        ("Are bank holidays included in the 28 days?", "They can be. Employers can include bank holidays in the statutory 5.6 weeks, so check the contract. England and Wales have 8 bank holidays in 2027."),
        ("How much holiday does someone get if they start part way through the year?", "Their entitlement is pro rata for the part of the leave year they work. For example, a full-time starter who works 6 months of the leave year gets about half of 28 days, which is 14 days."),
        ("Does FlexDays calculate holiday entitlement?", "FlexDays tracks the allowance you set for each leave type, with carry-over limits, part-time schedules, bank holidays and approvals. It doesn't work out the statutory minimum for you, so use the calculator, then set allowances to match your contracts. It is free for up to 10 employees."),
    ],
    "related": [("/staff-holiday-tracker", "Free staff holiday tracker (UK)"), ("/blog/uk-bank-holidays-2027", "UK bank holidays 2027"), ("/flexdays-vs-timetastic", "FlexDays vs Timetastic"), ("/hr-software-europe", "HR software for Europe"), ("/blog/ireland-public-holidays-2027", "Ireland public holidays 2027"), ("/free-leave-tracker", "Free leave tracker spreadsheet")],
}

# ── 3. Europe landing page
EU_ROWS = [
    ["European Union (minimum)", "At least 4 weeks", ext("https://eur-lex.europa.eu/eli/dir/2003/88/oj", "Working Time Directive, Art. 7")],
    ["United Kingdom", "5.6 weeks (28 days on a 5-day week)", ext("https://www.gov.uk/holiday-entitlement-rights", "GOV.UK")],
    ["Germany", "24 working days on a 6-day week (20 on a 5-day week)", ext("https://www.gesetze-im-internet.de/burlg/__3.html", "§ 3 BUrlG")],
    ["France", "2.5 working days a month, 30 a year (5 weeks)", ext("https://www.service-public.gouv.fr/particuliers/vosdroits/F2258", "Service-Public.fr")],
    ["Netherlands", "4 times the weekly working hours", ext("https://www.government.nl/themes/work/working-hours/taking-holiday-hours", "Government.nl")],
    ["Ireland", "4 working weeks", ext("https://www.citizensinformation.ie/en/employment/employment-rights-and-conditions/leave-and-holidays/annual-leave/", "Citizens Information")],
]
EU = {
    "slug": "hr-software-europe",
    "title": "Leave Management & Time Tracking Software for Europe | FlexDays",
    "desc": "Leave, attendance and time tracking for European companies. Hosted in the EU, with public holidays by country and region. Free for your first 10 employees.",
    "crumb": "HR software for Europe",
    "tag": "Europe",
    "h1": "Leave management and time tracking for European companies",
    "lede": "Annual leave, attendance, timesheets and time tracking in one app, hosted in the European Union, with public holidays and work weeks set by country and region.",
    "meta": f"Updated {UPDATED}. Written by the FlexDays team. Legal minimums are taken from each government's official pages, linked below. This page is a guide, not legal advice.",
    "short": "FlexDays is leave management, attendance, timesheets and time tracking in one app, <strong>hosted in the European Union (the Netherlands)</strong>. Public holidays are set automatically by country and location, each office keeps its own work week, and staff book leave and track time from the iPhone or Android app or the web. It is <strong>free for up to 10 employees</strong>, then <strong>$2 per employee per month</strong>, only for employees beyond 10. The app is in English and Arabic.",
    "sections": [
        section("Built for how European companies work", "Why FlexDays", bullets([
            "<strong>Your data stays in the EU.</strong> FlexDays and its database are hosted in the European Union (the Netherlands). Where a transfer is subject to EU or UK data protection law, it relies on safeguards such as the European Commission's standard contractual clauses, and the <a href=\"/privacy-policy\">privacy policy</a> covers your rights under the GDPR and UK GDPR. More on the <a href=\"/security\">security page</a>.",
            f"<strong>Working time records.</strong> The Court of Justice of the EU ruled in 2019 that member states must require employers to set up a system that measures each worker's daily working time ({ext('https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:62018CJ0055', 'Case C-55/18')}). FlexDays records attendance, clock in and out and timesheets, with Excel and CSV export. Country guides: <a href=\"/spain-working-time-register\">Spain</a> and <a href=\"/germany-working-time-recording\">Germany</a>.",
            "<strong>Public holidays by country and region.</strong> Holidays are applied automatically for each office, so a team in Munich, Paris and Dublin each gets the right days off, left out of leave balances and timesheets.",
            "<strong>Several countries in one company.</strong> Each location has its own work week, holidays and approval chain, and HR sees everyone in one calendar.",
            "<strong>Attendance with proof, not tracking.</strong> Arrivals are matched to your office locations and signed with the employee's phone and Face ID or fingerprint. Only the matched location is stored, never the exact position, and attendance is off until an Admin or HR turns it on.",
            "<strong>No trackers in the app.</strong> The FlexDays apps and web portal contain no advertising or analytics trackers.",
        ])),
        section("Minimum paid annual leave in Europe", "Leave rules", f"""    <p class="cp-intro reveal">Statutory minimums for a full-time worker. Contracts and collective agreements often give more; set each allowance in FlexDays to match yours.</p>
{table(["Country", "Minimum paid annual leave", "Source"], EU_ROWS)}""", alt=True),
        section("What FlexDays does for European teams", "In FlexDays", verdict("What you get", [
            "<strong>Leave management.</strong> Annual leave, sick and custom types with balances, accrual, carry-over limits and multi-level approvals.",
            "<strong>Attendance and time tracking.</strong> Arrive and Leave with location and Face ID or fingerprint proof, a one-tap timer, clock in and out with breaks, and timesheets connected to leave.",
            "<strong>Projects and reports.</strong> Time against projects and tasks, billable time, and attendance reports with Excel or CSV export.",
            "<strong>Company announcements and events</strong> for everyone, a location, a department or a team.",
            "<strong>Self-serve, public pricing.</strong> Free for 10 employees, then $2 per employee per month, billed by Paddle. Prices exclude VAT.",
        ], "Worth knowing", [
            "The app is in English and Arabic. German, French, Spanish and Dutch are not available yet.",
            "It doesn't run payroll. Export leave and timesheets to Excel or CSV for your payroll provider or accountant.",
            "It doesn't check your policies against each country's labour law; you set allowances and rules to match your contracts.",
        ])),
        section("FlexDays pricing for European companies", "Pricing", table(["Team size", "FlexDays per month"], [
            ["Up to 10 employees", "Free, no time limit"], ["25 employees", "$30"], ["50 employees", "$80"], ["100 employees", "$180"]], good_col=1)
            + '\n    <p class="cp-foot reveal">Only employees beyond 10 are charged, at $2 each per month. Every company gets its first 30 days free at any size. Prices are in US dollars and exclude VAT.</p>', alt=True),
    ],
    "faq": [
        ("Is FlexDays GDPR compliant?", "FlexDays and its database are hosted in the European Union (the Netherlands), transfers subject to EU or UK data protection law rely on safeguards such as standard contractual clauses, and the privacy policy explains your rights under the GDPR and UK GDPR. Each company's data is separated inside the database, and the apps contain no advertising or analytics trackers."),
        ("Where is FlexDays data stored?", "In the European Union. FlexDays and its database are hosted by Railway in the Netherlands. The privacy policy lists every provider that processes data and where."),
        ("Does FlexDays have public holidays for European countries?", "Yes. Public holidays are set automatically by country and location, so each office gets its own days off, and they are left out of leave balances and timesheets."),
        ("Do European employers have to record working time?", "In its 2019 ruling in case C-55/18, the Court of Justice of the EU said member states must require employers to set up a system that measures each worker's daily working time. How that applies depends on each country's law. FlexDays records attendance, clock in and out and timesheets with export."),
        ("Is FlexDays available in German or French?", "Not yet. The app is in English and Arabic today."),
        ("How much does FlexDays cost in Europe?", "The same as everywhere outside Egypt: free for up to 10 employees, then $2 per employee per month, only for employees beyond 10. Prices exclude VAT."),
    ],
    "related": [("/spain-working-time-register", "Spain working time register"), ("/germany-working-time-recording", "Germany working time recording"), ("/attendance-tracking-software", "Attendance tracking software"), ("/blog/germany-public-holidays-2027", "Germany public holidays 2027"), ("/blog/france-public-holidays-2027", "France public holidays 2027"), ("/blog/netherlands-public-holidays-2027", "Netherlands public holidays 2027"), ("/blog/ireland-public-holidays-2027", "Ireland public holidays 2027"), ("/blog/uk-bank-holidays-2027", "UK bank holidays 2027"), ("/holiday-entitlement-calculator", "UK holiday entitlement calculator"), ("/security", "Security")],
}


# ────────────────────────────────────────────── holiday posts (template: blog/uk-bank-holidays-2027.html)
BTPL = (ROOT / "blog/uk-bank-holidays-2027.html").read_text(encoding="utf-8")
D = lambda m, d: dt.date(2027, m, d)


def row(date, name, note=None, badge=("b-ok", "Confirmed")):
    cls, txt = badge
    n = f'<span class="hnote">{note}</span>' if note else ""
    return (f'<tr><td class="date">{date.day} {date.strftime("%b")}</td><td class="day">{date.strftime("%a")}</td>'
            f'<td><span class="hname">{name}</span>{n}<span class="badge mob {cls}">{txt}</span></td>'
            f'<td class="st"><span class="badge {cls}">{txt}</span></td></tr>')


WEEKEND = ("b-obs", "On a weekend")
REGIONAL = ("b-obs", "Some regions")


def htable(rows, col="Public holiday"):
    return ('<div class="tablewrap"><table><thead><tr><th>Date</th><th>Day</th><th>' + col +
            '</th><th class="st">Status</th></tr></thead><tbody>\n' + "\n".join(rows) + "\n</tbody></table></div>")


def breaks(items):
    return '  <div class="breaks">\n' + "\n".join(
        f'    <div class="brk"><b>{a}</b><span class="len" style="display:inline;float:right;margin:0">{n}</span><span>{b}</span></div>'
        for a, n, b in items) + "\n  </div>"


def know(cards):
    return '  <div class="know">\n' + "\n".join(f'    <div class="kcard"><h3>{h}</h3><p>{p}</p></div>' for h, p in cards) + "\n  </div>"


POSTS = [
    {
        "slug": "germany-public-holidays-2027", "flag": "🇩🇪", "country": "Germany",
        "title": "Germany Public Holidays 2027: Feiertage by State & Bridge Days",
        "headline": "Germany Public Holidays 2027: Nationwide and State Holidays",
        "desc": "All German public holidays (Feiertage) for 2027: the 9 nationwide days, holidays by state, why 4 fall on a weekend, and the best bridge days to book.",
        "h1": 'Germany public holidays 2027:<br /><span class="grad">nationwide and by state.</span>',
        "lede": "The 9 public holidays in every German state, the extra days by state, and the bridge days (Brückentage) that turn a few days of leave into a long break.",
        "src": "Dates from the Federal Ministry of the Interior and state holiday laws",
        "cta": 'Running leave for a team in Germany? <a href="/hr-software-europe">See FlexDays for European companies</a> or <a href="https://portal.flexdays.app/register">start free</a>.',
        "stats": [("9", "nationwide public holidays"), ("4", "fall on a weekend in 2027"), ("Up to 14", "with state holidays")],
        "body": lambda: f"""  <h2>Nationwide public holidays in Germany 2027</h2>
  <p>These 9 days are public holidays in all 16 states. Germany doesn't move a holiday that falls on a weekend, and in 2027 four of them do.</p>
{htable([row(D(1,1),"New Year's Day (Neujahr)"), row(D(3,26),"Good Friday (Karfreitag)"), row(D(3,29),"Easter Monday (Ostermontag)"), row(D(5,1),"Labour Day (Tag der Arbeit)",badge=WEEKEND), row(D(5,6),"Ascension Day (Christi Himmelfahrt)"), row(D(5,17),"Whit Monday (Pfingstmontag)"), row(D(10,3),"German Unity Day (Tag der Deutschen Einheit)",badge=WEEKEND), row(D(12,25),"Christmas Day (1. Weihnachtstag)",badge=WEEKEND), row(D(12,26),"St Stephen's Day (2. Weihnachtstag)",badge=WEEKEND)])}

  <h2>Public holidays by state in 2027</h2>
  <p>Each state sets its own extra holidays in its holiday law. Some only apply in parts of a state.</p>
{htable([row(D(1,6),"Epiphany (Heilige Drei Könige)","Baden-Württemberg, Bavaria, Saxony-Anhalt",REGIONAL), row(D(3,8),"International Women's Day (Frauentag)","Berlin, Mecklenburg-Vorpommern",REGIONAL), row(D(5,27),"Corpus Christi (Fronleichnam)","Baden-Württemberg, Bavaria, Hesse, North Rhine-Westphalia, Rhineland-Palatinate, Saarland; parts of Saxony and Thuringia",REGIONAL), row(D(8,15),"Assumption Day (Mariä Himmelfahrt)","Saarland; parts of Bavaria; falls on a Sunday",WEEKEND), row(D(9,20),"World Children's Day (Weltkindertag)","Thuringia",REGIONAL), row(D(10,31),"Reformation Day (Reformationstag)","Brandenburg, Bremen, Hamburg, Lower Saxony, Mecklenburg-Vorpommern, Saxony, Saxony-Anhalt, Schleswig-Holstein, Thuringia; falls on a Sunday",WEEKEND), row(D(11,1),"All Saints' Day (Allerheiligen)","Baden-Württemberg, Bavaria, North Rhine-Westphalia, Rhineland-Palatinate, Saarland",REGIONAL), row(D(11,17),"Day of Repentance and Prayer (Buß- und Bettag)","Saxony",REGIONAL)], col="State holiday")}
  <p class="note">The nationwide days come from the {ext('https://www.bmi.bund.de/EN/topics/constitution/state-symbols/national-holidays/national-holidays-node.html','Federal Ministry of the Interior')}; all other holidays are set by each state. Augsburg also has the Augsburger Friedensfest on 8 August, a Sunday in 2027.</p>
  <div class="tip app-tip"><p>🗓️ <b>Offices in several German states?</b> FlexDays sets public holidays by country and location, so each office gets its own days off. Free for your first 10 employees.</p><a class="btn btn-primary" href="https://portal.flexdays.app/register">Start free</a></div>

  <h2>Bridge days (Brückentage) in 2027</h2>
  <p>If you work Monday to Friday, these days of leave give the longest breaks.</p>
{breaks([("Tue 30 Mar – Fri 2 Apr","10 days off","Book 4 days after Easter: off from Fri 26 Mar to Sun 4 Apr"), ("Fri 7 May","4 days off","Book 1 day after Ascension: off from Thu 6 to Sun 9 May"), ("Tue 18 – Fri 21 May","9 days off","Book 4 days after Whit Monday: off from Sat 15 to Sun 23 May"), ("Fri 28 May","4 days off","In states with Corpus Christi: off from Thu 27 to Sun 30 May"), ("Tue 2 – Fri 5 Nov","9 days off","In states with All Saints' Day: off from Sat 30 Oct to Sun 7 Nov"), ("Mon 27 – Fri 31 Dec","9 days off","Book 5 days: off from Sat 25 Dec to Sun 2 Jan 2028")])}

  <h2>What employers in Germany should know</h2>
{know([("Holidays follow the place of work", "Which state holidays apply depends on where the employee works, not where the company is registered. A company with offices in Munich and Hamburg has different holidays in each."), ("Minimum leave is 20 days on a 5-day week", f"The Federal Leave Act (BUrlG) sets at least 24 working days on a 6-day week, which is 20 days for a 5-day week ({ext('https://www.gesetze-im-internet.de/burlg/__3.html','§ 3 BUrlG')}). Public holidays don't count towards it."), ("2027 has few weekday holidays", "With 1 May, 3 October and both Christmas days on a weekend, 2027 has only 5 nationwide holidays on weekdays, so expect more leave requests around Easter, Ascension and Whitsun."), ("Record working time", f"The Court of Justice of the EU ruled in 2019 that employers need a system to measure daily working time ({ext('https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:62018CJ0055','Case C-55/18')}). Keep attendance and timesheets in one place.")])}
""",
        "faq": [("How many public holidays does Germany have in 2027?", "Germany has 9 public holidays in every state. Depending on the state, there are up to 5 more, such as Corpus Christi, All Saints' Day or Reformation Day. In 2027, 4 of the 9 nationwide holidays fall on a weekend."), ("When is Easter 2027 in Germany?", "Good Friday is 26 March 2027 and Easter Monday is 29 March 2027. Both are public holidays in every state."), ("Are public holidays moved if they fall on a weekend in Germany?", "No. In Germany a public holiday that falls on a Saturday or Sunday is not moved to a weekday. In 2027 that affects 1 May, 3 October, 25 December and 26 December."), ("Which states have the most public holidays?", "Bavaria and Baden-Württemberg have some of the most, with Epiphany, Corpus Christi and All Saints' Day on top of the 9 nationwide days, and parts of Bavaria also have Assumption Day."), ("How can HR track German public holidays by state?", 'Use a leave tracker that sets holidays by location. <a href="/hr-software-europe">FlexDays</a> applies public holidays by country and location and leaves them out of leave balances and timesheets. It is free for up to 10 employees.')],
    },
    {
        "slug": "france-public-holidays-2027", "flag": "🇫🇷", "country": "France",
        "title": "France Public Holidays 2027: Jours Fériés & Ponts",
        "headline": "France Public Holidays 2027: Jours Fériés and Bridge Days",
        "desc": "All French public holidays (jours fériés) for 2027: the 11 dates, the extra days in Alsace-Moselle, the 4 that fall on a weekend, and the best ponts to book.",
        "h1": 'France public holidays 2027:<br /><span class="grad">jours fériés and ponts.</span>',
        "lede": "The 11 jours fériés in France in 2027, the extra days in Alsace and Moselle, and the bridge days (ponts) worth booking.",
        "src": "Dates from Service-Public.fr",
        "cta": 'Running leave for a team in France? <a href="/hr-software-europe">See FlexDays for European companies</a> or <a href="https://portal.flexdays.app/register">start free</a>.',
        "stats": [("11", "jours fériés"), ("4", "fall on a weekend in 2027"), ("13", "in Alsace-Moselle")],
        "body": lambda: f"""  <h2>Public holidays in France 2027</h2>
  <p>France has 11 jours fériés. A holiday that falls on a weekend is not moved, and in 2027 four of them do.</p>
{htable([row(D(1,1),"New Year's Day (Jour de l'an)"), row(D(3,29),"Easter Monday (Lundi de Pâques)"), row(D(5,1),"Labour Day (Fête du Travail)",badge=WEEKEND), row(D(5,6),"Ascension Day (Ascension)"), row(D(5,8),"Victory in Europe Day (Victoire 1945)",badge=WEEKEND), row(D(5,17),"Whit Monday (Lundi de Pentecôte)","Often the solidarity day (journée de solidarité)"), row(D(7,14),"Bastille Day (Fête nationale)"), row(D(8,15),"Assumption Day (Assomption)",badge=WEEKEND), row(D(11,1),"All Saints' Day (Toussaint)"), row(D(11,11),"Armistice Day (Armistice 1918)"), row(D(12,25),"Christmas Day (Noël)",badge=WEEKEND)])}

  <h2>Alsace and Moselle</h2>
  <p>The Bas-Rhin, Haut-Rhin and Moselle departments have two more holidays.</p>
{htable([row(D(3,26),"Good Friday (Vendredi saint)","In towns with a Protestant or mixed church",REGIONAL), row(D(12,26),"St Stephen's Day (Saint-Étienne)","Falls on a Sunday",WEEKEND)])}
  <p class="note">Dates and rules come from {ext('https://www.service-public.gouv.fr/particuliers/vosdroits/F2405','Service-Public.fr: jours fériés et ponts')}.</p>
  <div class="tip app-tip"><p>🗓️ <b>Keep jours fériés and congés payés in one calendar.</b> Your team books leave from their phone and balances update themselves. Free for your first 10 employees.</p><a class="btn btn-primary" href="https://portal.flexdays.app/register">Start free</a></div>

  <h2>Ponts (bridge days) in 2027</h2>
  <p>If you work Monday to Friday, these days of leave give the longest breaks.</p>
{breaks([("Tue 30 Mar – Fri 2 Apr","9 days off","Book 4 days after Easter Monday: off from Sat 27 Mar to Sun 4 Apr"), ("Fri 7 May","4 days off","The Ascension pont: off from Thu 6 to Sun 9 May"), ("Mon 12 – Tue 13 Jul","5 days off","Book 2 days: off from Sat 10 to Wed 14 Jul"), ("Tue 2 – Fri 5 Nov","9 days off","Book 4 days after All Saints' Day: off from Sat 30 Oct to Sun 7 Nov"), ("Fri 12 Nov","4 days off","The Armistice pont: off from Thu 11 to Sun 14 Nov")])}

  <h2>What employers in France should know</h2>
{know([("Only 1 May must be a day off", "Of the 11 jours fériés, only 1 May is a compulsory day off for all employees. Whether the other days are worked depends on the collective agreement or the employer. In 2027, 1 May is a Saturday."), ("Five weeks of paid leave", f"Employees earn 2.5 working days (jours ouvrables) of paid leave per month, 30 a year, which is 5 weeks ({ext('https://www.service-public.gouv.fr/particuliers/vosdroits/F2258','Service-Public.fr')})."), ("Plan for the ponts", "The Ascension and Armistice ponts both fall on Fridays in 2027. Decide early whether the company closes or staff book leave, so requests don't pile up."), ("Record working time", f"The Court of Justice of the EU ruled in 2019 that employers need a system to measure daily working time ({ext('https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:62018CJ0055','Case C-55/18')}).")])}
""",
        "faq": [("How many public holidays are there in France in 2027?", "France has 11 jours fériés in 2027, and 13 in Alsace and Moselle. Four of them fall on a weekend: 1 May, 8 May, 15 August and 25 December."), ("When is Easter Monday 2027 in France?", "Easter Monday is 29 March 2027. Good Friday, 26 March, is a holiday only in Alsace and Moselle."), ("Are public holidays moved if they fall on a weekend in France?", "No. A jour férié that falls on a Saturday or Sunday is not moved to a weekday."), ("Is Whit Monday a day off in France?", "Whit Monday, 17 May 2027, is a public holiday, but many companies use it as the solidarity day (journée de solidarité), which is worked. Check your collective agreement."), ("How can HR track jours fériés and leave together?", 'Use a leave tracker that sets public holidays by location. <a href="/hr-software-europe">FlexDays</a> applies them automatically and leaves them out of leave balances and timesheets. It is free for up to 10 employees.')],
    },
    {
        "slug": "netherlands-public-holidays-2027", "flag": "🇳🇱", "country": "Netherlands",
        "title": "Netherlands Public Holidays 2027: Feestdagen & King's Day",
        "headline": "Netherlands Public Holidays 2027: Dates and Days Off",
        "desc": "All Dutch public holidays (feestdagen) for 2027: King's Day on Tuesday 27 April, Liberation Day, Ascension, and the best days to book for a long break.",
        "h1": 'Netherlands public holidays 2027:<br /><span class="grad">feestdagen and days off.</span>',
        "lede": "The official Dutch public holidays in 2027, which ones usually mean a day off, and the days of leave that give the longest breaks.",
        "src": "Dates from the Algemene termijnenwet",
        "cta": 'Running leave for a team in the Netherlands? <a href="/hr-software-europe">See FlexDays for European companies</a> or <a href="https://portal.flexdays.app/register">start free</a>.',
        "stats": [("11", "official holidays incl. Sundays"), ("7", "on weekdays in 2027"), ("27 Apr", "King's Day, a Tuesday")],
        "body": lambda: f"""  <h2>Public holidays in the Netherlands 2027</h2>
  <p>These are the generally recognised public holidays (algemeen erkende feestdagen). Christmas 2027 falls on a weekend.</p>
{htable([row(D(1,1),"New Year's Day (Nieuwjaarsdag)"), row(D(3,26),"Good Friday (Goede Vrijdag)","A day off only in some collective agreements",REGIONAL), row(D(3,28),"Easter Sunday (Eerste Paasdag)",badge=WEEKEND), row(D(3,29),"Easter Monday (Tweede Paasdag)"), row(D(4,27),"King's Day (Koningsdag)"), row(D(5,5),"Liberation Day (Bevrijdingsdag)","A day off depends on the collective agreement",REGIONAL), row(D(5,6),"Ascension Day (Hemelvaartsdag)"), row(D(5,16),"Whit Sunday (Eerste Pinksterdag)",badge=WEEKEND), row(D(5,17),"Whit Monday (Tweede Pinksterdag)"), row(D(12,25),"Christmas Day (Eerste Kerstdag)",badge=WEEKEND), row(D(12,26),"Boxing Day (Tweede Kerstdag)",badge=WEEKEND)])}
  <p class="note">The list comes from {ext('https://wetten.overheid.nl/BWBR0002448','Article 3 of the Algemene termijnenwet')}. Whether a holiday is a paid day off is set in the collective agreement (cao) or the employment contract.</p>
  <div class="tip app-tip"><p>🗓️ <b>Keep feestdagen and leave in one calendar.</b> Your team requests leave from their phone and balances update themselves. Free for your first 10 employees.</p><a class="btn btn-primary" href="https://portal.flexdays.app/register">Start free</a></div>

  <h2>How to get more time off in 2027</h2>
  <p>If you work Monday to Friday, book these days around the holidays.</p>
{breaks([("Tue 30 Mar – Fri 2 Apr","9 days off","Book 4 days after Easter: off from Sat 27 Mar to Sun 4 Apr, or 10 days if Good Friday is off"), ("Mon 26 Apr","4 days off","Book 1 day before King's Day: off from Sat 24 to Tue 27 Apr"), ("Mon 3 – Fri 7 May","9 days off","Book up to 4 days around Liberation Day and Ascension: off from Sat 1 to Sun 9 May"), ("Tue 18 – Fri 21 May","9 days off","Book 4 days after Whit Monday: off from Sat 15 to Sun 23 May")])}

  <h2>What employers in the Netherlands should know</h2>
{know([("A day off depends on the cao", "Public holidays are recognised by law, but whether staff get them off and paid is set in the collective agreement or the contract. Liberation Day and Good Friday are the usual differences."), ("Minimum leave is 4 times the weekly hours", f"Employees are entitled to at least 4 times the hours they work per week, so 160 hours for a 40-hour week ({ext('https://www.government.nl/themes/work/working-hours/taking-holiday-hours','Government.nl')})."), ("May 2027 is busy", "Liberation Day on Wednesday 5 May and Ascension on Thursday 6 May sit in the same week, so expect several people to ask for the same days."), ("Record working time", f"The Court of Justice of the EU ruled in 2019 that employers need a system to measure daily working time ({ext('https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:62018CJ0055','Case C-55/18')}).")])}
""",
        "faq": [("When is King's Day 2027?", "King's Day (Koningsdag) is Tuesday 27 April 2027."), ("Is Liberation Day a day off in 2027?", "Liberation Day, Wednesday 5 May 2027, is an official public holiday, but whether it is a day off depends on your collective agreement or contract. Many give it off only every 5 years."), ("Is Good Friday a public holiday in the Netherlands?", "Good Friday, 26 March 2027, is treated like a public holiday for legal deadlines, but it is a day off only if your collective agreement or contract says so."), ("How much annual leave do Dutch employees get?", "At least 4 times the weekly working hours, so 20 days for a full-time 5-day week. Many collective agreements give more."), ("How can HR track Dutch holidays and leave together?", 'Use a leave tracker that sets public holidays by location. <a href="/hr-software-europe">FlexDays</a> applies them automatically and leaves them out of leave balances and timesheets. It is free for up to 10 employees.')],
    },
    {
        "slug": "ireland-public-holidays-2027", "flag": "🇮🇪", "country": "Ireland",
        "title": "Ireland Public Holidays 2027: Bank Holiday Dates & Rights",
        "headline": "Ireland Public Holidays 2027: All 10 Bank Holidays",
        "desc": "All 10 Irish public holidays for 2027, from St Brigid's Day on 1 February to Christmas on a weekend, what employees are entitled to, and the best days to book.",
        "h1": 'Ireland public holidays 2027:<br /><span class="grad">all 10 bank holidays.</span>',
        "lede": "Every public holiday in Ireland in 2027, what happens when one falls on a weekend, and the days of leave that give the longest breaks.",
        "src": "Dates from Citizens Information",
        "cta": 'Running leave for a team in Ireland? <a href="/hr-software-europe">See FlexDays for European companies</a> or <a href="https://portal.flexdays.app/register">start free</a>.',
        "stats": [("10", "public holidays"), ("6", "fall on a Monday"), ("2", "fall on a weekend")],
        "body": lambda: f"""  <h2>Public holidays in Ireland 2027</h2>
{htable([row(D(1,1),"New Year's Day"), row(D(2,1),"St Brigid's Day","First Monday in February"), row(D(3,17),"St Patrick's Day"), row(D(3,29),"Easter Monday"), row(D(5,3),"May bank holiday"), row(D(6,7),"June bank holiday"), row(D(8,2),"August bank holiday"), row(D(10,25),"October bank holiday"), row(D(12,25),"Christmas Day",badge=WEEKEND), row(D(12,26),"St Stephen's Day",badge=WEEKEND)])}
  <p class="note">Dates come from {ext('https://www.citizensinformation.ie/en/employment/employment-rights-and-conditions/leave-and-holidays/public-holidays/','Citizens Information: public holidays')}. Good Friday, 26 March, is not a public holiday in Ireland.</p>
  <div class="tip app-tip"><p>🗓️ <b>Keep bank holidays and annual leave in one calendar.</b> Your team books leave from their phone and balances update themselves. Free for your first 10 employees.</p><a class="btn btn-primary" href="https://portal.flexdays.app/register">Start free</a></div>

  <h2>How to get more time off in 2027</h2>
  <p>If you work Monday to Friday, book these days around the bank holidays.</p>
{breaks([("Tue 2 – Fri 5 Feb","9 days off","Book 4 days after St Brigid's Day: off from Sat 30 Jan to Sun 7 Feb"), ("Thu 18 – Fri 19 Mar","5 days off","Book 2 days after St Patrick's Day: off from Wed 17 to Sun 21 Mar"), ("Tue 30 Mar – Fri 2 Apr","9 days off","Book 4 days after Easter Monday: off from Sat 27 Mar to Sun 4 Apr"), ("Tue 8 – Fri 11 Jun","9 days off","Book 4 days after the June bank holiday: off from Sat 5 to Sun 13 Jun"), ("Tue 3 – Fri 6 Aug","9 days off","Book 4 days after the August bank holiday: off from Sat 31 Jul to Sun 8 Aug")])}

  <h2>What employers in Ireland should know</h2>
{know([("What employees get on a public holiday", "An employee who qualifies gets one of: a paid day off on the day, a paid day off within a month, an extra day of annual leave, or an extra day's pay. They can ask at least 21 days before which one applies."), ("Christmas 2027 falls on a weekend", "Christmas Day and St Stephen's Day are a Saturday and a Sunday. Employees still get the benefit for both, but there is no automatic right to the next working day off, so decide early what you'll give."), ("Part-time staff qualify after 40 hours", "Full-time workers qualify straight away. Part-time workers qualify once they have worked 40 hours in the previous 5 weeks."), ("Minimum leave is 4 working weeks", f"Most employees are entitled to 4 working weeks of annual leave a year ({ext('https://www.citizensinformation.ie/en/employment/employment-rights-and-conditions/leave-and-holidays/annual-leave/','Citizens Information')}). Public holidays are on top.")])}
""",
        "faq": [("How many public holidays are there in Ireland in 2027?", "Ireland has 10 public holidays in 2027. Six fall on a Monday, and Christmas Day and St Stephen's Day fall on a weekend."), ("When is St Brigid's Day bank holiday 2027?", "Monday 1 February 2027. The holiday is the first Monday in February, or 1 February if that is a Friday."), ("Is Good Friday a public holiday in Ireland?", "No. Good Friday, 26 March 2027, is not a public holiday. Easter Monday, 29 March, is."), ("What happens when a public holiday falls on a weekend in Ireland?", "Employees still get the public holiday benefit, but there is no automatic legal right to the next working day off. The employer gives one of the options: a paid day off within a month, an extra day of annual leave or an extra day's pay."), ("How can HR track Irish bank holidays and leave together?", 'Use a leave tracker that sets public holidays by location. <a href="/hr-software-europe">FlexDays</a> applies them automatically and leaves them out of leave balances and timesheets. It is free for up to 10 employees.')],
    },
]

POST_LINKS = [("germany-public-holidays-2027", "🇩🇪 Germany"), ("france-public-holidays-2027", "🇫🇷 France"), ("netherlands-public-holidays-2027", "🇳🇱 Netherlands"), ("ireland-public-holidays-2027", "🇮🇪 Ireland")]


def build_post(p):
    s = BTPL
    url = f"{SITE}/blog/{p['slug']}"
    old_url = f"{SITE}/blog/uk-bank-holidays-2027"
    head = s[:s.index("<main>")]
    old_title = re.search(r"<title>(.*?)</title>", head).group(1)
    old_desc = re.search(r'<meta name="description" content="(.*?)"', head).group(1)
    t, d = escape(p["title"]), escape(p["desc"])
    head = head.replace('<html lang="en-GB">', '<html lang="en">').replace(old_title, t).replace(old_desc, d).replace(old_url, url)
    head = head.replace('/blog/uk-bank-holidays-2027"', f'/blog/{p["slug"]}"')
    head = re.sub(r'"headline": "[^"]*"', f'"headline": "{p["headline"]}"', head)
    head = head.replace('"datePublished": "2026-12-15", "dateModified": "2026-12-15"', f'"datePublished": "{TODAY}", "dateModified": "{TODAY}"')
    head = re.sub(r'("name": )"UK bank holidays 2027"', rf'\1"{p["country"]} public holidays 2027"', head)
    # FAQ JSON-LD
    faqld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in p["faq"]]}, ensure_ascii=False)
    head, n = re.subn(r'\{"@context":\s*"https://schema.org",\s*"@type":\s*"FAQPage".*?\}\]\}', lambda m: faqld, head, flags=re.S)
    assert n == 1, p["slug"] + ": FAQ JSON-LD not found"
    assert "uk-bank-holidays" not in head and "UK bank" not in head and "GOV.UK" not in head, p["slug"] + " head still mentions the UK"
    stats = "\n".join(f'    <div class="stat"><b>{b}</b><span>{x}</span></div>' for b, x in p["stats"])
    faq = "\n".join(f'      <details{" open" if i == 0 else ""}><summary>{q}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(p["faq"]))
    others = [(f"/blog/{sl}", f"{lab} public holidays 2027") for sl, lab in POST_LINKS if sl != p["slug"]]
    xlinks = ", ".join(f'<a href="{h}">{x}</a>' for h, x in others)
    main = f"""<main>
<header class="hero"><div class="narrow">
  <div class="crumbs"><a href="/">Home</a> › <a href="/blog/">Blog</a> › {p["country"]} public holidays 2027</div>
  <span class="eyebrow">{p["flag"]} Public holidays 2027</span>
  <h1>{p["h1"]}</h1>
  <p class="lede">{p["lede"]}</p>
  <p class="meta">By the FlexDays team · Last updated {UPDATED} · {p["src"]}</p>
  <p class="hero-cta">{p["cta"]}</p>
  <div class="stats">
{stats}
  </div>
</div></header>

<article><div class="narrow">
{p["body"]()}
  <div class="tip"><p>📋 <b>Still using a spreadsheet for annual leave?</b> Get our free leave tracker with automatic balances.</p><a class="btn btn-primary" href="/free-leave-tracker">Get the free tracker</a></div>
  <p class="xlinks">Managing leave across Europe? See <a href="/hr-software-europe">FlexDays for European companies</a>, hosted in the EU. More 2027 holidays: {xlinks} and the <a href="/blog/uk-bank-holidays-2027">UK</a>. Recording working hours? Read the rules for <a href="/germany-working-time-recording">Germany</a> and <a href="/spain-working-time-register">Spain</a>.</p>

  <h2>Frequently asked questions</h2>
  <div class="faq">

{faq}
  </div>
  <p class="note" style="margin-top:22px">This guide is for planning only and isn't legal advice. Holiday rules can change, so confirm dates with official sources before you rely on them.</p>
</div></article>
"""
    tail = s[s.index('<section class="band">'):]
    tail = tail.replace('<a href="/staff-holiday-tracker" class="btn btn-ghost">See how it works</a>', '<a href="/hr-software-europe" class="btn btn-ghost">See how it works</a>')
    tail = tail.replace("<h2>Stop tracking staff holiday by hand</h2>", "<h2>Stop tracking leave by hand</h2>")
    tail = tail.replace("FlexDays keeps bank holidays, annual leave and timesheets in one place", "FlexDays keeps public holidays, annual leave and timesheets in one place")
    tail = tail.replace("<li>📱 Holiday requests in seconds</li>", "<li>📱 Leave requests in seconds</li><li>🇪🇺 Hosted in the EU</li>")
    for sl, _ in POST_LINKS:  # the UK template already links the EU posts; drop them, then add the right set
        tail = re.sub(r'\n\s*<a class="rcard" href="/blog/' + sl + r'">.*?</a>', "", tail)
    cards = "".join(f'\n    <a class="rcard" href="/blog/{sl}">{lab} public holidays 2027<span>Full list, long weekends &amp; HR rules</span></a>' for sl, lab in POST_LINKS if sl != p["slug"])
    cards += '\n    <a class="rcard" href="/blog/uk-bank-holidays-2027">🇬🇧 UK bank holidays 2027<span>Full list, long weekends &amp; HR rules</span></a>'
    tail = tail.replace('  <div class="rgrid">\n', '  <div class="rgrid">\n' + cards, 1)
    out = head + main + "\n" + tail
    assert "—" not in out[out.index("<body"):].replace("–", ""), p["slug"] + ": em dash"
    (ROOT / f"blog/{p['slug']}.html").write_text(out, encoding="utf-8")
    return f"blog/{p['slug']}.html"


if __name__ == "__main__":
    for p in (PTO, UK, EU):
        print("wrote", build_tool(p))
    for p in POSTS:
        print("wrote", build_post(p))
