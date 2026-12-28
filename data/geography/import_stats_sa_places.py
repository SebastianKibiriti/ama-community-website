#!/usr/bin/env python3
"""Download Stats SA Census 2011 Main Places/Subplaces into a provenance-rich CSV.

This is a staging importer only. It does not assert that 2011 municipal
assignments are current and does not write to the live AMA database.
"""
from __future__ import annotations
import argparse
import csv
import json
import re
import sys
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests

BASE = "https://gis.westerncape.gov.za/server2/rest/services/SpatialDataWarehouse/StatsSA_CensusBoundaries/MapServer"
LAYERS = {
    "subplace": (1, ["OBJECTID", "SP_CODE", "SP_NAME", "MP_CODE", "MP_NAME", "MN_MDB_C", "MN_NAME", "DC_MDB_C", "DC_NAME", "PR_MDB_C", "PR_NAME"]),
    "main_place": (3, ["OBJECTID", "MP_CODE", "MP_NAME", "MN_MDB_C", "MN_NAME", "DC_MDB_C", "DC_NAME", "PR_MDB_C", "PR_NAME"]),
}
SOURCE_VINTAGE = "2011-07-01"
PAGE_SIZE = 1500
HEADERS = [
    "source_record_id","source_layer","source_object_id","source_place_code",
    "place_name","normalized_name","parent_main_place_name","parent_main_place_code",
    "legacy_municipality_code_2011","legacy_municipality_name_2011",
    "legacy_district_code_2011","legacy_district_name_2011",
    "province_code_2011","province_name_2011","source_vintage",
    "source_owner","source_url","record_status","municipality_crosswalk_status"
]

def normalize(value: str) -> str:
    value = unicodedata.normalize("NFKD", value or "")
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    value = value.casefold().strip()
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()

def request_json(session: requests.Session, url: str, params: dict[str, Any]) -> dict[str, Any]:
    last_error = None
    for attempt in range(5):
        try:
            response = session.get(url, params=params, timeout=90)
            response.raise_for_status()
            payload = response.json()
            if "error" in payload:
                raise RuntimeError(json.dumps(payload["error"], ensure_ascii=False))
            return payload
        except Exception as exc:
            last_error = exc
            if attempt == 4:
                break
            time.sleep(2 ** attempt)
    raise RuntimeError(f"ArcGIS request failed: {last_error}")

def fetch_layer(session: requests.Session, layer_name: str, layer_id: int, fields: list[str], province: str | None):
    endpoint = f"{BASE}/{layer_id}/query"
    where = "1=1"
    if province:
        safe_province = province.replace("'", "''")
        where = f"PR_NAME='{safe_province}'"
    count_payload = request_json(session, endpoint, {
        "where": where, "returnCountOnly": "true", "f": "json"
    })
    expected = int(count_payload.get("count", 0))
    offset = 0
    rows = []
    while offset < expected:
        payload = request_json(session, endpoint, {
            "where": where,
            "outFields": ",".join(fields),
            "returnGeometry": "false",
            "orderByFields": "OBJECTID ASC",
            "resultOffset": offset,
            "resultRecordCount": PAGE_SIZE,
            "f": "json",
        })
        features = payload.get("features", [])
        if not features:
            break
        for feature in features:
            attrs = feature.get("attributes", {})
            if province and (attrs.get("PR_NAME") or "").casefold() != province.casefold():
                continue
            rows.append(attrs)
        offset += len(features)
        if len(features) < PAGE_SIZE:
            break
    if expected and len(rows) < expected:
        print(f"WARNING: {layer_name}: expected {expected}, retrieved {len(rows)}", file=sys.stderr)
    return rows, expected

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--province", default="Eastern Cape", help="Province name; default: Eastern Cape. Use 'all' for national staging.")
    parser.add_argument("--municipality", default="Ingquza Hill", help="Historical municipality name filter; crosswalk to current MDB boundaries before approval.")
    parser.add_argument("--output-dir", default="data/geography/generated")
    args = parser.parse_args()
    province = None if args.province.casefold() == "all" else args.province
    municipality = None if not args.municipality or args.municipality.casefold() == "all" else args.municipality
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers.update({"User-Agent": "AMA-Community-Geographic-Register/1.0 (source-data staging)"})
    records = []
    layer_counts = {}
    for layer_name, (layer_id, fields) in LAYERS.items():
        print(f"Fetching {layer_name} (layer {layer_id})...", file=sys.stderr)
        rows, expected = fetch_layer(session, layer_name, layer_id, fields, province)
        if municipality:
            rows = [row for row in rows if (row.get("MN_NAME") or "").casefold() == municipality.casefold()]
        layer_counts[layer_name] = {"expected_count": expected, "retrieved_count": len(rows), "layer_id": layer_id}
        for a in rows:
            is_sub = layer_name == "subplace"
            name = a.get("SP_NAME") if is_sub else a.get("MP_NAME")
            code = a.get("SP_CODE") if is_sub else a.get("MP_CODE")
            if not name:
                continue
            object_id = a.get("OBJECTID")
            records.append({
                "source_record_id": f"statsa_census2011_{layer_name}_{object_id}",
                "source_layer": layer_name,
                "source_object_id": object_id,
                "source_place_code": code,
                "place_name": name,
                "normalized_name": normalize(name),
                "parent_main_place_name": a.get("MP_NAME") if is_sub else "",
                "parent_main_place_code": a.get("MP_CODE") if is_sub else "",
                "legacy_municipality_code_2011": a.get("MN_MDB_C"),
                "legacy_municipality_name_2011": a.get("MN_NAME"),
                "legacy_district_code_2011": a.get("DC_MDB_C"),
                "legacy_district_name_2011": a.get("DC_NAME"),
                "province_code_2011": a.get("PR_MDB_C"),
                "province_name_2011": a.get("PR_NAME"),
                "source_vintage": SOURCE_VINTAGE,
                "source_owner": "Statistics South Africa",
                "source_url": f"{BASE}/{layer_id}",
                "record_status": "source_candidate",
                "municipality_crosswalk_status": "pending_current_MDB_crosswalk",
            })
    records.sort(key=lambda r: (r["province_name_2011"] or "", r["legacy_municipality_name_2011"] or "", r["place_name"].casefold(), r["source_layer"]))
    csv_path = output_dir / f"stats_sa_places_{normalize(province or 'all_south_africa').replace(' ', '_')}.csv"
    with csv_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=HEADERS)
        writer.writeheader()
        writer.writerows(records)
    manifest = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_vintage": SOURCE_VINTAGE,
        "province_filter": province or "ALL",
        "historical_municipality_filter": municipality or "ALL",
        "source_owner": "Statistics South Africa",
        "source_layers": {
            "main_places": f"{BASE}/3",
            "subplaces": f"{BASE}/1"
        },
        "layer_results": layer_counts,
        "output_file": str(csv_path),
        "record_count": len(records),
        "limitations": [
            "Census 2011 place-name vintage; not a current completeness guarantee.",
            "2011 municipality codes/names are historical attributes and require crosswalk to the current MDB municipality register.",
            "Imported rows are source candidates, not automatically approved AMA communities.",
            "The exposed layer fields do not provide a separate structured alias table."
        ]
    }
    manifest_path = output_dir / "stats_sa_import_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(records)} source candidates to {csv_path}")
    print(f"Manifest: {manifest_path}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
