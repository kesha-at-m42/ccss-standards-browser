"""
Scraper for the Achieve the Core Coherence Map
Source: https://achievethecore.org/coherence-map/
License: CC0 (public domain) per the repo README

Outputs to the same directory as this script:
  - coherence_map.json              (full data, all sections, HTML preserved)
  - math_standards.csv              (480 standards — all flat fields)
  - math_standards_links.csv        (469 curated resource links, one row per link)
  - math_clusters.csv               (148 clusters)
  - math_domains.csv                (63 domains)
  - math_edges.csv                  (757 directed standard→standard connections)
  - math_nd_edges.csv               (283 non-domain cross-connections)
  - math_tasks.csv                  (17 HS modeling tasks, all fields)
  - ela_standards.csv               (985 standards)
  - ela_domains.csv                 (70 domains)
  - ela_courses.csv                 (4 HS course names — Traditional sequence)
  - ela_subjects.csv                (3 HS subject names — Integrated sequence)

Notes:
  - coherence_map.json is the authoritative source; CSVs are flat exports
  - Links in math_standards are nested arrays; exported separately in math_standards_links.csv
  - HTML markup is stripped in CSVs; preserved in the JSON
  - ela_course / ela_subject are misnamed in the source DB — they are actually
    HS math course names (Algebra 1/2/3, Geometry / Math 1/2/3), not ELA
"""

import urllib.request
import re
import json
import csv
import os
from html.parser import HTMLParser

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_URL   = "https://achievethecore.org/coherence-map/data.js"


# ── HTML stripping ────────────────────────────────────────────────────────────
class MLStripper(HTMLParser):
    def __init__(self):
        super().__init__()
        self.reset()
        self.fed = []
    def handle_data(self, d):
        self.fed.append(d)
    def get_data(self):
        return " ".join(self.fed).strip()

def strip_html(html):
    if not html:
        return ""
    s = MLStripper()
    s.feed(html)
    return s.get_data()


# ── Fetch & parse ─────────────────────────────────────────────────────────────
def fetch_data():
    print(f"Fetching {DATA_URL} ...")
    req = urllib.request.Request(DATA_URL, headers={
        "User-Agent": "Mozilla/5.0 (compatible; research scraper)",
        "Referer":    "https://achievethecore.org/coherence-map/",
    })
    with urllib.request.urlopen(req, timeout=60) as resp:
        content = resp.read().decode("utf-8", errors="replace")
    print(f"  Downloaded {len(content):,} bytes")
    return content

def parse_js(content):
    match = re.match(r"^window\.cc\s*=\s*", content)
    if not match:
        raise ValueError("Unexpected format: 'window.cc = ' not found at start of file")
    json_str = content[match.end():].rstrip().rstrip(";")
    return json.loads(json_str)


# ── Writers ───────────────────────────────────────────────────────────────────
def write_json(data, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"  Wrote {path}")

def write_csv(rows, fieldnames, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"  Wrote {path}  ({len(rows)} rows)")


# ── Math exports ──────────────────────────────────────────────────────────────
def export_math_standards(standards, out_dir):
    rows = []
    link_rows = []

    for sid, s in standards.items():
        rows.append({
            "id":                   s.get("id", sid),
            "ccmathcluster_id":     s.get("ccmathcluster_id", ""),
            "ordinal":              s.get("ordinal", ""),
            "desc":                 strip_html(s.get("desc", "")),
            "progressions":         strip_html(s.get("progressions", "")),
            "example_problem":      strip_html(s.get("example_problem", "")),
            "example_problem_url":  s.get("example_problem_url", ""),
            "example_problem_attr": s.get("example_problem_attribution", ""),
            "modeling":             s.get("modeling", ""),  # 1 = modeling standard (★)
            "wap":                  s.get("wap", ""),       # 1 = widely applicable prerequisite
            "md":                   s.get("md", ""),        # 1 = measurement & data emphasis
            "traditional_a1":       s.get("traditional_course_frameworks_a1", ""),
            "traditional_g":        s.get("traditional_course_frameworks_g", ""),
            "traditional_a2":       s.get("traditional_course_frameworks_a2", ""),
            "integrated_m1":        s.get("integrated_course_frameworks_m1", ""),
            "integrated_m2":        s.get("integrated_course_frameworks_m2", ""),
            "integrated_m3":        s.get("integrated_course_frameworks_m3", ""),
        })

        # Flatten nested links into a separate table
        for cat in (s.get("links") or []):
            cat_name = cat.get("name", "")
            for lnk in (cat.get("links") or []):
                link_rows.append({
                    "standard_id": s.get("id", sid),
                    "category":    cat_name.strip(),
                    "name":        lnk.get("name", ""),
                    "url":         lnk.get("url", ""),
                    "is_link":     lnk.get("is_link", ""),
                })

    rows.sort(key=lambda r: int(r["id"]) if str(r["id"]).isdigit() else 0)
    write_csv(rows, list(rows[0].keys()), os.path.join(out_dir, "math_standards.csv"))

    if link_rows:
        write_csv(link_rows, ["standard_id", "category", "name", "url", "is_link"],
                  os.path.join(out_dir, "math_standards_links.csv"))


def export_math_clusters(clusters, out_dir):
    rows = []
    for cid, c in clusters.items():
        rows.append({
            "id":              c.get("id", cid),
            "ccmathdomain_id": c.get("ccmathdomain_id", ""),
            "ordinal":         c.get("ordinal", ""),
            "name":            strip_html(c.get("name", "")),
            "msa":             c.get("msa", ""),  # 1=Major 2=Supporting 3=Additional
            "wap":             c.get("wap", ""),
        })
    rows.sort(key=lambda r: int(r["id"]) if str(r["id"]).isdigit() else 0)
    write_csv(rows, ["id", "ccmathdomain_id", "ordinal", "name", "msa", "wap"],
              os.path.join(out_dir, "math_clusters.csv"))


