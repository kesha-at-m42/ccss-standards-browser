# CCSS Standards Browser

An interactive explorer for the **Common Core State Standards (CCSS)** — Math and ELA/Literacy, K–12.

Built with [Streamlit](https://streamlit.io). Data sourced from the [Achieve the Core Coherence Map](https://achievethecore.org/coherence-map/) (CC0 public domain).

## What's inside

- **Math Standards** — browse by grade (K–8, HS) and domain. Each standard shows its full text, progressions narrative, example problems, curated tasks/assessments, course placement, and coherence connections to other standards.
- **ELA Standards** — browse by grade and strand (Reading, Writing, Speaking, Language).
- **Modeling Tasks** — 17 real-world open-ended problems tagged ★, organized by HS course sequence.
- **Search** — full-text search across all Math and ELA standards.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Data

`coherence_map.json` contains all 10 data sections scraped from the Achieve the Core Coherence Map:

| Section | Count |
|---|---|
| Math standards | 480 |
| Math coherence links | 757 + 283 |
| ELA standards | 985 |
| Modeling tasks | 17 |
| Curated resource links | 469 |

Data is CC0 (public domain) per the [source repository](https://github.com/achievethecore/atc-coherence-map).
