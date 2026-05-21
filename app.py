"""
Common Core Standards Explorer
Reads from coherence_map.json (scraped from achievethecore.org/coherence-map/)
Run with: streamlit run app.py
"""

import json
import re
from pathlib import Path
import streamlit as st

# ── Config ────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Common Core Explorer",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_FILE = Path(__file__).parent / "coherence_map.json"

# ── Load & index data ─────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    with open(DATA_FILE, encoding="utf-8") as f:
        raw = json.load(f)

    domains   = raw["domains"]        # id → {id, grade, ordinal, name}
    clusters  = raw["clusters"]       # id → {id, ccmathdomain_id, ordinal, name, msa}
    standards = raw["standards"]      # id → {id, ccmathcluster_id, ordinal, desc, progressions, links, ...}
    edges     = raw["edges"]          # [{from, to}, ...]
    nd_edges  = raw["nd_edges"]
    ela_dom   = raw["ela_domains"]    # id → {id, grade, ordinal, desc}
    ela_std   = raw["ela_standards"]  # id → {id, cceladomain_id, ordinal, desc}
    # Modeling tasks — HS real-world problems
    # Note: ela_course/ela_subject are misnamed in the source DB;
    #       they actually hold HS math course names (Algebra 1/2, Geometry / Math 1/2/3)
    tasks         = raw["task"]           # id → {id, name, description, source_name, download_url, ccelacourse_id, ccelasubject_id}
    hs_courses    = raw["ela_course"]     # id → {id, name}  e.g. Algebra 1, Geometry, Algebra 2
    hs_subjects   = raw["ela_subject"]    # id → {id, name}  e.g. Math 1, Math 2, Math 3

    # Build forward/reverse edge maps
    fwd = {}   # standard_id → [standard_id, ...]
    rev = {}
    for e in edges + nd_edges:
        fwd.setdefault(e["from"], []).append(e["to"])
        rev.setdefault(e["to"],   []).append(e["from"])

    # Grade ordering
    grade_order = ["K","1","2","3","4","5","6","7","8","HS"]

    # Math: grade → list of domains (sorted by ordinal)
    grade_to_domains = {}
    for d in domains.values():
        grade_to_domains.setdefault(d["grade"], []).append(d)
    for g in grade_to_domains:
        grade_to_domains[g].sort(key=lambda d: d.get("ordinal",""))

    # Cluster → list of standards (sorted by ordinal)
    cluster_to_standards = {}
    for s in standards.values():
        cluster_to_standards.setdefault(s["ccmathcluster_id"], []).append(s)
    for cid in cluster_to_standards:
        cluster_to_standards[cid].sort(key=lambda s: int(s["ordinal"]) if str(s["ordinal"]).isdigit() else 0)

    # Domain → list of clusters (sorted by ordinal A/B/C)
    domain_to_clusters = {}
    for c in clusters.values():
        domain_to_clusters.setdefault(c["ccmathdomain_id"], []).append(c)
    for did in domain_to_clusters:
        domain_to_clusters[did].sort(key=lambda c: c.get("ordinal",""))

    # ELA: grade → list of domains
    ela_grade_to_domains = {}
    for d in ela_dom.values():
        ela_grade_to_domains.setdefault(d["grade"], []).append(d)
    for g in ela_grade_to_domains:
        ela_grade_to_domains[g].sort(key=lambda d: d.get("ordinal",""))

    # ELA domain → list of standards
    ela_domain_to_standards = {}
    for s in ela_std.values():
        ela_domain_to_standards.setdefault(s["cceladomain_id"], []).append(s)
    for did in ela_domain_to_standards:
        ela_domain_to_standards[did].sort(key=lambda s: int(s["ordinal"]) if str(s["ordinal"]).isdigit() else 0)

    # Group tasks by hs_course and hs_subject for the Modeling Tasks page
    course_to_tasks  = {}
    subject_to_tasks = {}
    for t in tasks.values():
        cid = t.get("ccelacourse_id","")
        sid = t.get("ccelasubject_id","")
        if cid:
            course_to_tasks.setdefault(cid, []).append(t)
        if sid:
            subject_to_tasks.setdefault(sid, []).append(t)

    return {
        "domains": domains,
        "clusters": clusters,
        "standards": standards,
        "ela_dom": ela_dom,
        "ela_std": ela_std,
        "tasks": tasks,
        "hs_courses": hs_courses,
        "hs_subjects": hs_subjects,
        "course_to_tasks": course_to_tasks,
        "subject_to_tasks": subject_to_tasks,
        "fwd": fwd,
        "rev": rev,
        "grade_order": grade_order,
        "grade_to_domains": grade_to_domains,
        "domain_to_clusters": domain_to_clusters,
        "cluster_to_standards": cluster_to_standards,
        "ela_grade_to_domains": ela_grade_to_domains,
        "ela_domain_to_standards": ela_domain_to_standards,
    }


