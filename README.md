# CCSS Standards Browser

An interactive explorer for the **Common Core State Standards (CCSS)** — Math and ELA/Literacy, K–12.

Built with [Streamlit](https://streamlit.io). Data sourced from the [Achieve the Core Coherence Map](https://achievethecore.org/coherence-map/) (CC0 public domain).

## Access

| | Link |
|---|---|
| 🌐 **Live app** | https://ccss-standards-browser-vvc6ctzkixcssqnztjptka.streamlit.app/ |
| 💻 **Source code** | https://github.com/kesha-at-m42/ccss-standards-browser |

> The live app updates automatically whenever changes are pushed to the `master` branch.
> **Access is invite-only.** To get access to the live app, message Kesha — she'll add your email in Streamlit's sharing settings.

## What's inside

- **Math Standards** — browse by grade (K–8, HS) and domain. Each standard shows its full text, progressions narrative, example problems, curated tasks/assessments, course placement, and coherence connections to other standards.
- **ELA Standards** — browse by grade and strand (Reading, Writing, Speaking, Language).
- **Modeling Tasks** — 17 real-world open-ended problems tagged ★, organized by HS course sequence.
- **Search** — full-text search across all Math and ELA standards.

## Using with AI (Claude, ChatGPT, etc.)

To load this dataset as context for an AI assistant:

- **For schema and structure questions** — paste `ccss_context.md` into the conversation. It explains the full data model, field meanings, and how to query across tables without needing the raw JSON.
- **For specific standard lookups** — attach the relevant CSV (e.g. `math_standards.csv`) and ask your question.
- **For deep analysis** — the full `coherence_map.json` (2.3MB) can be attached to Claude's context directly.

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

## Legal & attribution

**Coherence map data** (progressions, curated links, connections, modeling tasks)
Sourced from [achievethecore.org/coherence-map](https://achievethecore.org/coherence-map/) by [Student Achievement Partners](https://achievethecore.org/). Released under [CC0 1.0 Universal (Public Domain)](https://creativecommons.org/publicdomain/zero/1.0/) via the [open-source repository](https://github.com/achievethecore/atc-coherence-map).

**Common Core State Standards text**
© Copyright 2010 National Governors Association Center for Best Practices and Council of Chief State School Officers. All rights reserved. Used here in accordance with the [NGA/CCSSO public license](http://www.corestandards.org/public-license/), which permits free use with attribution for educational and non-commercial purposes.
