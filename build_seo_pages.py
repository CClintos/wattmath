import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "site"
BASE_URL = "https://cclintos.github.io/wattmath"

PAGES = [
    (
        "runtime-calculator",
        "runtime",
        "Portable Power Station Runtime Calculator (AC Inverter Loss & Duty Cycle) | WattMath",
        "Calculate exact portable power station runtime in hours and days. Includes 85% AC inverter loss, 92% DC efficiency, idle draw, and fridge duty cycles across EcoFlow, Bluetti, Anker SOLIX, and Jackery.",
        "Portable Power Station Runtime Calculator",
        "Calculate real-world runtime in hours and days—factoring in AC inverter losses (~15%), idle overhead watts, and compressor duty cycles across EcoFlow, Bluetti, Anker SOLIX, and Jackery.",
    ),
    (
        "solar-clipping-calculator",
        "solar",
        "Portable Power Station Solar Recharge & MPPT Clipping Calculator | WattMath",
        "Check how fast portable solar panels recharge EcoFlow DELTA 3 Plus, Bluetti AC180, Anker SOLIX C1000, and Jackery 1000 v2—and spot MPPT solar input clipping before you buy panels.",
        "Solar Recharge Time & MPPT Clipping Calculator",
        "Enter your solar panel wattage and local peak sun hours to calculate 0-100% recharge times and immediately flag power stations whose MPPT solar input cap will waste your panel output.",
    ),
    (
        "starlink-fridge-calculator",
        "starlink",
        "Starlink + 12V Fridge Battery Size Calculator (24h-96h Off-Grid) | WattMath",
        "Exact watt-hour calculator for running Starlink Mini or Standard Gen 3 alongside a 12V camp fridge off-grid for 1 to 4 days without solar. Compare EcoFlow, Bluetti, Anker SOLIX, and Jackery.",
        "Starlink + 12V Camp Fridge Battery Calculator",
        "Size the exact portable power station capacity needed to run Starlink Mini or Standard Gen 3 plus a 12V compressor fridge off-grid for 24 to 96 hours without waking up to warm food.",
    ),
    (
        "cpap-battery-calculator",
        "cpap",
        "CPAP Battery Size Calculator for Camping & Blackouts (DC vs AC) | WattMath",
        "Calculate how many nights a portable power station will run your CPAP machine. Compare 12V DC converter vs AC inverter and heated humidifier on vs off across EcoFlow, Bluetti, and Jackery.",
        "CPAP Overnight Battery Size Calculator",
        "Compare how many nights your CPAP will run on EcoFlow, Bluetti, Anker SOLIX, and Jackery—and see how switching to a 12V DC adapter with the heated humidifier off triples battery runtime.",
    ),
    (
        "cost-per-wh-comparison",
        "compare",
        "EcoFlow vs Bluetti vs Anker SOLIX vs Jackery: Cost-per-Wh & Spec Matrix | WattMath",
        "Side-by-side official specs and live editable Cost-per-Wh calculator for EcoFlow DELTA 3 Plus, RIVER 3 Plus, Bluetti AC180, AC200L, Anker SOLIX C1000, and Jackery Explorer 1000 v2.",
        "Portable Power Station Cost-per-Wh & Official Spec Matrix",
        "Compare official manufacturer capacity, AC output, maximum solar input, LiFePO4 cycle life, weight, and live Cost-per-Wh in AUD or USD—edit any street price cell to test live sale deals.",
    ),
]


def main():
    base_html = (SITE / "index.html").read_text(encoding="utf-8")

    for slug, tab, title, desc, h1, lead in PAGES:
        h = base_html
        h = re.sub(
            r"<title>.*?</title>",
            f'<title>{title}</title>\n  <link rel="canonical" href="{BASE_URL}/{slug}/" />',
            h,
            flags=re.S,
        )
        h = re.sub(
            r'<meta name="description" content=".*?" />',
            f'<meta name="description" content="{desc}" />',
            h,
            flags=re.S,
        )
        h = h.replace('href="styles.css"', 'href="../styles.css"')
        h = h.replace('src="app.js"', 'src="../app.js"')
        h = h.replace("<body>", f'<body data-base-path="../" data-default-tab="{tab}">')
        h = re.sub(r"<h1>.*?</h1>", f"<h1>{h1}</h1>", h, count=1, flags=re.S)
        h = re.sub(r'<p class="lead">.*?</p>', f'<p class="lead">{lead}</p>', h, count=1, flags=re.S)
        for s2, *_ in PAGES:
            h = h.replace(f'href="{s2}/"', f'href="../{s2}/"')
        out_dir = SITE / slug
        out_dir.mkdir(exist_ok=True)
        (out_dir / "index.html").write_text(h, encoding="utf-8")

    urls = [f"{BASE_URL}/"] + [f"{BASE_URL}/{p[0]}/" for p in PAGES]
    sm = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for i, u in enumerate(urls):
        prio = "1.0" if i == 0 else "0.9"
        sm.append(f"  <url><loc>{u}</loc><lastmod>2026-12-05</lastmod><priority>{prio}</priority></url>")
    sm.append("</urlset>")
    (SITE / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")
    print(f"Generated {len(PAGES)} SEO calculator pages + updated sitemap.xml")


if __name__ == "__main__":
    main()
