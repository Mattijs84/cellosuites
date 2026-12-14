#!/usr/bin/env python3
"""Lees Bachtrack-zoekresultaten per werk.

Gebruik: python3 scripts/bachtrack_search.py <werk-slug> [<werk-slug> ...]

De zoekpagina https://bachtrack.com/search-concerts/work=<slug> laadt haar
resultaten pas in de browser, via het eindpunt json/search/deferred-results.
Dit script haalt eerst de zoekpagina op (voor de cookie) en vraagt daarna dat
eindpunt op. Per slug print het een regel "== <slug> <resultaat> <aantal>",
gevolgd door de gevonden /concert-event/-links, één per regel.
Toegestaan zonder vraag via .claude/settings.json (verzoek van de eigenaar).
"""
import http.cookiejar
import json
import re
import sys
import urllib.parse
import urllib.request

BASE = "https://bachtrack.com"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
SLUG = re.compile(r"^[a-z0-9-]+$")


def search(opener, slug):
    page = f"{BASE}/search-concerts/work={slug}"
    opener.open(urllib.request.Request(page, headers={"User-Agent": UA}), timeout=60).read()
    data = urllib.parse.urlencode(
        {"searchfor": "listing", "criteria": f"category=1;work={slug}"}
    ).encode()
    req = urllib.request.Request(
        f"{BASE}/json/search/deferred-results",
        data=data,
        headers={"User-Agent": UA, "X-Requested-With": "XMLHttpRequest", "Referer": page},
    )
    d = json.loads(opener.open(req, timeout=60).read())
    html = d["data"].get("html", "") if isinstance(d.get("data"), dict) else ""
    links = sorted(set(re.findall(r'/concert-event/[^"\'\s<>]+', html)))
    return d.get("result"), [BASE + link for link in links]


def main(slugs):
    if not slugs:
        sys.exit(__doc__)
    opener = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())
    )
    failed = False
    for slug in slugs:
        if not SLUG.match(slug):
            print(f"== {slug} ONGELDIGE SLUG")
            failed = True
            continue
        try:
            result, links = search(opener, slug)
        except Exception as e:  # meld en ga door met de volgende slug
            print(f"== {slug} FOUT {e}")
            failed = True
            continue
        print(f"== {slug} {result} {len(links)}")
        if links:
            print("\n".join(links))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