def strip_html(html: str) -> str:
    if not html:
        return ""
    return re.sub(r"<[^>]+>", " ", html).replace("&nbsp;", " ").replace("&rsquo;", "'").strip()


def render_html(html: str) -> str:
    """Light cleanup for st.markdown — strip bad tags, keep structure."""
    if not html:
        return ""
    # Remove script/style
    html = re.sub(r"<(script|style)[^>]*>.*?</(script|style)>", "", html, flags=re.DOTALL)
    # Replace h1-h6 with bold
    html = re.sub(r"<h[1-6][^>]*>(.*?)</h[1-6]>", r"**\1**\n", html, flags=re.DOTALL)
    # Replace <p> with newlines
    html = re.sub(r"<p[^>]*>", "", html)
    html = re.sub(r"</p>", "\n\n", html)
    # Replace <br> with newline
    html = re.sub(r"<br\s*/?>", "\n", html)
    # Replace <li> items
    html = re.sub(r"<li[^>]*>(.*?)</li>", r"- \1\n", html, flags=re.DOTALL)
    # Strip remaining tags
    html = re.sub(r"<[^>]+>", "", html)
    # Fix entities
    html = html.replace("&nbsp;", " ").replace("&rsquo;", "'").replace("&ldquo;", '"').replace("&rdquo;", '"').replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    return html.strip()


# ── Shared helpers ────────────────────────────────────────────────────────────
GRADE_LABELS = {
    "K": "Kindergarten", "1": "Grade 1", "2": "Grade 2", "3": "Grade 3",
    "4": "Grade 4", "5": "Grade 5", "6": "Grade 6", "7": "Grade 7",
    "8": "Grade 8", "HS": "High School",
}

MSA_LABELS = {"1": "Major", "2": "Supporting", "3": "Additional", "0": ""}

def msa_badge(msa):
    colors = {"1": "#d32f2f", "2": "#1976d2", "3": "#388e3c"}
    labels = {"1": "Major", "2": "Supporting", "3": "Additional"}
    c = colors.get(str(msa), "#888")
    l = labels.get(str(msa), "")
    if not l:
        return ""
    return f'<span style="background:{c};color:white;padding:2px 8px;border-radius:10px;font-size:0.75em;margin-left:6px">{l}</span>'


def pill(label, color="#555"):
    return f'<span style="background:{color};color:white;padding:2px 8px;border-radius:10px;font-size:0.75em;margin-right:4px">{label}</span>'


