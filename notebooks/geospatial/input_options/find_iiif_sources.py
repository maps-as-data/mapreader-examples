"""
Check the example maps in the Allmaps list of IIIF map collections
(https://github.com/allmaps/iiif-map-collections) and record, for each one:

- the IIIF version and whether MapReader's ``IIIFDownloader`` can load it
- the rights/licence statement given by the holding institution
- whether the map has already been georeferenced in Allmaps, and how

The result is saved as ``iiif_sources.csv`` and is used by the
``input_options.ipynb`` notebook to pick openly licensed example maps.

Usage:
    python find_iiif_sources.py [--yml PATH] [--out iiif_sources.csv] [--delay 1]
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import time
import urllib.parse

import requests
import yaml

YML_URL = "https://raw.githubusercontent.com/allmaps/iiif-map-collections/main/iiif-map-collections.yml"
ALLMAPS_LOOKUP = "https://annotations.allmaps.org/?url={}"
HEADERS = {"User-Agent": "mapreader-examples (IIIF source check)"}

# order matters: first match wins
RIGHTS_CLASSES = [
    ("open", r"publicdomain/zero|publicdomain/mark|/NoC-US/|/NoC-OKLR/|/NKC/|\bcc0\b|public[- ]domain|no known copyright"),
    ("non-commercial", r"by-nc|/NoC-NC/|non-?commercial|cc-by-nc"),
    ("no-derivatives", r"-nd[/-]|noderiv"),
    ("open", r"licenses/by(-sa)?/|\bcc[- ]by(-sa)?\b"),
    ("in-copyright", r"/InC|in copyright|all rights reserved"),
    ("check", r"/CNE/|/UND/|/NoC-CR/|rightsstatements"),
]


def text_of(value) -> str:
    """Flatten IIIF language maps / lists / dicts into plain text."""
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return " | ".join(text_of(v) for v in value)
    if isinstance(value, dict):
        if "label" in value or "value" in value:
            return f"{text_of(value.get('label'))}: {text_of(value.get('value'))}".strip(": ")
        if "@value" in value:
            return text_of(value["@value"])
        if "id" in value or "@id" in value:
            return text_of(value.get("id", value.get("@id")))
        return " | ".join(text_of(v) for v in value.values())
    return str(value)


def get_iiif_version(doc: dict) -> str:
    context = text_of(doc.get("@context"))
    if "presentation/3" in context or "image/3" in context:
        return "3"
    if "presentation/2" in context or "image/2" in context:
        return "2"
    return ""


def get_rights(doc: dict) -> tuple[str, str]:
    """Return (rights statement, attribution) from a IIIF v2 or v3 document."""
    rights = text_of(doc.get("rights")) or text_of(doc.get("license"))
    attribution = text_of(doc.get("requiredStatement")) or text_of(
        doc.get("attribution")
    )
    if not rights:
        # some publishers only put the licence in the metadata block
        for item in doc.get("metadata", []) or []:
            label = text_of(item.get("label")).lower()
            if any(k in label for k in ["right", "licen", "copyright", "use"]):
                rights = text_of(item.get("value"))
                break
    return rights, attribution


def classify_rights(rights: str, attribution: str) -> str:
    for field in [rights, attribution]:
        for name, pattern in RIGHTS_CLASSES:
            if field and re.search(pattern, field, flags=re.IGNORECASE):
                return name
    return "unknown"


def count_canvases(doc: dict) -> int:
    if "items" in doc:  # v3
        return len([i for i in doc["items"] if i.get("type") == "Canvas"])
    sequences = doc.get("sequences", [])
    return len(sequences[0].get("canvases", [])) if sequences else 0


def loads_in_mapreader(url: str) -> str:
    """Check the IIIF presentation json can be parsed by MapReader's IIIF loader."""
    try:
        from piffle.load_iiif import load_iiif_presentation

        load_iiif_presentation(url, "infer")
        return "yes"
    except ImportError:
        return ""
    except Exception as err:  # noqa: BLE001
        return f"no ({type(err).__name__})"


