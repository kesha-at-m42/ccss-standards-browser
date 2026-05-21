"""
Scraper for the Achieve the Core Coherence Map
Source: https://achievethecore.org/coherence-map/
License: CC0 (public domain) per the repo README

Outputs to: C:\git\edtech_preproduction\coherence-map\
  - coherence_map.json          (full data, all sections)
  - math_standards.csv
  - math_clusters.csv
  - math_domains.csv
  - math_edges.csv              (directed standard→standard connections)
  - math_nd_edges.csv           (non-domain cross-connections)
  - math_tasks.csv
  - ela_standards.csv
  - ela_domains.csv
  - ela_courses.csv
  - ela_subjects.csv
"""

import urllib.request
import re
import json
import csv
import os
from html.parser import HTMLParser

OUTPUT_DIR = r"C:\git\edtech_preproduction\coherence-map"
DATA_URL = "https://achievethecore.org/coherence-map/data.js"


class MLStripper(HTMLParser):
    """Strip HTML tags from a string."""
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


def fetch_data():
    print(f"Fetching {DATA_URL} ...")
    req = urllib.request.Request(DATA_URL, headers={
        "User-Agent": "Mozilla/5.0 (compatible; research scraper)",
        "Referer": "https://achievethecore.org/coherence-map/",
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


def export_math_standards(standards, out_dir):
    rows = []
    for sid, s in standards.items():
        rows.append({
            "id": s.get("id", sid),
            "ccmathcluster_id": s.get("ccmathcluster_id", ""),
            "ordinal": s.get("ordinal", ""),
            "desc": strip_html(s.get("desc", "")),
            "example_problem": strip_html(s.get("example_problem", "")),
            "example_problem_url": s.get("example_problem_url", ""),
            "progressions": strip_html(s.get("progressions", "")),
            "modeling": s.get("modeling", ""),
            "wap": s.get("wap", ""),
            "md": s.get("md", ""),
            "traditional_a1": s.get("traditional_course_frameworks_a1", ""),
            "traditional_g": s.get("traditional_course_frameworks_g", ""),
            "traditional_a2": s.get("traditional_course_frameworks_a2", ""),
            "integrated_m1": s.get("integrated_course_frameworks_m1", ""),
            "integrated_m2": s.get("integrated_course_frameworks_m2", ""),
            "integrated_m3": s.get("integrated_course_frameworks_m3", ""),
        })
    rows.sort(key=lambda r: (int(r["id"]) if r["id"].isdigit() else 0))
    fields = list(rows[0].keys()) if rows else []
    write_csv(rows, fields, os.path.join(out_dir, "math_standards.csv"))


def export_math_clusters(clusters, out_dir):
    rows = []
    for cid, c in clusters.items():
        rows.append({
            "id": c.get("id", cid),
            "ccmathdomain_id": c.get("ccmathdomain_id", ""),
            "ordinal": c.get("ordinal", ""),
            "desc": strip_html(c.get("desc", "")),
            "major": c.get("major", ""),
        })
    rows.sort(key=lambda r: (int(r["id"]) if r["id"].isdigit() else 0))
    write_csv(rows, ["id", "ccmathdomain_id", "ordinal", "desc", "major"], os.path.join(out_dir, "math_clusters.csv"))


def export_math_domains(domains, out_dir):
    rows = []
    for did, d in domains.items():
        rows.append({
            "id": d.get("id", did),
            "grade": d.get("grade", ""),
            "ordinal": d.get("ordinal", ""),
            "abbrev": d.get("abbrev", ""),
            "desc": strip_html(d.get("desc", "")),
        })
    rows.sort(key=lambda r: (int(r["id"]) if r["id"].isdigit() else 0))
    write_csv(rows, ["id", "grade", "ordinal", "abbrev", "desc"], os.path.join(out_dir, "math_domains.csv"))


def export_edges(edges, filename, out_dir):
    rows = [{"from": e.get("from", ""), "to": e.get("to", "")} for e in edges]
    write_csv(rows, ["from", "to"], os.path.join(out_dir, filename))


def export_tasks(tasks, out_dir):
    rows = []
    for tid, t in tasks.items():
        rows.append({
            "id": t.get("id", tid),
            "title": strip_html(t.get("title", "")),
            "url": t.get("url", ""),
            "standards": ",".join(str(s) for s in t.get("standards", [])) if isinstance(t.get("standards"), list) else t.get("standards", ""),
        })
    rows.sort(key=lambda r: (int(r["id"]) if r["id"].isdigit() else 0))
    all_keys = set()
    for t in tasks.values():
        all_keys.update(t.keys())
    # Use minimal clean fieldnames
    write_csv(rows, ["id", "title", "url", "standards"], os.path.join(out_dir, "math_tasks.csv"))


def export_ela_standards(ela_standards, out_dir):
    rows = []
    for sid, s in ela_standards.items():
        rows.append({
            "id": s.get("id", sid),
            "ela_domain_id": s.get("ela_domain_id", s.get("ccmathcluster_id", "")),
            "ordinal": s.get("ordinal", ""),
            "desc": strip_html(s.get("desc", "")),
        })
    rows.sort(key=lambda r: (int(r["id"]) if r["id"].isdigit() else 0))
    write_csv(rows, ["id", "ela_domain_id", "ordinal", "desc"], os.path.join(out_dir, "ela_standards.csv"))


def export_ela_domains(ela_domains, out_dir):
    rows = []
    for did, d in ela_domains.items():
        rows.append({k: strip_html(v) if isinstance(v, str) else v for k, v in d.items()})
    rows.sort(key=lambda r: (int(r.get("id", 0)) if str(r.get("id", "")).isdigit() else 0))
    if rows:
        write_csv(rows, list(rows[0].keys()), os.path.join(out_dir, "ela_domains.csv"))


def export_dict_table(data, name, out_dir):
    rows = []
    for k, v in data.items():
        if isinstance(v, dict):
            cleaned = {f: strip_html(val) if isinstance(val, str) else val for f, val in v.items()}
            rows.append(cleaned)
        else:
            rows.append({"id": k, "value": v})
    if rows:
        write_csv(rows, list(rows[0].keys()), os.path.join(out_dir, f"{name}.csv"))


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    js_content = fetch_data()

    print("Parsing JSON from JS file...")
    data = parse_js(js_content)

    # 1. Full JSON dump
    print("\nWriting full JSON...")
    write_json(data, os.path.join(OUTPUT_DIR, "coherence_map.json"))

    # 2. Math CSVs
    print("\nExporting math data...")
    export_math_standards(data["standards"], OUTPUT_DIR)
    export_math_clusters(data["clusters"], OUTPUT_DIR)
    export_math_domains(data["domains"], OUTPUT_DIR)
    export_edges(data["edges"], "math_edges.csv", OUTPUT_DIR)
    export_edges(data["nd_edges"], "math_nd_edges.csv", OUTPUT_DIR)
    export_tasks(data["task"], OUTPUT_DIR)

    # 3. ELA CSVs
    print("\nExporting ELA data...")
    export_ela_standards(data["ela_standards"], OUTPUT_DIR)
    export_ela_domains(data["ela_domains"], OUTPUT_DIR)
    export_dict_table(data["ela_course"], "ela_courses", OUTPUT_DIR)
    export_dict_table(data["ela_subject"], "ela_subjects", OUTPUT_DIR)

    print(f"\nDone! All files saved to: {OUTPUT_DIR}")
    print("\nSummary:")
    print(f"  Math standards : {len(data['standards'])}")
    print(f"  Math clusters  : {len(data['clusters'])}")
    print(f"  Math domains   : {len(data['domains'])}")
    print(f"  Math edges     : {len(data['edges'])}")
    print(f"  ND edges       : {len(data['nd_edges'])}")
    print(f"  Tasks          : {len(data['task'])}")
    print(f"  ELA standards  : {len(data['ela_standards'])}")
    print(f"  ELA domains    : {len(data['ela_domains'])}")


if __name__ == "__main__":
    main()
