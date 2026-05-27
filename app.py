import streamlit as st
import pandas as pd
from backend import load_crawl_data, generate_seo_summary, generate_action_plan

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SEO Crawl Analyser",
    page_icon="🔍",
    layout="centered",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:ital,wght@0,300;0,400;0,500;0,600;1,300&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background-color: #0f0f11; color: #e8e6e1; }

.hero-tag {
    display: inline-block;
    background: #1a1a1f; border: 1px solid #2a2a32; border-radius: 20px;
    padding: 4px 14px; font-size: 11px; letter-spacing: 0.12em;
    text-transform: uppercase; color: #6ee7b7;
    font-family: 'DM Mono', monospace; margin-bottom: 20px;
}
.hero-title {
    font-size: 40px; font-weight: 600; color: #f5f3ee;
    line-height: 1.15; margin-bottom: 12px; letter-spacing: -0.02em;
}
.hero-sub {
    font-size: 15px; color: #7a7874; line-height: 1.7;
    max-width: 560px; font-weight: 300; margin-bottom: 0;
}
.divider { border: none; border-top: 1px solid #1e1e26; margin: 32px 0; }

/* Metric grid */
.metric-grid {
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin: 20px 0;
}
.metric-card {
    background: #16161b; border: 1px solid #252530;
    border-radius: 10px; padding: 14px 16px;
}
.metric-label {
    font-size: 10px; color: #4a4a56; text-transform: uppercase;
    letter-spacing: 0.1em; font-family: 'DM Mono', monospace; margin-bottom: 6px;
}
.metric-value { font-size: 26px; font-weight: 600; font-family: 'DM Mono', monospace; color: #f5f3ee; }
.metric-value.warn   { color: #fbbf24; }
.metric-value.danger { color: #f87171; }
.metric-value.ok     { color: #6ee7b7; }

/* Action cards */
.section-label {
    font-size: 11px; font-weight: 500; letter-spacing: 0.1em;
    text-transform: uppercase; color: #6ee7b7;
    font-family: 'DM Mono', monospace; margin-bottom: 16px;
    padding-bottom: 10px; border-bottom: 1px solid #1e1e26;
}
.action-card {
    background: #13131a; border: 1px solid #252530;
    border-radius: 10px; padding: 18px 20px; margin-bottom: 12px;
}
.action-card.high   { border-left: 3px solid #f87171; }
.action-card.medium { border-left: 3px solid #fbbf24; }
.action-card.low    { border-left: 3px solid #6ee7b7; }

.action-title {
    font-size: 15px; font-weight: 600; color: #f0ede8; margin-bottom: 10px;
}
.action-meta {
    display: flex; gap: 8px; margin-bottom: 12px; flex-wrap: wrap;
}
.badge {
    font-size: 10px; font-family: 'DM Mono', monospace; font-weight: 500;
    padding: 3px 10px; border-radius: 20px; letter-spacing: 0.05em;
}
.badge-high   { background: rgba(248,113,113,0.12); color: #f87171; }
.badge-medium { background: rgba(251,191,36,0.12);  color: #fbbf24; }
.badge-low    { background: rgba(110,231,183,0.12); color: #6ee7b7; }
.badge-effort { background: rgba(148,163,184,0.1);  color: #94a3b8; }
.badge-score  { background: rgba(167,139,250,0.1);  color: #a78bfa; }
.badge-scale  { background: rgba(56,189,248,0.1);   color: #38bdf8; }

.action-row {
    font-size: 13px; color: #8a8880; line-height: 1.6; margin-bottom: 6px;
}
.action-row strong { color: #b8b4af; font-weight: 500; }

/* Upload */
[data-testid="stFileUploader"] {
    background: #13131a; border: 1px dashed #2a2a36;
    border-radius: 10px; padding: 6px;
}
/* Button */
.stButton > button {
    background: #6ee7b7 !important; color: #0a0a0d !important;
    border: none !important; font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important; font-size: 14px !important;
    padding: 10px 28px !important; border-radius: 8px !important;
}
.stButton > button:hover { opacity: 0.85 !important; }
[data-testid="stExpander"] { background: #13131a; border: 1px solid #252530 !important; border-radius: 8px; }
</style>
""", unsafe_allow_html=True)

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown('<div class="hero-tag">SEO Crawl Analyser</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-title">Turn crawl data into<br>prioritised actions.</div>', unsafe_allow_html=True)
st.markdown("""
<div class="hero-sub">
Upload a CSV export from <strong style="color:#c8c4bf">Screaming Frog</strong> or
<strong style="color:#c8c4bf">Lumar</strong>. The analyser identifies technical SEO issues
and ranks every fix by impact and implementation effort — so you know exactly what to tackle first.
</div>
""", unsafe_allow_html=True)

st.markdown('<hr class="divider">', unsafe_allow_html=True)

# ── Upload ────────────────────────────────────────────────────────────────────
st.markdown("#### Upload crawl export")
st.caption("CSV export from Screaming Frog or Lumar. Any tab works — the app auto-detects available columns.")

uploaded_file = st.file_uploader("Drop your CSV here", type=["csv"], label_visibility="collapsed")

if uploaded_file:
    with st.spinner("Reading file…"):
        try:
            df = load_crawl_data(uploaded_file)
        except Exception as e:
            st.error(f"Could not parse the file: {e}")
            st.stop()

    st.success(f"Loaded **{len(df):,} URLs** · **{len(df.columns)} columns** detected")

    with st.expander("Preview raw data (first 10 rows)"):
        st.dataframe(df.head(10), use_container_width=True)

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # ── Metrics ───────────────────────────────────────────────────────────────
    summary = generate_seo_summary(df)

    st.markdown("#### Site snapshot")

    def cls(v, w, d):
        if v == 0: return "ok"
        return "danger" if v >= d else ("warn" if v >= w else "ok")

    metrics = [
        ("Total URLs",        summary["total_urls"],                "ok"),
        ("4xx Errors",        summary["status_4xx"],                cls(summary["status_4xx"], 1, 10)),
        ("Redirects",         summary["redirects"],                 cls(summary["redirects"], 5, 30)),
        ("Missing Titles",    summary["missing_titles"],            cls(summary["missing_titles"], 1, 10)),
        ("Missing Meta Desc", summary["missing_meta_descriptions"], cls(summary["missing_meta_descriptions"], 1, 20)),
        ("Missing H1",        summary["missing_h1"],                cls(summary["missing_h1"], 1, 10)),
        ("Non-indexable",     summary["non_indexable_pages"],       cls(summary["non_indexable_pages"], 1, 20)),
        ("Thin Content",      summary["thin_content_pages"],        cls(summary["thin_content_pages"], 5, 30)),
        ("Slow Pages (>3s)",  summary["slow_pages"],                cls(summary["slow_pages"], 3, 15)),
    ]

    html = '<div class="metric-grid">'
    for label, val, css in metrics:
        html += f'<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value {css}">{val:,}</div></div>'
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)

    st.markdown('<hr class="divider">', unsafe_allow_html=True)

    # ── Action Plan ───────────────────────────────────────────────────────────
    st.markdown("#### Prioritised action plan")

    actions = generate_action_plan(summary)

    if not actions:
        st.success("No major issues detected. The site looks healthy based on available crawl data.")
    else:
        st.markdown(
            f'<div class="section-label">Actions ranked by Priority Score (Impact × Effort) · {len(actions)} issues found</div>',
            unsafe_allow_html=True
        )

        for i, a in enumerate(actions, 1):
            level = a["impact"].lower()
            impact_badge = f'<span class="badge badge-{level}">Impact: {a["impact"]}</span>'
            effort_badge = f'<span class="badge badge-effort">Effort: {a["effort"]}</span>'
            score_badge  = f'<span class="badge badge-score">Priority: {a["score"]}/9</span>'
            scale_badge  = f'<span class="badge badge-scale">{a["scale"]}</span>'

            st.markdown(f"""
            <div class="action-card {level}">
                <div class="action-title">{i}. {a["title"]}</div>
                <div class="action-meta">
                    {impact_badge}{effort_badge}{score_badge}{scale_badge}
                </div>
                <div class="action-row"><strong>What:</strong> {a["what"]}</div>
                <div class="action-row"><strong>Why it matters:</strong> {a["why"]}</div>
                <div class="action-row"><strong>How to fix:</strong> {a["how"]}</div>
            </div>
            """, unsafe_allow_html=True)

        # Download
        txt_lines = ["SEO ACTION PLAN\n" + "=" * 40]
        for i, a in enumerate(actions, 1):
            txt_lines.append(
                f"\n{i}. {a['title']}\n"
                f"   Impact: {a['impact']} | Effort: {a['effort']} | Priority: {a['score']}/9 | Scale: {a['scale']}\n"
                f"   What: {a['what']}\n"
                f"   Why: {a['why']}\n"
                f"   How: {a['how']}"
            )
        st.download_button(
            label="Download action plan (.txt)",
            data="\n".join(txt_lines),
            file_name="seo_action_plan.txt",
            mime="text/plain",
        )

else:
    st.markdown("""
    <div style="background:#13131a;border:1px dashed #252530;border-radius:10px;
                padding:52px 32px;text-align:center;color:#3a3a46;font-size:14px;margin-top:8px;">
        <div style="font-size:36px;margin-bottom:14px;">📂</div>
        Upload a crawl CSV above to get started
    </div>
    """, unsafe_allow_html=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown('<hr class="divider">', unsafe_allow_html=True)
st.markdown("""
<div style="text-align:center;color:#2e2e3a;font-size:12px;font-family:'DM Mono',monospace;">
    SEO Crawl Analyser
</div>
""", unsafe_allow_html=True)
