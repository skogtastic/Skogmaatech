import pandas as pd
import io

# ── Column normalisation ──────────────────────────────────────────────────────

COLUMN_ALIASES = {
    "status_code":              ["status_code", "status", "http_status", "http status code", "response_code"],
    "title":                    ["title", "page title", "meta title", "title_1", "title 1"],
    "title_length":             ["title_length", "title length", "title_1_length", "title 1 length", "title length (characters)"],
    "meta_description":         ["meta_description", "meta description", "meta_description_1", "meta description 1"],
    "meta_description_length":  ["meta_description_length", "meta description length", "meta_description_1_length", "meta description length (characters)"],
    "h1":                       ["h1_1", "h1 1", "h1", "h1 text"],
    "url":                      ["address", "url", "page", "page url", "full url"],
    "inlinks":                  ["inlinks", "inlink count", "unique inlinks", "internal inlinks"],
    "word_count":               ["word_count", "word count", "wordcount"],
    "indexability":             ["indexability", "is_indexable", "indexable", "index status", "noindex"],
    "indexability_status":      ["indexability_status", "indexability status", "noindex reason"],
    "crawl_depth":              ["crawl_depth", "crawl depth", "depth", "click depth", "clicks to page"],
    "response_time":            ["response_time", "response time", "load time", "response time (seconds)"],
    "images_missing_alt":       ["images_missing_alt", "images missing alt", "missing alt text"],
}


def normalise_columns(df: pd.DataFrame) -> pd.DataFrame:
    lower_map = {c.lower().strip(): c for c in df.columns}
    rename = {}
    for canonical, aliases in COLUMN_ALIASES.items():
        if canonical in df.columns:
            continue
        for alias in aliases:
            if alias.lower() in lower_map:
                rename[lower_map[alias.lower()]] = canonical
                break
    return df.rename(columns=rename)


def load_crawl_data(uploaded_file) -> pd.DataFrame:
    content = uploaded_file.read()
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
    return normalise_columns(df)


def generate_seo_summary(df: pd.DataFrame) -> dict:
    total = len(df)

    status_4xx = status_5xx = redirects = 0
    if "status_code" in df.columns:
        codes = pd.to_numeric(df["status_code"], errors="coerce")
        status_4xx = int(((codes >= 400) & (codes < 500)).sum())
        status_5xx = int(((codes >= 500) & (codes < 600)).sum())
        redirects  = int(((codes >= 300) & (codes < 400)).sum())

    missing_titles = duplicate_titles = long_titles = short_titles = 0
    if "title" in df.columns:
        t = df["title"].astype(str).str.strip()
        missing_titles   = int((t == "") | df["title"].isna()).sum() if "title" in df.columns else 0
        filled = t[t != ""]
        duplicate_titles = int(filled.duplicated().sum())
    if "title_length" in df.columns:
        tl = pd.to_numeric(df["title_length"], errors="coerce")
        long_titles  = int((tl > 60).sum())
        short_titles = int(((tl < 30) & (tl > 0)).sum())

    missing_meta = duplicate_meta = long_meta = short_meta = 0
    if "meta_description" in df.columns:
        m = df["meta_description"].astype(str).str.strip()
        missing_meta   = int((m == "").sum())
        duplicate_meta = int(m[m != ""].duplicated().sum())
    if "meta_description_length" in df.columns:
        ml = pd.to_numeric(df["meta_description_length"], errors="coerce")
        long_meta  = int((ml > 160).sum())
        short_meta = int(((ml < 70) & (ml > 0)).sum())

    missing_h1 = duplicate_h1 = 0
    if "h1" in df.columns:
        h = df["h1"].astype(str).str.strip()
        missing_h1   = int((h == "").sum())
        duplicate_h1 = int(h[h != ""].duplicated().sum())

    non_indexable = 0
    if "indexability" in df.columns:
        s = df["indexability"].astype(str).str.lower().str.strip()
        non_indexable = int(((s == "non-indexable") | (s == "false") | (s == "no")).sum())

    thin_content = 0
    if "word_count" in df.columns:
        wc = pd.to_numeric(df["word_count"], errors="coerce")
        thin_content = int(((wc < 300) & (wc > 0)).sum())

    slow_pages = 0
    if "response_time" in df.columns:
        rt = pd.to_numeric(df["response_time"], errors="coerce")
        slow_pages = int((rt > 3).sum())

    deep_pages = 0
    if "crawl_depth" in df.columns:
        cd = pd.to_numeric(df["crawl_depth"], errors="coerce")
        deep_pages = int((cd > 3).sum())

    low_inlinks = 0
    if "inlinks" in df.columns:
        il = pd.to_numeric(df["inlinks"], errors="coerce")
        low_inlinks = int(((il <= 1) & (il >= 0)).sum())

    images_missing_alt = int(df["images_missing_alt"].notna().sum()) if "images_missing_alt" in df.columns else 0

    return {
        "total_urls":               total,
        "status_4xx":               status_4xx,
        "status_5xx":               status_5xx,
        "redirects":                redirects,
        "missing_titles":           missing_titles,
        "duplicate_titles":         duplicate_titles,
        "long_titles":              long_titles,
        "short_titles":             short_titles,
        "missing_meta_descriptions":missing_meta,
        "duplicate_meta_descriptions": duplicate_meta,
        "long_meta_descriptions":   long_meta,
        "short_meta_descriptions":  short_meta,
        "missing_h1":               missing_h1,
        "duplicate_h1":             duplicate_h1,
        "non_indexable_pages":      non_indexable,
        "thin_content_pages":       thin_content,
        "slow_pages":               slow_pages,
        "deep_pages_depth_gt3":     deep_pages,
        "low_inlink_pages":         low_inlinks,
        "images_missing_alt":       images_missing_alt,
    }