# ── Standard detail renderer ──────────────────────────────────────────────────
def show_standard_detail(sid: str, d: dict):
    clusters  = d["clusters"]
    domains   = d["domains"]
    standards = d["standards"]
    fwd       = d["fwd"]
    rev       = d["rev"]

    s = standards.get(sid)
    if not s:
        st.error("Standard not found.")
        return

    cid = s["ccmathcluster_id"]
    cluster = clusters.get(cid, {})
    did = cluster.get("ccmathdomain_id","")
    domain  = domains.get(did, {})
    grade   = domain.get("grade","")

    # Breadcrumb
    st.caption(f"📍 {GRADE_LABELS.get(grade, grade)} → {domain.get('ordinal','')} {domain.get('name','')} → Cluster {cluster.get('ordinal','')}")

    # Standard text
    st.markdown(f"### {render_html(s.get('desc',''))}", unsafe_allow_html=False)

    msa = cluster.get("msa","")
    badge = msa_badge(msa)
    if badge:
        st.markdown(f"Cluster emphasis: {badge}", unsafe_allow_html=True)

    st.divider()
    col1, col2 = st.columns([1, 1])

    # Left: Progressions + Example
    with col1:
        prog = render_html(s.get("progressions",""))
        if prog:
            st.markdown("#### 📈 How This Concept Develops")
            st.markdown(prog)
        else:
            st.markdown("#### 📈 How This Concept Develops")
            st.caption("No progressions note available for this standard.")

        ex = render_html(s.get("example_problem",""))
        if ex:
            st.markdown("#### ✏️ Example Problem")
            with st.expander("Show example problem"):
                st.markdown(ex)
                url = s.get("example_problem_url","")
                attr = s.get("example_problem_attribution","")
                if url:
                    st.markdown(f"[Open PDF]({url})")
                if attr:
                    st.caption(f"Source: {attr}")

    # Right: Curated links + connections
    with col2:
        links = s.get("links") or []
        if links:
            st.markdown("#### 🔗 Curated Resources")
            for cat in links:
                cat_name = cat.get("name","")
                cat_links = cat.get("links") or []
                if cat_links:
                    with st.expander(f"{cat_name} ({len(cat_links)})"):
                        for lnk in cat_links:
                            url = lnk.get("url","")
                            name = lnk.get("name","")
                            if url and not url.startswith("http"):
                                url = "https://achievethecore.org" + url
                            if url:
                                st.markdown(f"- [{name}]({url})")
                            else:
                                st.markdown(f"- {name}")

        # Course framework flags
        flags = []
        if s.get("traditional_course_frameworks_a1") == "1": flags.append("Traditional: Algebra I")
        if s.get("traditional_course_frameworks_g")  == "1": flags.append("Traditional: Geometry")
        if s.get("traditional_course_frameworks_a2") == "1": flags.append("Traditional: Algebra II")
        if s.get("integrated_course_frameworks_m1")  == "1": flags.append("Integrated: Math I")
        if s.get("integrated_course_frameworks_m2")  == "1": flags.append("Integrated: Math II")
        if s.get("integrated_course_frameworks_m3")  == "1": flags.append("Integrated: Math III")
        if s.get("modeling") == "1": flags.append("Modeling standard ★")
        if s.get("wap") == "1": flags.append("Widely Applicable Prerequisite")
        if s.get("md") == "1": flags.append("Measurement & Data emphasis")
        if flags:
            st.markdown("#### 🏷️ Course Placement")
            for f in flags:
                st.markdown(f"- {f}")

        # Connections
        prereqs = rev.get(sid, [])
        leads_to = fwd.get(sid, [])
        if prereqs or leads_to:
            st.markdown("#### 🔁 Coherence Connections")
        if prereqs:
            with st.expander(f"Builds on ({len(prereqs)} standards)"):
                for pid in prereqs:
                    ps = standards.get(pid, {})
                    pdesc = strip_html(ps.get("desc",""))[:120]
                    if st.button(f"← {pdesc}…", key=f"prev_{sid}_{pid}"):
                        st.session_state["selected_std"] = pid
                        st.rerun()
        if leads_to:
            with st.expander(f"Leads to ({len(leads_to)} standards)"):
                for nid in leads_to:
                    ns = standards.get(nid, {})
                    ndesc = strip_html(ns.get("desc",""))[:120]
                    if st.button(f"→ {ndesc}…", key=f"next_{sid}_{nid}"):
                        st.session_state["selected_std"] = nid
                        st.rerun()


# ── Pages ─────────────────────────────────────────────────────────────────────
def page_overview(d):
    st.title("📚 Common Core Standards — Explorer")
    st.markdown("""
### What is Common Core?

The **Common Core State Standards (CCSS)** are a set of academic expectations for what K–12 students in the United States should know and be able to do in **Mathematics** and **English Language Arts (ELA)** at each grade level. They were developed in 2010 and adopted by most U.S. states.

The goal is *coherence*: each standard builds deliberately on what came before, so students develop deep understanding rather than isolated skills.

---
### How are the standards organized?

```
Subject (Math or ELA)
 └── Grade (K, 1, 2 … 8, High School)
      └── Domain  (e.g. "Operations & Algebraic Thinking")
           └── Cluster  (e.g. "Understand addition as putting together")
                └── Standard  (a specific, measurable learning goal)
```

**Math standards** are also tagged by emphasis:
- 🔴 **Major** — the heart of each grade's instruction (~65–75% of time)
- 🔵 **Supporting** — supports and strengthens major work
- 🟢 **Additional** — important but not the main focus

---
### What's in this explorer?
""")

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Math Standards", len(d["standards"]))
    col2.metric("Coherence Links", len(d["fwd"]))
    col3.metric("ELA Standards", len(d["ela_std"]))
    col4.metric("Curated Resources", sum(
        len(lnk.get("links") or [])
        for s in d["standards"].values()
        for lnk in (s.get("links") or [])
    ))
    col5.metric("Modeling Tasks", len(d["tasks"]))

    st.markdown("""
Each standard in this explorer includes (where available):
- The **standard text** itself
- A **progressions note** — how the concept develops and why it matters
- An **example problem** with a PDF link
- **Curated tasks, assessment items, and lessons** from Illustrative Mathematics, PARCC, and others
- **Coherence connections** — what each standard builds on and leads to
- **Course placement** for high school (Traditional A1/Geometry/A2 or Integrated M1/M2/M3)
- **Modeling Tasks** — 17 open-ended real-world problems tagged ★, organized by HS course sequence

Use the **sidebar** to navigate to Math, ELA, Modeling Tasks, or Search.

---
*Data source: [Achieve the Core Coherence Map](https://achievethecore.org/coherence-map/) — CC0 public domain.*
""")


