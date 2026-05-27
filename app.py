import streamlit as st
import pandas as pd
from backend import load_crawl_data, generate_seo_summary, analyse_with_claude

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SEO Crawl Analyser",
    page_icon="🔍",
    layout="centered",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

/* Background */
.stApp {
    background-color: #0f0f11;
    color: #e8e6e1;
}

/* Hero section */
.hero-tag {
    display: inline-block;
    background: #1a1a1f;
    border: 1px solid #2a2a32;
    border-radius: 20px;
    padding: 4px 14px;
    font-size: 11px;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #6ee7b7;
    font-family: 'DM Mono', monospace;
    margin-bottom: 20px;
}

.hero-title {
    font-size: 42px;
    font-weight: 600;
    color: #f5f3ee;
    line-height: 1.15;
    margin-bottom: 12px;
    letter-spacing: -0.02em;
}

.hero-sub {
    font-size: 16px;
    color: #8a8880;
    line-height: 1.65;
    max-width: 560px;
    font-weight: 300;
    margin-bottom: 32px;
}

/* Metric cards */
.metric-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    margin: 24px 0;
}

.metric-card {
    background: #16161b;
    border: 1px solid #252530;
    border-radius: 10px;
    padding: 16px 18px;
}

.metric-label {
    font-size: 11px;
    color: #5a5a66;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    font-family: 'DM Mono', monospace;
    margin-bottom: 6px;
}

.metric-value {
    font-size: 28px;
    font-weight: 600;
    color: #f5f3ee;
    font-family: 'DM Mono', monospace;
}

