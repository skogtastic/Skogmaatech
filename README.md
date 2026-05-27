# SEO Crawl Analyser

Turn crawl data into a **prioritised SEO action plan** instantly — no API keys required.

Upload a CSV export from **Screaming Frog** or **Lumar**, and the app extracts key metrics and ranks every issue by SEO impact and implementation effort.

---

## Quickstart

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/seo-crawl-analyser.git
cd seo-crawl-analyser
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run
```bash
streamlit run app.py
```

---

## Project structure

```
├── app.py            # Streamlit UI — all frontend and page layout
├── backend.py        # Data loading, metric extraction, action plan logic
├── requirements.txt  # Python dependencies (streamlit + pandas only)
└── README.md         # This file
```

---

## Input format

| Tool | How to export |
|------|---------------|
| **Screaming Frog** | File → Export → any single-tab CSV (Internal, Response Codes, Page Titles, etc.) |
| **Lumar** | Reports → Crawl Data → Export CSV |

The app auto-detects and normalises column names from both tools.

---

## Deploying to Streamlit Cloud

1. Push the repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io) → New app → select repo
3. Set main file to `app.py` → Deploy

No secrets or environment variables needed.

---

## Metrics analysed

| Category | Signals |
|----------|---------|
| HTTP status | 4xx errors, 5xx errors, redirects |
| Titles | Missing, duplicate, too long (>60 chars), too short (<30 chars) |
| Meta descriptions | Missing, duplicate, too long/short |
| Headings | Missing H1, duplicate H1 |
| Indexability | Non-indexable pages |
| Content | Thin pages (<300 words) |
| Performance | Slow pages (response time >3 s) |
| Architecture | Pages at crawl depth >3, orphan pages (≤1 inlink) |
| Accessibility | Images missing alt text |

## Priority scoring

Each action is scored: **Impact (1–3) × Ease of implementation (1–3) = Priority (1–9)**

Actions are sorted highest score first so you always start with the highest-ROI fixes.
