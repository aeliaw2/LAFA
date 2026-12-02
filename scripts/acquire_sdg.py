"""Workflow step: download the UN SDG maternal mortality ratio and check its SHA-256 checksum.

Run from the project folder:  python scripts/acquire_sdg.py

Source: UN Global SDG Indicators Database API, indicator 3.1.1, series SH_STA_MORT
(maternal deaths per 100,000 live births). The API returns JSON that identifies each
area by its standard M49 code (geoAreaCode) and name (geoAreaName).

First run:  downloads the data and saves its checksum (commit both files).
Later runs: recomputes the checksum and stops with an error if the file changed.
"""
import hashlib
import json
from pathlib import Path

import requests

URL = "https://unstats.un.org/sdgapi/v1/sdg/Series/Data"
SERIES = "SH_STA_MORT"
PAGE_SIZE = 5000

PROJECT = Path(__file__).resolve().parent.parent
RAW_FILE = PROJECT / "data" / "raw" / "sdg_maternal_mortality.json"
CHECKSUM_FILE = PROJECT / "data" / "raw" / "sdg_maternal_mortality.json.sha256"

RAW_FILE.parent.mkdir(parents=True, exist_ok=True)
if not RAW_FILE.exists():
    print(f"Downloading series {SERIES} from {URL}")
    records, page = [], 1
    while True:  # the API returns the records in pages
        response = requests.get(URL, params={"seriesCode": SERIES, "page": page,
                                             "pageSize": PAGE_SIZE}, timeout=300)
        response.raise_for_status()  # stop here if a request failed (e.g., 404 or 500)
        body = response.json()
        records.extend(body["data"])
        print(f"  page {page} of {body['totalPages']}: {len(body['data'])} records")
        if page >= body["totalPages"]:
            break
        page += 1

    if len(records) != body["totalElements"]:
        raise SystemExit(f"ERROR: received {len(records)} of {body['totalElements']} records")

    # Save all records in one JSON file, in the API's own format
    body["data"] = records
    RAW_FILE.write_text(json.dumps(body, indent=1), encoding="utf-8")
print(f"File: {RAW_FILE.name} ({RAW_FILE.stat().st_size / 1e6:.1f} MB)")

checksum = hashlib.sha256(RAW_FILE.read_bytes()).hexdigest()
print("SHA-256:", checksum)

if not CHECKSUM_FILE.exists():
    CHECKSUM_FILE.write_text(checksum + "\n")
    print("Saved checksum to", CHECKSUM_FILE.name, "- commit this file.")
elif checksum != CHECKSUM_FILE.read_text().strip():
    raise SystemExit("ERROR: checksum does not match the saved one. "
                     "The file is corrupted or the UN published a new version.")
else:
    print("Checksum OK")
