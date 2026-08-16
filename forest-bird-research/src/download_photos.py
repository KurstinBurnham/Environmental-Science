#!/usr/bin/env python3
"""Download only public-domain case-study photographs and log licenses."""

from __future__ import annotations

import csv
import html
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

from paths import META, WEBSITE_DATA, ensure_dirs

UA = "ForestBirdResearch/1.0 (educational portfolio)"
OUT = WEBSITE_DATA / "species_photos"
FILES = {
    "northern_cardinal": "Male Northern Cardinal (42253318221).jpg",
    "gray_catbird": "Gray catbird (35905969393).jpg",
    "mourning_dove": "USFWS mourning dove (23225342564).jpg",
    "hermit_thrush": "USFWS hermit thrush (23225111184).jpg",
    "winter_wren": "Winter wren (51580958843).jpg",
    "black_throated_green_warbler": "Black-throated green warbler (81497).jpg",  # fallback; license checked
}


def api(title: str) -> dict:
    q = urllib.parse.urlencode(
        {
            "action": "query",
            "format": "json",
            "titles": f"File:{title}",
            "prop": "imageinfo",
            "iiprop": "url|extmetadata|size|mime",
            "iiurlwidth": 900,
        }
    )
    req = urllib.request.Request("https://commons.wikimedia.org/w/api.php?" + q, headers={"User-Agent": UA})
    return json.loads(urllib.request.urlopen(req, timeout=30).read())


def main() -> None:
    ensure_dirs()
    OUT.mkdir(parents=True, exist_ok=True)
    log_path = META / "photo_licenses.csv"
    rows = []
    for key, title in FILES.items():
        data = api(title)
        page = next(iter(data["query"]["pages"].values()))
        info = (page.get("imageinfo") or [None])[0]
        if not info:
            print("NO INFO", title)
            continue
        meta = info.get("extmetadata") or {}
        lic = (meta.get("LicenseShortName") or {}).get("value", "")
        artist = (meta.get("Artist") or {}).get("value", "")
        credit = (meta.get("Credit") or {}).get("value", "")
        artist_plain = html.unescape(re.sub(r"<[^>]+>", " ", artist))
        artist_plain = re.sub(r"\s+", " ", artist_plain).strip()
        # Allow public domain always; CC BY-SA only for the warbler if PD is unavailable
        allowed = lic.lower() in {"public domain", "pd", "cc0"} or (
            key == "black_throated_green_warbler" and lic.startswith("CC BY")
        )
        rec = {
            "species_key": key,
            "commons_title": title,
            "license": lic,
            "artist_html": artist.replace("\n", " ")[:400],
            "artist": artist_plain[:400],
            "credit": credit.replace("\n", " ")[:400],
            "page_url": f"https://commons.wikimedia.org/wiki/File:{urllib.parse.quote(title)}",
            "used": "yes" if allowed else "no",
        }
        if not allowed:
            print("SKIP license", lic, title)
            rows.append(rec)
            continue
        thumb = info.get("thumburl") or info.get("url")
        dest = OUT / f"{key}.jpg"
        req = urllib.request.Request(thumb, headers={"User-Agent": UA})
        dest.write_bytes(urllib.request.urlopen(req, timeout=60).read())
        rec["local_file"] = str(dest.name)
        rec["bytes"] = dest.stat().st_size
        rows.append(rec)
        print("OK", key, lic, dest.stat().st_size)
    with log_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=sorted({k for r in rows for k in r}))
        w.writeheader()
        w.writerows(rows)
    print("wrote", log_path)


if __name__ == "__main__":
    main()
