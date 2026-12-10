import time
import pandas as pd
import streamlit as st

st.set_page_config(page_title="My Data Quest", page_icon="🎮", layout="wide")

# --- CUSTOM ARCADE / QUEST BACKGROUND & STYLING ---
st.markdown(
    """
    <style>
    /* Deep space / arcade gradient background */
    .stApp {
        background: radial-gradient(circle at top right, #2b1055 0%, #160934 45%, #090518 100%);
        color: #f8fafc;
    }

    /* Glassmorphism cards for metrics & containers */
    [data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.06);
        border: 1px solid rgba(168, 85, 247, 0.35);
        border-radius: 14px;
        padding: 16px 20px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
    }

    /* Neon Start Button styling */
    div.stButton > button {
        background: linear-gradient(90deg, #9333ea 0%, #ec4899 100%);
        color: white;
        font-size: 1.15rem;
        font-weight: 700;
        padding: 0.75rem 2.2rem;
        border: none;
        border-radius: 12px;
        box-shadow: 0 0 20px rgba(236, 72, 153, 0.5);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    div.stButton > button:hover {
        transform: scale(1.04);
        box-shadow: 0 0 30px rgba(236, 72, 153, 0.85);
        color: white;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- SESSION STATE FOR START SCREEN ---
if "started" not in st.session_state:
    st.session_state.started = False

# --- START SCREEN ---
if not st.session_state.started:
    st.markdown("<br><br><br>", unsafe_allow_html=True)
    col_left, col_center, col_right = st.columns([1, 2, 1])

    with col_center:
        st.markdown(
            """
            <div style="text-align: center; padding: 40px; border-radius: 20px;
                        background: rgba(255, 255, 255, 0.05);
                        border: 1px solid rgba(168, 85, 247, 0.4);
                        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.5);">
                <h1 style="font-size: 2.6rem; margin-bottom: 10px;">🎮 Video Game Sales Quest</h1>
                <p style="font-size: 1.15rem; color: #cbd5e1; margin-bottom: 25px;">
                    <b>Research Question:</b> Which gaming platform has the highest average global sales?<br>
                    <span style="font-size: 0.95rem; color: #94a3b8;">By Omar • Dataset: Video Game Sales (2012–2025)</span>
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("<br>", unsafe_allow_html=True)

        # Center the Start button
        b1, b2, b3 = st.columns([1, 1.2, 1])
        with b2:
            if st.button("🚀 Start Analysis", use_container_width=True):
                # --- COOL LOADING SCREEN ---
                progress_text = st.empty()
                progress_bar = st.progress(0)

                steps = [
                    (20, "📂 Loading video_game_sales.csv..."),
                    (45, "🧹 Cleaning platform names & removing duplicates..."),
                    (75, "📊 Calculating average global sales per platform..."),
                    (100, "✨ Rendering charts & dashboard..."),
                ]
                for percent, msg in steps:
                    progress_text.markdown(f"**{msg}**")
                    progress_bar.progress(percent)
                    time.sleep(0.35)

                st.session_state.started = True
                st.rerun()

# --- MAIN DASHBOARD (SHOWN AFTER CLICKING START) ---
else:
    # 1. THE QUESTION
    top_col1, top_col2 = st.columns([5, 1])
    with top_col1:
        st.title("Which gaming platform has the highest average global sales?")
        st.caption("By Omar • Dataset: Video Game Sales (2012–2025)")
    with top_col2:
        if st.button("🔄 Replay Intro"):
            st.session_state.started = False
            st.rerun()

    # 2. LOAD & CLEAN THE DATA
    @st.cache_data
    def load_data():
        df = pd.read_csv("video_game_sales.csv")

        # Standardize column names
        df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

        # Identify key columns flexibly
        platform_col = next(
            (c for c in df.columns if any(k in c for k in ["platform", "console", "system"])),
            df.select_dtypes(include="object").columns[-1],
        )
        score_col = next(
            (c for c in df.columns if any(k in c for k in ["score", "critic", "rating"])),
            None,
        )
        year_col = next(
            (c for c in df.columns if any(k in c for k in ["year", "date", "release"])),
            None,
        )
        sales_col = next(
            (c for c in df.columns if any(k in c for k in ["sales", "copies", "sold", "units", "revenue", "global"])),
            None,
        )

        if sales_col is None:
            numeric_candidates = [
                c for c in df.select_dtypes(include="number").columns
                if c not in [score_col, year_col, "id"]
            ]
            sales_col = numeric_candidates[-1] if numeric_candidates else df.columns[-1]

        # Fix mixed case & extra spaces
        df[platform_col] = df[platform_col].astype(str).str.strip().str.title()

        # Handle missing/invalid values & duplicates
        df[sales_col] = pd.to_numeric(df[sales_col], errors="coerce")
        if score_col:
            df[score_col] = pd.to_numeric(df[score_col], errors="coerce")

        df = df.dropna(subset=[platform_col, sales_col])
        df = df[df[sales_col] >= 0]
        df = df.drop_duplicates()

        return df, platform_col, sales_col, score_col, year_col

    df, platform_col, sales_col, score_col, year_col = load_data()

    # 3. KEY METRICS & ANSWER
    avg_sales_by_platform = (
        df.groupby(platform_col)[sales_col]
        .mean()
        .sort_values(ascending=False)
    )

    top_platform = avg_sales_by_platform.index[0]
    top_avg_sales = avg_sales_by_platform.iloc[0]

    col1, col2, col3 = st.columns(3)
    col1.metric("Top Platform (Avg Sales)", top_platform)
    col2.metric("Highest Average Global Sales", f"{top_avg_sales:.2f}K")
    col3.metric("Total Clean Games Analyzed", len(df))

    st.success(
        f"**Answer:** **{top_platform}** has the highest average global sales at **{top_avg_sales:.2f} thousand** copies per game."
    )

    # 4. CHARTS
    st.subheader("Average Global Sales by Platform (Thousands)")
    st.bar_chart(avg_sales_by_platform)

    if year_col:
        st.subheader("Average Global Sales Over Time (Thousands)")
        df[year_col] = pd.to_numeric(df[year_col], errors="coerce")
        sales_by_year = df.dropna(subset=[year_col]).groupby(year_col)[sales_col].mean()
        st.line_chart(sales_by_year)

    if score_col:
        st.subheader("Critic Score vs. Global Sales (Thousands)")
        scatter_df = df.dropna(subset=[score_col, sales_col])
        st.scatter_chart(scatter_df, x=score_col, y=sales_col)

    st.subheader("Cleaned Video Game Sales Dataset")
    st.dataframe(df, use_container_width=True)