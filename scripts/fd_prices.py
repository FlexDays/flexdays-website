"""Marks FlexDays' own prices on comparison pages so the Worker can show each country its own price.

Pages say FlexDays' standard prices ($2 per employee, (employees - 10) x $2 a month). Each FlexDays amount is wrapped as
<span class="fd-price" data-usd="30">$30</span>; worker/index.js swaps only those spans for EGP when the visitor is in
Egypt, so competitor prices on the same page are never touched. Never write another country's price into a page.

    python3 scripts/fd_prices.py page.html ar/page.html   # (re)mark pages in place
"""
import re
import sys

SPAN = re.compile(r'<span class="fd-price" data-usd="\d+">(\$\d+)</span>')
AMOUNT = r'\$(\d+)(?![\d,]|\.\d)'


def wrap(m):
    return f'<span class="fd-price" data-usd="{m.group(1)}">${m.group(1)}</span>'


VENDORS = re.compile(r'Gusto|BambooHR|Zoho|Connecteam|Factorial|Toggl|Clockify|Harvest|Hubstaff|TimeCamp|Jibble|Homebase|'
                     r'QuickBooks|Deputy|LeaveBoard|Timetastic|Vacation Tracker|Daftra|Bayzat|Jisr|ZenHR|When I Work|Keka|greytHR|'
                     r'Darwinbox|Zimyo|Justworks|Rippling|دفترة|بيزات|جسر')
BLOCK = re.compile(r'<(?:/?p|/?li|/?td|/?th|/?tr|/?h\d|/?div|summary|/summary|details)\b[^>]*>|(?<=[.!?؟])\s')


def mark(body):
    body = SPAN.sub(r'\1', body)  # idempotent: start from plain amounts
    # 1. Every amount in a FlexDays table cell
    body = re.sub(r'(<t[dh] class="cmp-good">)(.*?)(</t[dh]>)',
                  lambda m: m.group(1) + re.sub(AMOUNT, wrap, m.group(2)) + m.group(3), body, flags=re.S)
    # 2. The per-employee price and the cost formula (competitors' $2 prices are per user or per person, never per employee)
    body = re.sub(r'(?<!">)\$(2)(?![\d,]|\.\d)(?=(?:\u200f|\s)*(?:per employee|/employee|each per month|لكل موظف))', wrap, body)
    body = re.sub(r'(?<=× )\$(\d+)(?![\d,]|\.\d)', wrap, body)
    body = re.sub(r'(?<!">)\$(\d+)(?![\d,]|\.\d)(?= a month with FlexDays)', wrap, body)
    # 3. Any other amount whose sentence names FlexDays closer before it than any other vendor
    #    ("FlexDays costs $30 a month for 25, while BambooHR is $250": only $30 is FlexDays').
    out, last = [], 0
    for m in re.finditer(r'(?<!">)' + AMOUNT, body):
        if body.rfind('<', 0, m.start()) > body.rfind('>', 0, m.start()):
            continue  # inside a tag
        window = body[max(0, m.start() - 400):m.start()]
        cuts = [c.end() for c in BLOCK.finditer(window)]
        clause = re.sub(r'<[^>]+>', '', window[cuts[-1]:] if cuts else window)
        fd = clause.rfind('FlexDays')
        rivals = [v.start() for v in VENDORS.finditer(clause)]
        after = re.sub(r'<[^>]+>', '', body[m.end():m.end() + 120])[:40]
        if VENDORS.search(re.split(r'[.;؛,،]|\$', after)[0]):
            continue  # "$250 with BambooHR", "$175 for Timetastic": the amount belongs to the vendor named right after it
        if fd >= 0 and fd > max(rivals, default=-1):
            out.append(body[last:m.start()] + wrap(m)); last = m.end()
    return ''.join(out) + body[last:]


def mark_file(path):
    html = open(path, encoding='utf-8').read()
    i = html.index('<body')
    out = html[:i] + mark(html[i:])
    if out != html:
        open(path, 'w', encoding='utf-8').write(out)
    return out.count('class="fd-price"')


if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(p, mark_file(p))
