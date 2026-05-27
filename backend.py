import pandas as pd
import anthropic
import json
import io


# ── Column normalisation ──────────────────────────────────────────────────────

COLUMN_ALIASES = {
    # Status / HTTP
    "status_code": ["status_code", "status", "http_status", "http status code",
                    "response_code", "statuscode"],
    # Title
    "title": ["title", "page title", "meta title", "title_1", "title 1"],
    "title_length": ["title_length", "title length", "title_1_length",
                     "title 1 length", "title length (characters)"],
    "title_pixel_width": ["title_1_pixel_width", "title pixel width",
                          "title_pixel_width"],
    # Meta description
    "meta_description": ["meta_description", "meta description",
                         "meta_description_1", "meta description 1"],
    "meta_description_length": ["meta_description_length",
                                "meta description length",
                                "meta_description_1_length",
                                "meta description 1 length",
                                "meta description length (characters)"],
    # Headings
    "h1": ["h1_1", "h1 1", "h1", "h1 text"],
    "h2": ["h2_1", "h2 1", "h2", "h2 text"],
    # URLs / links
    "url": ["address", "url", "page", "page url", "full url"],
    "inlinks": ["inlinks", "inlink count", "inlinks_total",
                "unique inlinks", "internal inlinks"],
    "outlinks": ["outlinks", "outlink count", "outlinks_total"],
    "word_count": ["word_count", "word count", "wordcount"],
    # Canonical
    "canonical": ["canonical_link_element_1", "canonical link element 1",
                  "canonical", "canonical url"],
    # Indexability
    "indexability": ["indexability", "is_indexable", "indexable",
                     "index status", "noindex"],
    "indexability_status": ["indexability_status", "indexability status",
                            "noindex reason"],
    # Redirect
    "redirect_url": ["redirect_url", "redirect url",
                     "redirect_uri", "final redirect url"],
    # Content
    "content_type": ["content_type", "content type", "mime type"],
    # Depth / crawl
    "crawl_depth": ["crawl_depth", "crawl depth", "depth",
                    "click depth", "clicks to page"],
    # Page size
    "size": ["size", "page size", "size (bytes)", "html size (bytes)"],
    # Response time
    "response_time": ["response_time", "response time",
                      "load time", "response time (seconds)"],
    # Images
    "images_missing_alt": ["images_missing_alt", "images missing alt",
                           "missing alt text", "img missing alt"],
    # Schema / structured data
    "structured_data": ["structured_data", "structured data",
                        "schema", "schema markup"],
}


