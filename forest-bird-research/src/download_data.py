#!/usr/bin/env python3
"""Download official public datasets for the Forest Loss & Bird Resilience project.

Every request is logged to data/metadata/download_log.csv with URL, status,
bytes, and SHA-256. Files already present with the expected minimum size are
skipped unless --force is passed.

This script does not invent data. If a URL fails, the failure is logged and
later analysis must treat that source as missing.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import sys
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
META = ROOT / "data" / "metadata"
LOG = META / "download_log.csv"

USER_AGENT = "ForestBirdResearch/1.0 (educational portfolio; +https://github.com/KurstinBurnham/Environmental-Science)"

# New England state FIPS
NE_FIPS = {
    "09": "connecticut",
    "23": "maine",
    "25": "massachusetts",
    "33": "new_hampshire",
    "44": "rhode_island",
    "50": "vermont",
}

# Official ScienceBase file URLs recorded from item JSON on 2026-08-16
BBS_ITEM = "691cfb53d4be021d1d89b482"
BBS_FILES = {
    "Routes.csv": f"https://www.sciencebase.gov/catalog/file/get/{BBS_ITEM}?f=__disk__01%2Faa%2F8e%2F01aa8e51e2e8064db53a71d79b69cae5e351d60b",
    "SpeciesList.csv": f"https://www.sciencebase.gov/catalog/file/get/{BBS_ITEM}?f=__disk__da%2F0c%2Fe6%2Fda0ce6b88958b5d883f1d9b95cc24101d4ec61ec",
    "Weather.csv": f"https://www.sciencebase.gov/catalog/file/get/{BBS_ITEM}?f=__disk__cb%2F4e%2F6d%2Fcb4e6d956e1acbd696edc69c921eb2a80e599e29",
    "States.zip": f"https://www.sciencebase.gov/catalog/file/get/{BBS_ITEM}?f=__disk__2d%2Fac%2Ff8%2F2dacf804500f9c60ebc5a1616c3f025d79af67a7",
    "North_American_Breeding_Bird_Survey_Dataset_1966-2024.xml": f"https://www.sciencebase.gov/catalog/file/get/{BBS_ITEM}?f=__disk__6a%2F72%2F38%2F6a723892da0d26b5394166a03c367a881d4163cb",
}

BBS_TREND_ITEM = "650325c9d34ed30c2058be3b"
BBS_TREND_FILES = {
    "BBS_1966-2022_core_trend2.csv": f"https://www.sciencebase.gov/catalog/file/get/{BBS_TREND_ITEM}?f=__disk__e1%2F8c%2Fa2%2Fe18ca2db516a561278a296dc7a7e905ef1082993",
    "BBS_1993-2022_expanded_trend2.csv": f"https://www.sciencebase.gov/catalog/file/get/{BBS_TREND_ITEM}?f=__disk__d0%2F62%2F08%2Fd062088be8c54effd8deb337651af78e2ab6c7bf",
}

HANSEN_BASE = "https://storage.googleapis.com/earthenginepartners-hansen/GFC-2024-v1.12"
HANSEN_TILES = ["50N_080W", "50N_070W"]
HANSEN_LAYERS = ["treecover2000", "lossyear", "datamask", "gain"]

AVONET_XLSX = "https://ndownloader.figshare.com/files/34480856"

CENSUS_COUNTY = "https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_us_county_500k.zip"
CENSUS_STATE = "https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_us_state_500k.zip"
PEP_2024 = "https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/counties/totals/co-est2024-alldata.csv"
PEP_2010_2020 = "https://www2.census.gov/programs-surveys/popest/datasets/2010-2020/counties/totals/co-est2020-alldata.csv"

WRI_DRIVERS = "https://zenodo.org/api/records/15366671/files/drivers_forest_loss_1km_2001_2024_v1_2.tif/content"

# PIF ACAD 2023 global scores (archived official Excel). 2024 interactive
# workbook was not available as a static file on 2026-08-16.
PIF_ACAD_2023_CANDIDATES = [
    "https://pif.birdconservancy.org/wp-content/uploads/2023/12/ACAD_Global_2023.xlsx",
    "https://pif.birdconservancy.org/wp-content/uploads/2024/01/ACAD_Global_2023.xlsx",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def append_log(row: dict) -> None:
    META.mkdir(parents=True, exist_ok=True)
    new = not LOG.exists()
    with LOG.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "datetime_utc",
                "source_name",
                "url",
                "local_path",
                "bytes",
                "sha256",
                "http_status",
                "notes",
            ],
        )
        if new:
            writer.writeheader()
        writer.writerow(row)


def download(url: str, dest: Path, source_name: str, min_bytes: int = 100, force: bool = False) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size >= min_bytes and not force:
        print(f"SKIP exists {dest} ({dest.stat().st_size} bytes)")
        return True

    tmp = dest.with_suffix(dest.suffix + ".part")
    req = Request(url, headers={"User-Agent": USER_AGENT})
    print(f"GET {source_name}\n  {url}\n  -> {dest}")
    last_err = None
    for attempt in range(1, 5):
        try:
            with urlopen(req, timeout=180) as resp:
                status = getattr(resp, "status", 200)
                with tmp.open("wb") as f:
                    while True:
                        chunk = resp.read(1024 * 1024)
                        if not chunk:
                            break
                        f.write(chunk)
            size = tmp.stat().st_size
            if size < min_bytes:
                raise RuntimeError(f"file too small: {size} bytes")
            tmp.replace(dest)
            digest = sha256_file(dest)
            append_log(
                {
                    "datetime_utc": datetime.now(timezone.utc).isoformat(),
                    "source_name": source_name,
                    "url": url,
                    "local_path": str(dest.relative_to(ROOT)),
                    "bytes": size,
                    "sha256": digest,
                    "http_status": status,
                    "notes": f"ok attempt={attempt}",
                }
            )
            print(f"  OK {size} bytes sha256={digest[:12]}...")
            return True
        except Exception as exc:  # noqa: BLE001 — log and retry
            last_err = exc
            print(f"  attempt {attempt} failed: {exc}")
            if tmp.exists():
                tmp.unlink()
            time.sleep(2 ** attempt)
    append_log(
        {
            "datetime_utc": datetime.now(timezone.utc).isoformat(),
            "source_name": source_name,
            "url": url,
            "local_path": str(dest.relative_to(ROOT)) if dest else "",
            "bytes": 0,
            "sha256": "",
            "http_status": "error",
            "notes": f"FAILED: {last_err}",
        }
    )
    print(f"  FAILED {source_name}: {last_err}")
    return False


def unzip(zip_path: Path, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(out_dir)


def download_noaa_climdiv(force: bool) -> None:
    """Resolve current ClimDiv county files from the official NCEI directory."""
    index_url = "https://www.ncei.noaa.gov/monitoring-content/data/us/climdiv/monthly/current/"
    dest_dir = RAW / "noaa_climdiv"
    dest_dir.mkdir(parents=True, exist_ok=True)
    req = Request(index_url, headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(req, timeout=60) as resp:
            html = resp.read().decode("utf-8", errors="replace")
    except Exception as exc:  # noqa: BLE001
        print(f"NOAA ClimDiv index failed: {exc}")
        append_log(
            {
                "datetime_utc": datetime.now(timezone.utc).isoformat(),
                "source_name": "NOAA ClimDiv index",
                "url": index_url,
                "local_path": "",
                "bytes": 0,
                "sha256": "",
                "http_status": "error",
                "notes": str(exc),
            }
        )
        return
    (dest_dir / "index.html").write_text(html, encoding="utf-8")
    names = set()
    for token in html.replace("'", '"').split('"'):
        if "climdiv-tmpccy" in token or "climdiv-pcpncy" in token:
            names.add(token.split("/")[-1])
    if not names:
        print("NOAA ClimDiv: no county temperature/precip files listed; climate controls will be omitted.")
        return
    for name in sorted(names):
        download(index_url + name, dest_dir / name, f"NOAA ClimDiv {name}", min_bytes=1000, force=force)


def try_pif(force: bool) -> None:
    dest = RAW / "pif" / "ACAD_Global_2023.xlsx"
    for url in PIF_ACAD_2023_CANDIDATES:
        if download(url, dest, "PIF ACAD 2023 global scores", min_bytes=50_000, force=force):
            return
    print("PIF ACAD spreadsheet not obtained. Habitat classes will use AVONET only.")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true")
    parser.add_argument(
        "--skip-large",
        action="store_true",
        help="Skip Hansen tiles and WRI 1 km driver raster (useful for code-only checks).",
    )
    args = parser.parse_args()
    force = args.force

    META.mkdir(parents=True, exist_ok=True)
    (META / "access_date.txt").write_text("2026-08-16\n", encoding="utf-8")

    ok = True

    # BBS raw
    for name, url in BBS_FILES.items():
        dest = RAW / "bbs" / name
        if not download(url, dest, f"USGS BBS {name}", min_bytes=1000, force=force):
            ok = False
    states_zip = RAW / "bbs" / "States.zip"
    if states_zip.exists():
        unzip(states_zip, RAW / "bbs" / "states_unzipped")

    # Official BBS trends (1966-2022 analysis; 2024 analysis file list was unavailable)
    for name, url in BBS_TREND_FILES.items():
        if not download(url, RAW / "bbs_trends" / name, f"USGS BBS analysis {name}", min_bytes=1000, force=force):
            ok = False

    # AVONET
    if not download(AVONET_XLSX, RAW / "avonet" / "AVONET_Supplementary_dataset_1.xlsx", "AVONET", min_bytes=1_000_000, force=force):
        ok = False

    # Census geography
    if download(CENSUS_COUNTY, RAW / "census" / "cb_2024_us_county_500k.zip", "Census counties 2024", min_bytes=100_000, force=force):
        unzip(RAW / "census" / "cb_2024_us_county_500k.zip", RAW / "census" / "boundaries" / "county")
    else:
        ok = False
    if download(CENSUS_STATE, RAW / "census" / "cb_2024_us_state_500k.zip", "Census states 2024", min_bytes=50_000, force=force):
        unzip(RAW / "census" / "cb_2024_us_state_500k.zip", RAW / "census" / "boundaries" / "state")
    else:
        ok = False

    # Population
    if not download(PEP_2024, RAW / "census" / "co-est2024-alldata.csv", "Census PEP 2020-2024", min_bytes=10_000, force=force):
        ok = False
    if not download(PEP_2010_2020, RAW / "census" / "co-est2020-alldata.csv", "Census PEP 2010-2020", min_bytes=10_000, force=force):
        ok = False

    # Roads
    for fips, name in NE_FIPS.items():
        url = f"https://www2.census.gov/geo/tiger/TIGER2024/PRISECROADS/tl_2024_{fips}_prisecroads.zip"
        dest = RAW / "census" / "roads" / f"tl_2024_{fips}_prisecroads.zip"
        if download(url, dest, f"TIGER prisec roads {name}", min_bytes=10_000, force=force):
            unzip(dest, RAW / "census" / "roads" / fips)
        else:
            ok = False

    download_noaa_climdiv(force)
    try_pif(force)

    if not args.skip_large:
        for tile in HANSEN_TILES:
            for layer in HANSEN_LAYERS:
                fname = f"Hansen_GFC-2024-v1.12_{layer}_{tile}.tif"
                url = f"{HANSEN_BASE}/{fname}"
                dest = RAW / "hansen" / fname
                min_b = 1_000_000 if layer == "treecover2000" else 100_000
                if not download(url, dest, f"Hansen {layer} {tile}", min_bytes=min_b, force=force):
                    ok = False
        if not download(WRI_DRIVERS, RAW / "wri_drivers" / "drivers_forest_loss_1km_2001_2024_v1_2.tif", "WRI/DeepMind forest-loss drivers v1.2", min_bytes=1_000_000, force=force):
            ok = False

    print("Done. See data/metadata/download_log.csv")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