.metric-value.warn { color: #fbbf24; }
.metric-value.danger { color: #f87171; }
.metric-value.ok { color: #6ee7b7; }

/* Action plan */
.action-header {
    font-size: 13px;
    font-weight: 500;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #6ee7b7;
    font-family: 'DM Mono', monospace;
    margin-bottom: 20px;
    padding-bottom: 10px;
    border-bottom: 1px solid #252530;
}

.action-block {
    background: #13131a;
    border: 1px solid #252530;
    border-left: 3px solid #6ee7b7;
    border-radius: 0 8px 8px 0;
    padding: 18px 20px;
    margin-bottom: 14px;
    font-size: 14px;
    line-height: 1.7;
    color: #c8c6c1;
    font-family: 'DM Sans', sans-serif;
}

.action-block.high { border-left-color: #f87171; }
.action-block.medium { border-left-color: #fbbf24; }
.action-block.low { border-left-color: #6ee7b7; }

.priority-badge {
    display: inline-block;
    font-size: 11px;
    font-family: 'DM Mono', monospace;
    padding: 2px 10px;
    border-radius: 20px;
    margin-bottom: 8px;
    font-weight: 500;
    letter-spacing: 0.05em;
}

.badge-high { background: rgba(248,113,113,0.12); color: #f87171; }
.badge-medium { background: rgba(251,191,36,0.12); color: #fbbf24; }
.badge-low { background: rgba(110,231,183,0.12); color: #6ee7b7; }

/* Divider */
.divider {
    border: none;
    border-top: 1px solid #1e1e26;
    margin: 36px 0;
}

/* Upload area override */
[data-testid="stFileUploader"] {
    background: #13131a;
    border: 1px dashed #2e2e3a;
    border-radius: 10px;
    padding: 8px;
}

[data-testid="stFileUploader"]:hover {
    border-color: #6ee7b7;
}

/* Button */
.stButton > button {
    background: #6ee7b7 !important;
    color: #0a0a0d !important;
    border: none !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    padding: 10px 28px !important;
    border-radius: 8px !important;
    letter-spacing: 0.02em;
    transition: opacity 0.2s;
}

.stButton > button:hover {
    opacity: 0.85 !important;
}

/* Spinner */
[data-testid="stSpinner"] { color: #6ee7b7 !important; }

/* Expander */
[data-testid="stExpander"] {
    background: #13131a;
    border: 1px solid #252530 !important;
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown('<div class="hero-tag">SEO Crawl Analyser</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-title">Turn crawl data into<br>prioritised actions.</div>', unsafe_allow_html=True)
st.markdown("""
<div class="hero-sub">
Upload a CSV export from <strong style="color:#e8e6e1">Screaming Frog</strong> or <strong style="color:#e8e6e1">Lumar</strong>.
The analyser identifies technical SEO issues and ranks fixes by impact and implementation effort —
so you know exactly what to do first.
</div>
""", unsafe_allow_html=True)

st.markdown('<hr class="divider">', unsafe_allow_html=True)

# ── Upload ────────────────────────────────────────────────────────────────────
st.markdown("#### Upload crawl export")
st.caption("Accepts CSV files from Screaming Frog (all tabs) or Lumar. Maximum recommended size: 100 MB.")

uploaded_file = st.file_uploader(
    label="Drop your CSV here",
    type=["csv"],
    label_visibility="collapsed",
)

if uploaded_file:
    # Load data
    with st.spinner("Reading crawl data…"):
        try:
            df = load_crawl_data(uploaded_file)
        except Exception as e:
            st.error(f"Could not parse the file: {e}")
            st.stop()

    st.success(f"Loaded **{len(df):,} URLs** across **{len(df.columns)} columns**.")

    # Optional: raw data preview
    with st.expander("Preview raw data (first 10 rows)"):
        st.dataframe(df.head(10), use_container_width=True)

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # ── Metrics ───────────────────────────────────────────────────────────────
    with st.spinner("Extracting SEO metrics…"):
        summary = generate_seo_summary(df)

    st.markdown("#### Site snapshot")

    def val_class(v, warn_thresh, danger_thresh):
        if v == 0:
            return "ok"
        if v >= danger_thresh:
            return "danger"
        if v >= warn_thresh:
            return "warn"
        return "ok"

    metrics = [
        ("Total URLs", summary["total_urls"], "ok"),
        ("4xx Errors", summary["status_4xx"],
         val_class(summary["status_4xx"], 1, 10)),
        ("Redirects", summary["redirects"],
         val_class(summary["redirects"], 5, 30)),
        ("Missing Titles", summary["missing_titles"],
         val_class(summary["missing_titles"], 1, 10)),
        ("Missing Meta Desc.", summary["missing_meta_descriptions"],
         val_class(summary["missing_meta_descriptions"], 1, 20)),
        ("Missing H1", summary["missing_h1"],
         val_class(summary["missing_h1"], 1, 10)),
        ("Non-indexable", summary["non_indexable_pages"],
         val_class(summary["non_indexable_pages"], 1, 20)),
        ("Thin Content", summary["thin_content_pages"],
         val_class(summary["thin_content_pages"], 5, 30)),
        ("Slow Pages (>3s)", summary["slow_pages"],
         val_class(summary["slow_pages"], 3, 15)),
    ]

    cards_html = '<div class="metric-grid">'
    for label, value, css_class in metrics:
        cards_html += f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value {css_class}">{value:,}</div>
        </div>"""
    cards_html += "</div>"
    st.markdown(cards_html, unsafe_allow_html=True)

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # ── AI Analysis ───────────────────────────────────────────────────────────
    st.markdown("#### Prioritised action plan")

    if st.button("Generate action plan →"):
        with st.spinner("Analysing with Claude…"):
            try:
                action_plan = analyse_with_claude(summary)
            except Exception as e:
                st.error(f"Analysis failed: {e}")
                st.stop()

        # Parse and render each bullet
        lines = action_plan.splitlines()
        current_block = []
        blocks = []

        for line in lines:
            stripped = line.strip()
            if stripped.startswith("•") and current_block:
                blocks.append("\n".join(current_block))
                current_block = [line]
            elif stripped.startswith("•"):
                current_block = [line]
            elif current_block:
                current_block.append(line)

        if current_block:
            blocks.append("\n".join(current_block))

        if blocks:
            st.markdown('<div class="action-header">Actions ranked by Priority Score (Impact × Effort)</div>',
                        unsafe_allow_html=True)

            for block in blocks:
                # Determine impact level for styling
                lower = block.lower()
                if "impact: high" in lower:
                    level = "high"
                    badge_class = "badge-high"
                    badge_label = "High Impact"
                elif "impact: medium" in lower:
                    level = "medium"
                    badge_class = "badge-medium"
                    badge_label = "Medium Impact"
                else:
                    level = "low"
                    badge_class = "badge-low"
                    badge_label = "Low Impact"

                # Format block text as HTML (newlines → <br>)
                content_html = block.replace("\n", "<br>")

                st.markdown(f"""
                <div class="action-block {level}">
                    <span class="priority-badge {badge_class}">{badge_label}</span><br>
                    {content_html}
                </div>
                """, unsafe_allow_html=True)

            # Download
            st.download_button(
                label="Download action plan (.txt)",
                data=action_plan,
                file_name="seo_action_plan.txt",
                mime="text/plain",
            )
        else:
            # Fallback: raw text
            st.markdown('<div class="action-header">Action Plan</div>', unsafe_allow_html=True)
            st.text(action_plan)

else:
    # Empty state
    st.markdown("""
    <div style="
        background:#13131a;
        border:1px dashed #252530;
        border-radius:10px;
        padding:48px 32px;
        text-align:center;
        color:#3a3a46;
        font-size:14px;
        margin-top:8px;
    ">
        <div style="font-size:32px;margin-bottom:12px;">📂</div>
        Upload a crawl CSV above to get started
    </div>
    """, unsafe_allow_html=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown('<hr class="divider">', unsafe_allow_html=True)
st.markdown("""
<div style="text-align:center;color:#3a3a46;font-size:12px;font-family:'DM Mono',monospace;">
    SEO Crawl Analyser · Powered by Claude
</div>
""", unsafe_allow_html=True)
