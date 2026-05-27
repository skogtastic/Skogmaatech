# SEO Crawl Analyser

Turn crawl data into a **prioritised SEO action plan** in seconds.

Upload a CSV export from **Screaming Frog** or **Lumar**, and the app extracts
key metrics, then uses Claude to rank every issue by SEO impact and
implementation effort — so you know exactly what to fix first.

---

## What it does

1. **Parses** your crawl CSV (Screaming Frog or Lumar format)
2. **Extracts** ~20 common SEO signals: broken links, missing tags, thin content, slow pages, etc.
3. **Sends** the stats to Claude with a senior-SEO-consultant prompt
4. **Returns** a prioritised bullet-list action plan ranked by `Impact × Effort`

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

### 3. Set your Anthropic API key

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

Or create a `.streamlit/secrets.toml` file (never commit this):

```toml
ANTHROPIC_API_KEY = "sk-ant-..."
```

### 4. Run the app

```bash
streamlit run app.py
```

---

## Project structure

```
├── app.py            # Streamlit UI — all frontend and page layout
├── backend.py        # Data loading, metric extraction, Claude API call
├── requirements.txt  # Python dependencies
└── README.md         # This file
```

---

## Input format

| Tool | How to export |
|------|---------------|
| **Screaming Frog** | File → Export → All Tabs (CSV) **or** any single-tab CSV |
| **Lumar** | Reports → Crawl Data → Export CSV |

The app auto-detects column names from both tools. If columns are missing,
those metrics are simply skipped.

---

## Deploying to Streamlit Cloud

1. Push the repo to GitHub (make sure `.streamlit/secrets.toml` is in `.gitignore`)
2. Go to [share.streamlit.io](https://share.streamlit.io) → New app → select repo
3. Under **Advanced settings → Secrets**, paste:
   ```
   ANTHROPIC_API_KEY = "sk-ant-..."
   ```
4. Deploy — done.

---

## Metrics analysed

| Category | Signals |
|----------|---------|
| HTTP status | 4xx errors, 5xx errors, redirects |
| Titles | Missing, duplicate, too long (>60 chars), too short (<30 chars) |
| Meta descriptions | Missing, duplicate, too long (>160 chars), too short (<70 chars) |
| Headings | Missing H1, duplicate H1 |
| Indexability | Non-indexable pages |
| Content | Thin content (<300 words) |
| Performance | Slow pages (response time >3s) |
| Architecture | Pages at crawl depth >3, pages with ≤1 inlink |
| Accessibility | Images missing alt text |

---

## Limitations (MVP)

- Analyses **statistics only** — does not read individual URLs or page content
- Best results with full-site crawls (500+ URLs)
- Large files (>50 MB) may be slow to parse in the browser

---

## License

MIT