def page_math(d):
    grade_order        = d["grade_order"]
    grade_to_domains   = d["grade_to_domains"]
    domain_to_clusters = d["domain_to_clusters"]
    cluster_to_stds    = d["cluster_to_standards"]
    standards          = d["standards"]

    st.title("➕ Math Standards")

    # Sidebar controls
    available_grades = [g for g in grade_order if g in grade_to_domains]
    grade = st.sidebar.selectbox(
        "Grade", available_grades,
        format_func=lambda g: GRADE_LABELS.get(g, g),
        key="math_grade"
    )

    domains_in_grade = grade_to_domains.get(grade, [])
    domain = st.sidebar.selectbox(
        "Domain",
        domains_in_grade,
        format_func=lambda dm: f"{dm['ordinal']} — {dm['name']}",
        key="math_domain"
    )

    if not domain:
        st.info("Select a grade and domain in the sidebar.")
        return

    did = domain["id"]
    st.subheader(f"{GRADE_LABELS.get(grade, grade)} · {domain['ordinal']} — {domain['name']}")

    selected_sid = st.session_state.get("selected_std")

    clusters_in_domain = domain_to_clusters.get(did, [])
    if not clusters_in_domain:
        st.warning("No clusters found for this domain.")
        return

    # If a standard is selected and belongs here, show its detail
    if selected_sid and selected_sid in standards:
        s = standards[selected_sid]
        cid = s["ccmathcluster_id"]
        cluster = d["clusters"].get(cid, {})
        if cluster.get("ccmathdomain_id") == did:
            if st.button("← Back to domain", key="back_btn"):
                st.session_state["selected_std"] = None
                st.rerun()
            st.divider()
            show_standard_detail(selected_sid, d)
            return

    # Show all clusters and their standards
    for cluster in clusters_in_domain:
        cid = cluster["id"]
        msa = cluster.get("msa","")
        badge = msa_badge(msa)
        st.markdown(
            f"**Cluster {cluster['ordinal']}: {cluster['name']}** {badge}",
            unsafe_allow_html=True
        )

        stds = cluster_to_stds.get(cid, [])
        for s in stds:
            desc = strip_html(s.get("desc",""))
            has_prog = bool(s.get("progressions","").strip())
            has_ex   = bool(s.get("example_problem","").strip())
            n_links  = sum(len(lnk.get("links") or []) for lnk in (s.get("links") or []))
            icons = ""
            if has_prog: icons += " 📈"
            if has_ex:   icons += " ✏️"
            if n_links:  icons += f" 🔗{n_links}"

            with st.expander(f"**{s['ordinal']}.** {desc[:120]}{'…' if len(desc)>120 else ''}{icons}"):
                show_standard_detail(s["id"], d)
        st.markdown("")


def page_ela(d):
    ela_grade_to_domains   = d["ela_grade_to_domains"]
    ela_domain_to_stds     = d["ela_domain_to_standards"]
    ela_dom                = d["ela_dom"]
    grade_order            = d["grade_order"]

    st.title("📖 ELA / Literacy Standards")

    ela_grades = [g for g in grade_order if g in ela_grade_to_domains]
    # Also add any grades not in grade_order
    for g in sorted(ela_grade_to_domains):
        if g not in ela_grades:
            ela_grades.append(g)

    grade = st.sidebar.selectbox(
        "Grade", ela_grades,
        format_func=lambda g: GRADE_LABELS.get(g, f"Grade {g}"),
        key="ela_grade"
    )

    domains_in_grade = ela_grade_to_domains.get(grade, [])
    domain = st.sidebar.selectbox(
        "Domain",
        domains_in_grade,
        format_func=lambda dm: f"{dm['ordinal']} — {dm['desc']}",
        key="ela_domain"
    )

    if not domain:
        st.info("Select a grade and domain in the sidebar.")
        return

    did = domain["id"]
    st.subheader(f"{GRADE_LABELS.get(grade, grade)} · {domain['ordinal']} — {domain['desc']}")

    stds = ela_domain_to_stds.get(did, [])
    if not stds:
        st.warning("No standards found for this domain.")
        return

    for s in stds:
        desc = strip_html(s.get("desc",""))
        st.markdown(f"**{s['ordinal']}.** {desc}")


