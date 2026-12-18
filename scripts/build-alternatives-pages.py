#!/usr/bin/env python3
"""Builds the "Best [X] alternatives (2027)" pages (English, plus Arabic for the MENA ones).

    python3 scripts/build-alternatives-pages.py

Content lives in scripts/alternatives_data_en.py and scripts/alternatives_data_ar.py. The page shell (head, CSS, nav,
footer, scripts) and the shared helpers come from build-best-of-pages.py, so these pages look and behave like the
"best of" pages. Differences: a "Why people switch" section after the hero, a trademark line under the sources,
and pages that exist only in English drop the Arabic hreflang and point the language menu at /ar/.
Re-run after editing the data files, then run scripts/build-llms-full.mjs.
"""
import html
import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
spec = importlib.util.spec_from_file_location("best_of", HERE / "build-best-of-pages.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
import alternatives_data_en as EN  # noqa: E402
import alternatives_data_ar as AR  # noqa: E402

B.PUBLISHED = "2026-12-18"
B.MODIFIED = "2026-12-18"
B.VENDOR_URLS.update({
    "When I Work": "https://wheniwork.com/", "Keka": "https://www.keka.com/", "greytHR": "https://www.greythr.com/",
    "Darwinbox": "https://darwinbox.com/", "Zimyo": "https://www.zimyo.com/", "ZenHR": "https://www.zenhr.com/",
    "Bayzat": "https://www.bayzat.com/", "Jisr": "https://www.jisr.net/", "Daftra": "https://www.daftra.com/",
    "QuickBooks Payroll": "https://quickbooks.intuit.com/payroll/", "Justworks": "https://www.justworks.com/", "Rippling": "https://www.rippling.com/",
})
best_of_main = B.main_block


def main_block(lang, slug, d, M):
    """The best-of page body, plus the "why people switch" section and the trademark line."""
    out = best_of_main(lang, slug, d, M)
    why = "\n".join(
        f'      <div class="reveal"><h3>{h}</h3><p>{p}</p></div>' for h, p in d["why"]
    )
    section = (
        '<section class="cp-section alt">\n  <div class="container">\n'
        f'    <div class="reveal"><span class="tag tag-blue">{M.L["why"]}</span><h2 class="section-title">{d["why_title"]}</h2></div>\n'
        f'    <div class="cp-why">\n{why}\n    </div>\n  </div>\n</section>\n'
    )
    first = out.index('<section class="cp-section">')
    out = out[:first] + section + out[first:]
    sources_end = out.index("</ul>", out.index('<ul class="cp-sources">')) + len("</ul>")
    return out[:sources_end] + f'\n    <p class="cp-foot">{M.L["trademark"]}</p>' + out[sources_end:]


B.main_block = main_block

WHY_CSS = ("  .cp-why { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 18px; margin-top: 8px; }\n"
           "  .cp-why > div { background: var(--white); border: 1px solid var(--border); border-radius: 16px; padding: 22px; }\n"
           "  .cp-why h3 { font-size: 17px; margin: 0 0 8px; }\n  .cp-why p { margin: 0; color: var(--text-2, #475569); font-size: 15.5px; line-height: 1.6; }\n")


def build(lang, slug, d, M, has_ar):
    dest = B.build(lang, slug, d, M)
    s = dest.read_text(encoding="utf-8")
    s = s.replace("  .cp-related {", WHY_CSS + "  .cp-related {", 1)
    if not has_ar:
        s = re.sub(rf'\n  <link rel="alternate" hreflang="ar" href="{re.escape(B.BASE)}/ar/{slug}" />', "", s)
        s = s.replace(f'href="/ar/{slug}"', 'href="/ar/"')
    assert "—" not in s[s.index("<main>"):s.index("</main>") if "</main>" in s else None], f"em dash in {dest}"
    dest.write_text(s, encoding="utf-8")
    return dest


if __name__ == "__main__":
    assert set(AR.PAGES) <= set(EN.PAGES)
    for slug, d in EN.PAGES.items():
        print("wrote", build("en", slug, d, EN, slug in AR.PAGES).relative_to(B.ROOT))
    for slug, d in AR.PAGES.items():
        print("wrote", build("ar", slug, d, AR, True).relative_to(B.ROOT))