def generate_action_plan(summary: dict) -> list[dict]:
    """
    Rule-based action plan generator.
    Returns a list of action dicts sorted by priority score (impact × effort_ease).
    Each dict has: title, impact, effort, score, what, why, how, scale.
    """
    actions = []

    def add(title, impact, effort, what, why, how, scale):
        impact_score  = {"High": 3, "Medium": 2, "Low": 1}[impact]
        effort_score  = {"Low": 3, "Medium": 2, "High": 1}[effort]  # Low effort = easier = higher score
        actions.append({
            "title":  title,
            "impact": impact,
            "effort": effort,
            "score":  impact_score * effort_score,
            "what":   what,
            "why":    why,
            "how":    how,
            "scale":  scale,
        })

    n = summary

    if n["status_4xx"] > 0:
        add("Fix 404 & client errors",
            impact="High", effort="Medium",
            what=f"{n['status_4xx']} URLs return 4xx errors.",
            why="Broken pages waste crawl budget and destroy link equity.",
            how="Redirect or restore each URL; update all internal links pointing to them.",
            scale=f"{n['status_4xx']} URLs")

    if n["status_5xx"] > 0:
        add("Resolve server errors (5xx)",
            impact="High", effort="High",
            what=f"{n['status_5xx']} URLs return server errors.",
            why="5xx errors make pages completely inaccessible to users and Googlebot.",
            how="Investigate server logs; fix backend issues causing the errors.",
            scale=f"{n['status_5xx']} URLs")

    if n["missing_titles"] > 0:
        add("Add missing page titles",
            impact="High", effort="Low",
            what=f"{n['missing_titles']} pages have no title tag.",
            why="Title tags are a top on-page ranking signal and affect CTR in search results.",
            how="Write unique, keyword-rich titles (50–60 chars) for every missing page.",
            scale=f"{n['missing_titles']} pages")

    if n["duplicate_titles"] > 0:
        add("Deduplicate page titles",
            impact="High", effort="Medium",
            what=f"{n['duplicate_titles']} pages share a title tag with another page.",
            why="Duplicate titles confuse crawlers about which page to rank for a query.",
            how="Audit duplicates and write a unique, descriptive title for each page.",
            scale=f"{n['duplicate_titles']} pages")

    if n["missing_h1"] > 0:
        add("Add missing H1 headings",
            impact="High", effort="Low",
            what=f"{n['missing_h1']} pages have no H1 tag.",
            why="H1s signal the primary topic of a page to search engines.",
            how="Add one descriptive H1 per page, aligned with the target keyword.",
            scale=f"{n['missing_h1']} pages")

    if n["missing_meta_descriptions"] > 0:
        add("Write missing meta descriptions",
            impact="Medium", effort="Low",
            what=f"{n['missing_meta_descriptions']} pages have no meta description.",
            why="Meta descriptions directly impact click-through rates from search results.",
            how="Write compelling, unique descriptions (120–155 chars) for all missing pages.",
            scale=f"{n['missing_meta_descriptions']} pages")

    if n["duplicate_meta_descriptions"] > 0:
        add("Deduplicate meta descriptions",
            impact="Medium", effort="Medium",
            what=f"{n['duplicate_meta_descriptions']} pages share a meta description.",
            why="Duplicate descriptions reduce CTR and signal low content differentiation.",
            how="Write unique descriptions tailored to each page's content and intent.",
            scale=f"{n['duplicate_meta_descriptions']} pages")

    if n["non_indexable_pages"] > 0:
        add("Audit non-indexable pages",
            impact="High", effort="Medium",
            what=f"{n['non_indexable_pages']} pages are blocked from indexing.",
            why="Valuable content excluded from the index can't rank or drive organic traffic.",
            how="Review noindex tags and robots.txt rules; re-enable indexing where appropriate.",
            scale=f"{n['non_indexable_pages']} pages")

    if n["thin_content_pages"] > 0:
        add("Improve thin content pages",
            impact="Medium", effort="High",
            what=f"{n['thin_content_pages']} pages have fewer than 300 words.",
            why="Thin content underperforms in rankings and may trigger quality penalties.",
            how="Consolidate, expand, or noindex low-value pages; prioritise by traffic potential.",
            scale=f"{n['thin_content_pages']} pages")

    if n["slow_pages"] > 0:
        add("Improve page speed",
            impact="Medium", effort="High",
            what=f"{n['slow_pages']} pages have a response time over 3 seconds.",
            why="Page speed is a ranking factor and directly affects user experience and bounce rate.",
            how="Profile with PageSpeed Insights; optimise images, enable caching, reduce TTFB.",
            scale=f"{n['slow_pages']} pages")

    if n["long_titles"] > 0:
        add("Shorten over-length titles",
            impact="Low", effort="Low",
            what=f"{n['long_titles']} page titles exceed 60 characters.",
            why="Titles truncated in SERPs reduce CTR and may dilute keyword relevance.",
            how="Trim titles to 50–60 characters while keeping the primary keyword near the front.",
            scale=f"{n['long_titles']} pages")

    if n["redirects"] > 0:
        add("Clean up redirect chains",
            impact="Medium", effort="Medium",
            what=f"{n['redirects']} URLs resolve via a redirect.",
            why="Redirect chains slow crawling and dilute PageRank passed through links.",
            how="Update internal links to point directly to the final destination URL.",
            scale=f"{n['redirects']} URLs")

    if n["deep_pages_depth_gt3"] > 0:
        add("Reduce crawl depth for deep pages",
            impact="Medium", effort="Medium",
            what=f"{n['deep_pages_depth_gt3']} pages sit more than 3 clicks from the homepage.",
            why="Deep pages receive less crawl budget and PageRank, limiting their ranking potential.",
            how="Add internal links from high-authority pages; improve site architecture.",
            scale=f"{n['deep_pages_depth_gt3']} pages")

    if n["low_inlink_pages"] > 0:
        add("Increase internal links to orphan pages",
            impact="Medium", effort="Medium",
            what=f"{n['low_inlink_pages']} pages have 1 or fewer internal links pointing to them.",
            why="Orphan pages receive minimal PageRank and are at risk of being ignored by crawlers.",
            how="Identify contextually relevant pages and add internal links to orphaned content.",
            scale=f"{n['low_inlink_pages']} pages")

    if n["images_missing_alt"] > 0:
        add("Add alt text to images",
            impact="Low", effort="Low",
            what=f"{n['images_missing_alt']} images are missing alt attributes.",
            why="Alt text aids image search discovery and is required for accessibility compliance.",
            how="Write descriptive alt text for all content images; leave decorative images empty.",
            scale=f"{n['images_missing_alt']} images")

    # Sort by score descending
    actions.sort(key=lambda x: x["score"], reverse=True)
    return actions