def page_search(d):
    st.title("🔍 Search Standards")
    query = st.text_input("Search standard text, progressions, or example problems", placeholder="e.g. fractions, linear equations, phonics")

    if not query or len(query) < 2:
        st.caption("Type at least 2 characters to search.")
        return

    q = query.lower()
    results_math = []
    for s in d["standards"].values():
        text = " ".join([
            strip_html(s.get("desc","")),
            strip_html(s.get("progressions","")),
            strip_html(s.get("example_problem","")),
        ]).lower()
        if q in text:
            cid = s["ccmathcluster_id"]
            cluster = d["clusters"].get(cid, {})
            did = cluster.get("ccmathdomain_id","")
            domain = d["domains"].get(did, {})
            results_math.append((s, cluster, domain))

    results_ela = []
    for s in d["ela_std"].values():
        if q in strip_html(s.get("desc","")).lower():
            dom = d["ela_dom"].get(s.get("cceladomain_id",""), {})
            results_ela.append((s, dom))

    total = len(results_math) + len(results_ela)
    st.markdown(f"**{total} results** for *{query}*")

    if results_math:
        st.markdown(f"#### Math ({len(results_math)})")
        for s, cluster, domain in results_math[:50]:
            grade = domain.get("grade","")
            label = f"{GRADE_LABELS.get(grade,grade)} · {domain.get('ordinal','')} · {strip_html(s.get('desc',''))[:100]}"
            with st.expander(label):
                show_standard_detail(s["id"], d)

    if results_ela:
        st.markdown(f"#### ELA ({len(results_ela)})")
        for s, dom in results_ela[:50]:
            grade = dom.get("grade","")
            label = f"{GRADE_LABELS.get(grade,grade)} · {dom.get('ordinal','')} {dom.get('desc','')} · {strip_html(s.get('desc',''))[:100]}"
            st.markdown(f"- **{s['ordinal']}.** {strip_html(s.get('desc',''))}")


# ── Modeling Tasks page ───────────────────────────────────────────────────────
def page_modeling_tasks(d):
    tasks       = d["tasks"]
    hs_courses  = d["hs_courses"]
    hs_subjects = d["hs_subjects"]

    st.title("★ Modeling Tasks")
    st.markdown("""
Modeling tasks are open-ended, real-world problems where students apply mathematics to situations outside the classroom.
They are a distinct category in the Common Core — marked with a **★** — and are intended for **High School** students.

These 17 tasks come from PARCC, OECD, Illustrative Mathematics, Smarter Balanced, and Student Achievement Partners.
Each is linked to one or more HS course sequences (Traditional: Algebra 1/Geometry/Algebra 2, or Integrated: Math 1/2/3).
""")

    st.divider()

    # Build course/subject lookup
    course_names  = {v["id"]: v["name"].strip() for v in hs_courses.values()}
    subject_names = {v["id"]: v["name"].strip() for v in hs_subjects.values()}

    # Sort by order_number
    sorted_tasks = sorted(tasks.values(), key=lambda t: int(t.get("order_number","99")))

    for t in sorted_tasks:
        cid = t.get("ccelacourse_id","")
        sid = t.get("ccelasubject_id","")
        course_label  = course_names.get(cid, "")
        subject_label = subject_names.get(sid, "")

        badges = ""
        if course_label:
            badges += pill(f"Traditional: {course_label}", "#5c35a0")
        if subject_label:
            badges += pill(f"Integrated: {subject_label}", "#1565c0")

        header = f"**{t.get('name','')}**"
        with st.expander(header):
            if badges:
                st.markdown(badges, unsafe_allow_html=True)
                st.markdown("")

            desc = t.get("description","").strip()
            if desc:
                st.markdown(desc)

            source = t.get("source_name","").strip()
            if source:
                st.caption(f"Source: {source}")

            dl = t.get("download_url","")
            if dl:
                if not dl.startswith("http"):
                    dl = "https://achievethecore.org" + dl
                st.markdown(f"[Open task →]({dl})")


# ── Sidebar nav ───────────────────────────────────────────────────────────────
def main():
    d = load_data()

    st.sidebar.title("📚 CC Explorer")
    page = st.sidebar.radio(
        "Navigate to",
        ["Overview", "Math Standards", "ELA Standards", "Modeling Tasks", "Search"],
        key="nav_page"
    )

    if page == "Overview":
        page_overview(d)
    elif page == "Math Standards":
        page_math(d)
    elif page == "ELA Standards":
        page_ela(d)
    elif page == "Modeling Tasks":
        page_modeling_tasks(d)
    elif page == "Search":
        page_search(d)


if __name__ == "__main__":
    main()