def transformation_name(annotation: dict) -> str:
    transformation = annotation.get("body", {}).get("transformation") or {}
    name = transformation.get("type", "unknown")
    order = (transformation.get("options") or {}).get("order")
    if name == "polynomial":
        order = order or 1
    return f"{name}-{order}" if order else name


def allmaps_georef(url: str) -> tuple[int, str, str]:
    """Return number of Allmaps georeference annotations, the annotation URL and
    the transformation types used (MapReader supports ``polynomial-1`` only)."""
    lookup = ALLMAPS_LOOKUP.format(urllib.parse.quote(url, safe=""))
    try:
        r = requests.get(lookup, headers=HEADERS, timeout=30)
    except requests.RequestException:
        return 0, "", ""
    if r.status_code != 200:
        return 0, "", ""
    try:
        items = r.json().get("items", [])
    except ValueError:
        return 0, "", ""
    transformations = sorted({transformation_name(item) for item in items})
    return len(items), r.url, "|".join(transformations)


def check_example(collection: dict, example: dict) -> dict:
    row = {
        "collection": collection.get("title"),
        "collection_id": collection.get("id", ""),
        "title": example.get("title"),
        "type": example.get("type"),
        "url": example.get("url"),
        "iiif_version": "",
        "n_canvases": "",
        "rights": "",
        "attribution": "",
        "rights_class": "unknown",
        "loads_in_mapreader": "",
        "allmaps_georef_maps": 0,
        "allmaps_annotation_url": "",
        "allmaps_transformations": "",
        "error": "",
    }
    try:
        r = requests.get(example["url"], headers=HEADERS, timeout=30)
        r.raise_for_status()
        doc = r.json()
    except (requests.RequestException, ValueError, json.JSONDecodeError) as err:
        row["error"] = f"{type(err).__name__}: {err}"[:200]
        return row
    if not isinstance(doc, dict):
        row["error"] = "response is not a IIIF json object"
        return row

    row["iiif_version"] = get_iiif_version(doc)
    row["rights"], row["attribution"] = get_rights(doc)
    row["attribution"] = re.sub(r"<[^>]+>", "", row["attribution"])[:300]
    row["rights_class"] = classify_rights(row["rights"], row["attribution"])

    if example.get("type") == "manifest":
        row["n_canvases"] = count_canvases(doc)
        row["loads_in_mapreader"] = loads_in_mapreader(example["url"])
        (
            row["allmaps_georef_maps"],
            row["allmaps_annotation_url"],
            row["allmaps_transformations"],
        ) = allmaps_georef(
            example["url"]
        )
    else:
        # IIIFDownloader needs a presentation json (manifest or annotation page),
        # not an image info.json
        row["loads_in_mapreader"] = "no (image info.json)"
        image_id = doc.get("id", doc.get("@id", example["url"]))
        (
            row["allmaps_georef_maps"],
            row["allmaps_annotation_url"],
            row["allmaps_transformations"],
        ) = allmaps_georef(
            image_id
        )
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--yml", help="local copy of iiif-map-collections.yml")
    parser.add_argument("--out", default="iiif_sources.csv")
    parser.add_argument("--delay", type=float, default=1.0)
    args = parser.parse_args()

    if args.yml:
        with open(args.yml) as f:
            collections = yaml.safe_load(f)
    else:
        collections = yaml.safe_load(
            requests.get(YML_URL, headers=HEADERS, timeout=30).text
        )

    rows = []
    for collection in collections:
        if collection.get("include") is False:
            continue
        for example in collection.get("examples", []) or []:
            print(f"[INFO] {collection.get('title')}: {example.get('url')}")
            try:
                rows.append(check_example(collection, example))
            except Exception as err:  # noqa: BLE001
                print(f"[WARNING] {type(err).__name__}: {err}")
                rows.append(
                    {"collection": collection.get("title"), "url": example.get("url"), "error": str(err)[:200]}
                )
            time.sleep(args.delay)

    with open(args.out, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()), restval="")
        writer.writeheader()
        writer.writerows(rows)

    counts = {}
    for row in rows:
        counts[row["rights_class"]] = counts.get(row["rights_class"], 0) + 1
    print(f"[INFO] Checked {len(rows)} examples: {counts}")


if __name__ == "__main__":
    main()