def export_math_domains(domains, out_dir):
    rows = []
    for did, dm in domains.items():
        rows.append({
            "id":       dm.get("id", did),
            "grade":    dm.get("grade", ""),
            "ordinal":  dm.get("ordinal", ""),
            "name":     strip_html(dm.get("name", "")),
            "ordering": dm.get("ordering", ""),
        })
    rows.sort(key=lambda r: int(r["id"]) if str(r["id"]).isdigit() else 0)
    write_csv(rows, ["id", "grade", "ordinal", "name", "ordering"],
              os.path.join(out_dir, "math_domains.csv"))


def export_edges(edges, filename, out_dir):
    rows = [{"from": e.get("from", ""), "to": e.get("to", "")} for e in edges]
    write_csv(rows, ["from", "to"], os.path.join(out_dir, filename))


def export_tasks(tasks, out_dir):
    rows = []
    for tid, t in tasks.items():
        rows.append({
            "id":              t.get("id", tid),
            "name":            strip_html(t.get("name", "")),
            "description":     t.get("description", "").strip(),
            "source_name":     t.get("source_name", "").strip(),
            "source_url":      t.get("source_url", ""),
            "download_url":    t.get("download_url", ""),
            "ccelacourse_id":  t.get("ccelacourse_id", ""),   # Traditional HS course id
            "ccelasubject_id": t.get("ccelasubject_id", ""),  # Integrated HS subject id
            "order_number":    t.get("order_number", ""),
        })
    rows.sort(key=lambda r: int(r["order_number"]) if str(r["order_number"]).isdigit() else 0)
    write_csv(rows,
              ["id", "name", "description", "source_name", "source_url",
               "download_url", "ccelacourse_id", "ccelasubject_id", "order_number"],
              os.path.join(out_dir, "math_tasks.csv"))


# ── ELA exports ───────────────────────────────────────────────────────────────
def export_ela_standards(ela_standards, out_dir):
    rows = []
    for sid, s in ela_standards.items():
        rows.append({
            "id":             s.get("id", sid),
            "cceladomain_id": s.get("cceladomain_id", ""),
            "ordinal":        s.get("ordinal", ""),
            "desc":           strip_html(s.get("desc", "")),
        })
    rows.sort(key=lambda r: int(r["id"]) if str(r["id"]).isdigit() else 0)
    write_csv(rows, ["id", "cceladomain_id", "ordinal", "desc"],
              os.path.join(out_dir, "ela_standards.csv"))


def export_ela_domains(ela_domains, out_dir):
    rows = []
    for did, dm in ela_domains.items():
        rows.append({
            "id":      dm.get("id", did),
            "grade":   dm.get("grade", ""),
            "ordinal": dm.get("ordinal", ""),
            "desc":    strip_html(dm.get("desc", "")),
        })
    rows.sort(key=lambda r: int(r["id"]) if str(r["id"]).isdigit() else 0)
    write_csv(rows, ["id", "grade", "ordinal", "desc"],
              os.path.join(out_dir, "ela_domains.csv"))


def export_dict_table(data, name, out_dir):
    rows = []
    for k, v in data.items():
        if isinstance(v, dict):
            cleaned = {f: strip_html(val) if isinstance(val, str) else val
                       for f, val in v.items()}
            rows.append(cleaned)
        else:
            rows.append({"id": k, "value": v})
    if rows:
        write_csv(rows, list(rows[0].keys()),
                  os.path.join(out_dir, f"{name}.csv"))


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    js_content = fetch_data()
    print("Parsing JSON from JS file...")
    data = parse_js(js_content)

    print("\nWriting full JSON (authoritative source)...")
    write_json(data, os.path.join(OUTPUT_DIR, "coherence_map.json"))

    print("\nExporting math CSVs...")
    export_math_standards(data["standards"], OUTPUT_DIR)
    export_math_clusters(data["clusters"], OUTPUT_DIR)
    export_math_domains(data["domains"], OUTPUT_DIR)
    export_edges(data["edges"],    "math_edges.csv",    OUTPUT_DIR)
    export_edges(data["nd_edges"], "math_nd_edges.csv", OUTPUT_DIR)
    export_tasks(data["task"], OUTPUT_DIR)

    print("\nExporting ELA CSVs...")
    export_ela_standards(data["ela_standards"], OUTPUT_DIR)
    export_ela_domains(data["ela_domains"], OUTPUT_DIR)
    export_dict_table(data["ela_course"],  "ela_courses",  OUTPUT_DIR)
    export_dict_table(data["ela_subject"], "ela_subjects", OUTPUT_DIR)

    n_links = sum(len(lnk.get("links") or []) for s in data["standards"].values()
                  for lnk in (s.get("links") or []))

    print(f"\nDone. All files saved to: {OUTPUT_DIR}")
    print(f"  Math standards    : {len(data['standards'])}")
    print(f"  Math clusters     : {len(data['clusters'])}")
    print(f"  Math domains      : {len(data['domains'])}")
    print(f"  Math edges        : {len(data['edges'])}")
    print(f"  ND edges          : {len(data['nd_edges'])}")
    print(f"  Math tasks        : {len(data['task'])}")
    print(f"  Curated links     : {n_links}")
    print(f"  ELA standards     : {len(data['ela_standards'])}")
    print(f"  ELA domains       : {len(data['ela_domains'])}")


if __name__ == "__main__":
    main()
