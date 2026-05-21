# CCSS Data — AI Context Reference

Use this file to load context about the Common Core State Standards dataset into an AI assistant (Claude, ChatGPT, etc.). It describes the full data schema, key concepts, and how the pieces relate — without requiring the AI to parse the full 2.3MB JSON.

For deeper queries, point the AI at specific CSVs or sections of `coherence_map.json`.

---

## What is CCSS?

The **Common Core State Standards (CCSS)** define what K–12 students in the US should know in **Mathematics** and **ELA/Literacy** at each grade level. They were published in 2010 by the National Governors Association (NGA) and Council of Chief State School Officers (CCSSO).

The key design principle is **coherence**: every standard builds deliberately on prior grades and prepares for future ones. Standards are not isolated skills — they form a connected progression from Kindergarten through Grade 12.

---

## Data source

Scraped from [achievethecore.org/coherence-map](https://achievethecore.org/coherence-map/) (`/coherence-map/data.js`).
Source repo: [github.com/achievethecore/atc-coherence-map](https://github.com/achievethecore/atc-coherence-map) — CC0 public domain.
Standards text © 2010 NGA/CCSSO, used under the [public license](http://www.corestandards.org/public-license/).

---

## Data files

| File | Rows | Description |
|---|---|---|
| `coherence_map.json` | — | Full authoritative source, all 10 sections, HTML preserved |
| `math_standards.csv` | 480 | All math standards with descriptions, progressions, example problems, flags |
| `math_standards_links.csv` | 469 | Curated resource links per standard (Tasks, Assessments, Lessons) |
| `math_clusters.csv` | 148 | Clusters grouping standards within a domain |
| `math_domains.csv` | 63 | Domains grouping clusters within a grade |
| `math_edges.csv` | 757 | Directed coherence connections between standards |
| `math_nd_edges.csv` | 283 | Non-domain cross-connections between standards |
| `math_tasks.csv` | 17 | High school modeling tasks (real-world open problems) |
| `ela_standards.csv` | 985 | All ELA/Literacy standards |
| `ela_domains.csv` | 70 | ELA domains (strands) by grade |
| `ela_courses.csv` | 4 | HS Traditional course names (Algebra 1, Geometry, Algebra 2, Algebra 3) |
| `ela_subjects.csv` | 3 | HS Integrated course names (Math 1, Math 2, Math 3) |

---

## Math structure

### Hierarchy
```
Grade (K, 1, 2 … 8, HS)
 └── Domain  (e.g. "Operations & Algebraic Thinking")
      └── Cluster  (e.g. "Understand addition as putting together and adding to")
           └── Standard  (a specific, measurable learning goal)
```

### Key relationships (foreign keys)
- `math_standards.ccmathcluster_id` → `math_clusters.id`
- `math_clusters.ccmathdomain_id` → `math_domains.id`
- `math_domains.grade` → one of: K, 1, 2, 3, 4, 5, 6, 7, 8, HS
- `math_edges.from` / `math_edges.to` → `math_standards.id` (directed: from=prerequisite, to=successor)
- `math_standards_links.standard_id` → `math_standards.id`

### Cluster emphasis (math_clusters.msa)
- `1` = **Major** — where the most instructional time should go (~65–75% of the year)
- `2` = **Supporting** — reinforces and connects to major work
- `3` = **Additional** — important but not the primary focus

### Standard flags (math_standards)
- `modeling = 1` — modeling standard, tagged with ★ in official docs
- `wap = 1` — "Widely Applicable Prerequisite" for college math
- `md = 1` — Measurement & Data domain emphasis
- `traditional_a1/g/a2 = 1` — standard appears in Traditional HS sequence (Algebra 1 / Geometry / Algebra 2)
- `integrated_m1/m2/m3 = 1` — standard appears in Integrated HS sequence (Math 1 / 2 / 3)

### Rich content per standard
- `desc` — the standard statement
- `progressions` — pedagogical note explaining how this concept develops and why (297 of 480 standards)
- `example_problem` — a worked example task with full text (326 of 480)
- `example_problem_url` — PDF link (usually Illustrative Mathematics)
- `example_problem_attribution` — source credit

### Curated links (math_standards_links.csv)
Each row is one resource linked to a standard. Categories:
- `Tasks` — classroom tasks
- `Prior Grade-Level Tasks` — prerequisite tasks from earlier grades
- `Assessment Items` / `Assessment Item` / `Assessments` — test items
- `Lessons` — full lesson materials

### Modeling tasks (math_tasks.csv)
17 open-ended real-world problems for HS students. Fields:
- `name`, `description`, `source_name`, `download_url`
- `ccelacourse_id` → links to `ela_courses.csv` (Traditional HS course)
- `ccelasubject_id` → links to `ela_subjects.csv` (Integrated HS course)
- Note: `ela_course` / `ela_subject` are misnamed in the source DB — they are math course labels, not ELA

---

## ELA structure

### Hierarchy
```
Grade (K, 1, 2 … 8, 9-10, 11-12)
 └── Domain / Strand  (e.g. "Reading: Literature", "Writing", "Language")
      └── Standard  (a specific skill expectation)
```

### Key relationships
- `ela_standards.cceladomain_id` → `ela_domains.id`
- `ela_domains.grade` — grade level
- `ela_domains.ordinal` — strand abbreviation (RL, RI, W, SL, L, RF)

### ELA strands
| Abbreviation | Full name |
|---|---|
| RL | Reading: Literature |
| RI | Reading: Informational Text |
| RF | Reading: Foundational Skills |
| W  | Writing |
| SL | Speaking & Listening |
| L  | Language |

### Key difference from Math
ELA standards repeat the **same skill expectations** across all grades — what changes is the complexity of texts and tasks, not the skills. This is called the "staircase of complexity." ELA standards have no progressions notes, example problems, or coherence connections in this dataset.

---

## Coherence connections (edges)

`math_edges.csv` and `math_nd_edges.csv` together form the coherence graph.

- Each row is a directed edge: `from` (prerequisite standard) → `to` (successor standard)
- `math_edges` = primary connections within and across domains
- `math_nd_edges` = non-domain cross-connections (e.g. fractions connecting to ratios)
- Together: 1,040 connections across 480 standards
- To find what a standard builds on: filter rows where `to = standard_id`
- To find what a standard leads to: filter rows where `from = standard_id`

---

## Common queries

**What grade does standard X belong to?**
`math_standards` → `ccmathcluster_id` → `math_clusters.ccmathdomain_id` → `math_domains.grade`

**What are all Major standards in Grade 4?**
Filter `math_domains` where `grade = 4`, get domain IDs → filter `math_clusters` where `ccmathdomain_id` in those IDs and `msa = 1` → filter `math_standards` by cluster IDs.

**What does standard X build on?**
Filter `math_edges` + `math_nd_edges` where `to = X`, look up the `from` standard IDs in `math_standards`.

**What resources exist for standard X?**
Filter `math_standards_links` where `standard_id = X`.

**Which standards appear in Algebra 1?**
Filter `math_standards` where `traditional_a1 = 1`.