def normalise_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Return df with columns renamed to canonical names where possible."""
    lower_map = {c.lower().strip(): c for c in df.columns}
    rename = {}
    for canonical, aliases in COLUMN_ALIASES.items():
        if canonical in df.columns:
            continue  # already correct
        for alias in aliases:
            if alias.lower() in lower_map:
                original = lower_map[alias.lower()]
                rename[original] = canonical
                break
    return df.rename(columns=rename)


# ── Data loading ──────────────────────────────────────────────────────────────

def load_crawl_data(uploaded_file) -> pd.DataFrame:
    """Load and normalise a Screaming Frog or Lumar CSV export."""
    content = uploaded_file.read()

    # Try comma then semicolon delimiters
    for sep in [",", ";"]:
        try:
            df = pd.read_csv(io.BytesIO(content), sep=sep,
                             low_memory=False, on_bad_lines="skip",
                             encoding="utf-8-sig")
            if len(df.columns) > 1:
                break
        except Exception:
            continue

    df.columns = [str(c).strip() for c in df.columns]
    df = normalise_columns(df)
    return df


# ── Stats helper ──────────────────────────────────────────────────────────────

def _safe_int(df, col) -> int:
    return int(df[col].notna().sum()) if col in df.columns else 0


def _count_value(df, col, value) -> int:
    if col not in df.columns:
        return 0
    s = df[col].astype(str).str.strip().str.lower()
    return int((s == str(value).lower()).sum())


def generate_seo_summary(df: pd.DataFrame) -> dict:
    """Extract key SEO metrics from the normalised dataframe."""
    total = len(df)

    # Status codes
    status_4xx = status_5xx = redirects = 0
    if "status_code" in df.columns:
        codes = pd.to_numeric(df["status_code"], errors="coerce")
        status_4xx = int(((codes >= 400) & (codes < 500)).sum())
        status_5xx = int(((codes >= 500) & (codes < 600)).sum())
        redirects = int(((codes >= 300) & (codes < 400)).sum())

    # Titles
    missing_titles = 0
    duplicate_titles = 0
    long_titles = 0
    short_titles = 0
    if "title" in df.columns:
        missing_titles = int(df["title"].isna().sum() +
                             (df["title"].astype(str).str.strip() == "").sum())
    if "title_length" in df.columns:
        tl = pd.to_numeric(df["title_length"], errors="coerce")
        long_titles = int((tl > 60).sum())
        short_titles = int(((tl < 30) & (tl > 0)).sum())
    if "title" in df.columns:
        filled = df["title"].dropna()
        filled = filled[filled.astype(str).str.strip() != ""]
        duplicate_titles = int(filled.duplicated().sum())

    # Meta descriptions
    missing_meta = 0
    long_meta = 0
    short_meta = 0
    duplicate_meta = 0
    if "meta_description" in df.columns:
        missing_meta = int(df["meta_description"].isna().sum() +
                           (df["meta_description"].astype(str).str.strip() == "").sum())
        dup_filled = df["meta_description"].dropna()
        dup_filled = dup_filled[dup_filled.astype(str).str.strip() != ""]
        duplicate_meta = int(dup_filled.duplicated().sum())
    if "meta_description_length" in df.columns:
        ml = pd.to_numeric(df["meta_description_length"], errors="coerce")
        long_meta = int((ml > 160).sum())
        short_meta = int(((ml < 70) & (ml > 0)).sum())

    # H1
    missing_h1 = duplicate_h1 = 0
    if "h1" in df.columns:
        missing_h1 = int(df["h1"].isna().sum() +
                         (df["h1"].astype(str).str.strip() == "").sum())
        filled_h1 = df["h1"].dropna()
        filled_h1 = filled_h1[filled_h1.astype(str).str.strip() != ""]
        duplicate_h1 = int(filled_h1.duplicated().sum())

    # Indexability
    non_indexable = 0
    if "indexability" in df.columns:
        s = df["indexability"].astype(str).str.strip().str.lower()
        non_indexable = int((s == "non-indexable").sum() +
                            (s == "false").sum() +
                            (s == "no").sum())
    elif "indexability_status" in df.columns:
        non_indexable = int(df["indexability_status"].notna().sum())

    # Images missing alt
    images_missing_alt = _safe_int(df, "images_missing_alt")

    # Low word count
    thin_content = 0
    if "word_count" in df.columns:
        wc = pd.to_numeric(df["word_count"], errors="coerce")
        thin_content = int(((wc < 300) & (wc > 0)).sum())

    # Slow pages
    slow_pages = 0
    if "response_time" in df.columns:
        rt = pd.to_numeric(df["response_time"], errors="coerce")
        slow_pages = int((rt > 3).sum())

    # Crawl depth > 3
    deep_pages = 0
    if "crawl_depth" in df.columns:
        cd = pd.to_numeric(df["crawl_depth"], errors="coerce")
        deep_pages = int((cd > 3).sum())

    # Low inlinks
    low_inlinks = 0
    if "inlinks" in df.columns:
        il = pd.to_numeric(df["inlinks"], errors="coerce")
        low_inlinks = int(((il <= 1) & (il >= 0)).sum())

    return {
        "total_urls": total,
        "status_4xx": status_4xx,
        "status_5xx": status_5xx,
        "redirects": redirects,
        "missing_titles": missing_titles,
        "duplicate_titles": duplicate_titles,
        "long_titles": long_titles,
        "short_titles": short_titles,
        "missing_meta_descriptions": missing_meta,
        "duplicate_meta_descriptions": duplicate_meta,
        "long_meta_descriptions": long_meta,
        "short_meta_descriptions": short_meta,
        "missing_h1": missing_h1,
        "duplicate_h1": duplicate_h1,
        "non_indexable_pages": non_indexable,
        "images_missing_alt": images_missing_alt,
        "thin_content_pages": thin_content,
        "slow_pages": slow_pages,
        "deep_pages_depth_gt3": deep_pages,
        "low_inlink_pages": low_inlinks,
        "columns_detected": list(df.columns),
    }


# ── AI analysis ───────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are a senior SEO consultant with 15+ years of experience.
Your task: analyse crawl data statistics and produce a prioritised action plan.

Scoring matrix
  SEO Impact  : High (3) | Medium (2) | Low (1)
  Effort      : Low (3)  | Medium (2) | High (1)
  Priority Score = Impact × Effort  → sort descending

Output format – plain text only, no markdown headers, no extra commentary:

PRIORITY ACTION PLAN
====================

• [Action title] | Impact: High/Medium/Low | Effort: Low/Medium/High | Priority: X/9
  What: <one sentence describing the issue>
  Why it matters: <one sentence on SEO impact>
  How to fix: <one or two concrete steps>
  Scale: <number of affected URLs or pages>

(repeat for every meaningful issue found, highest priority first)

Rules:
- Only include issues where the count > 0.
- Be specific and actionable; avoid vague advice.
- Reference exact numbers from the statistics.
- Keep each bullet concise but complete.
- Minimum 5 actions, maximum 15.
"""


def analyse_with_claude(summary: dict) -> str:
    """Send the crawl summary to Claude and return the prioritised action plan."""
    client = anthropic.Anthropic()

    stats_text = json.dumps(
        {k: v for k, v in summary.items() if k != "columns_detected"},
        indent=2
    )

    user_message = f"""Here are the crawl statistics extracted from the CSV:

{stats_text}

Columns detected in the crawl file: {', '.join(summary.get('columns_detected', [])[:30])}

Please produce the prioritised SEO action plan."""

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )

    return message.content[0].text
