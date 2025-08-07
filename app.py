import pandas as pd
import streamlit as st
import plotly.express as px
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import datetime
import random

# -------------------------------
# Simulated Mentions from Multiple Platforms (Mock Data)
# -------------------------------
def get_mock_mentions():
    base_date = datetime.datetime.today()
    platforms = ["Twitter", "Reddit", "Quora", "Facebook", "LinkedIn"]
    mock_texts = [
        "The platform is great for study abroad advice.",
        "I'm not satisfied with the counseling services.",
        "This service helped me get into my dream university.",
        "Is this service really worth it?",
        "I had a mixed experience with the platform.",
        "It's an amazing place for overseas education help.",
        "Worst experience, wouldn't recommend it.",
        "I got a scholarship thanks to them!",
        "Too many follow-up calls from agents.",
        "Great customer support from the team.",
        "Their visa guidance was spot on!",
        "The counselors lacked clarity in communication.",
        "Thanks to them, I got admitted to my dream college.",
        "The platform feels very sales-driven sometimes.",
        "Quick response time from the support team.",
    ]
    mentions = []
    for i, text in enumerate(mock_texts):
        mentions.append({
            "mention": text,
            "timestamp": (base_date - datetime.timedelta(days=i)).strftime("%Y-%m-%d"),
            "platform": random.choice(platforms),
            "username": random.choice(["user_a", "user_b", "user_c", "user_d", "user_e"])
        })
    return mentions

# -------------------------------
# Sentiment Analysis
# -------------------------------
def analyze_sentiment(mentions):
    analyzer = SentimentIntensityAnalyzer()
    results = []
    for m in mentions:
        score = analyzer.polarity_scores(m["mention"])["compound"]
        if score >= 0.05:
            label = "Positive"
        elif score <= -0.05:
            label = "Negative"
        else:
            label = "Neutral"
        results.append({
            "mention": m["mention"],
            "timestamp": m["timestamp"],
            "platform": m["platform"],
            "username": m["username"],
            "sentiment_score": score,
            "sentiment_label": label,
        })
    return pd.DataFrame(results)

# -------------------------------
# Streamlit App
# -------------------------------
def main():
    st.set_page_config(page_title="Brand Perception Dashboard", layout="wide", page_icon="📊")

    # Detect Streamlit theme
    is_dark_theme = st.get_option("theme.base") == "dark"
    # Define colors based on theme
    card_bg_color = "#262730" if is_dark_theme else "#f0f2f6"
    card_text_color = "#FAFAFA" if is_dark_theme else "#333333"

    # Custom CSS for a more modern and clean look
    st.markdown(
        f"""
        <style>
        .main-header {{
            font-size: 3rem;
            font-weight: bold;
            color: {card_text_color};
            text-align: center;
        }}
        .subheader {{
            font-size: 1.2rem;
            color: #666666;
            text-align: center;
            margin-top: -10px;
            margin-bottom: 20px;
        }}
        .metric-card {{
            background-color: {card_bg_color};
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            text-align: center;
        }}
        .metric-title {{
            font-size: 1rem;
            color: #666666;
        }}
        .metric-value {{
            font-size: 2rem;
            font-weight: bold;
            color: {card_text_color};
            margin-top: 5px;
        }}
        .st-emotion-cache-1pxxpyj {{
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 1rem;
        }}
        .st-emotion-cache-162x1k4 {{
            width: 100% !important;
        }}
        .summary-box {{
            background-color: {card_bg_color};
            color: {card_text_color};
            padding: 20px;
            border-radius: 10px;
            border: 1px solid #ddd;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )

    # --- Header with Title and Tagline ---
    st.markdown("<h1 class='main-header'>Brand Perception Dashboard</h1>", unsafe_allow_html=True)
    st.markdown("<p class='subheader'>Social listening and sentiment analysis dashboard.</p>", unsafe_allow_html=True)

    st.markdown("---")

    # --- Data Processing ---
    mentions = get_mock_mentions()
    df = analyze_sentiment(mentions)

    # --- Sidebar: Filters & Export ---
    with st.sidebar:
        st.header("🔍 Dashboard Controls")
        
        # Filter Mentions
        st.subheader("Filter Mentions")
        platform_options = sorted(df["platform"].unique())
        platform_filter = st.multiselect("Platforms", options=platform_options, default=platform_options)
        
        sentiment_option = st.radio("Select Sentiment", ("All", "Positive", "Negative", "Neutral"), index=0)
        
        keyword_filter = st.text_input("Search Keyword", "")

        # Reset button
        if st.button("Reset Filters"):
            st.rerun()

        # Apply Filters based on the new radio button
        if sentiment_option == "All":
            sentiment_filter = ["Positive", "Negative", "Neutral"]
        else:
            sentiment_filter = [sentiment_option]
    
        st.markdown("---")
        
        # Download button
        st.subheader("📥 Export Data")
        st.download_button(
            label="Download Filtered Data as CSV",
            data=df.to_csv(index=False),
            file_name="brand_mentions.csv",
            mime="text/csv"
        )
        st.markdown("---")
        st.info("Dashboard powered by Streamlit, VADER, and Plotly.")

    # Apply Filters
    filtered_df = df[
        (df['platform'].isin(platform_filter)) &
        (df['sentiment_label'].isin(sentiment_filter))
    ]
    if keyword_filter:
        filtered_df = filtered_df[filtered_df['mention'].str.contains(keyword_filter, case=False)]

    if filtered_df.empty:
        st.warning("No mentions match your selected filters. Please adjust your criteria.")
        return # Stop execution if no data

    # --- Main Content ---
    
    # KPIs
    st.subheader("🎯 Key Metrics")
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        st.markdown(f"<div class='metric-card'><div class='metric-title'>Total Mentions</div><div class='metric-value'>{len(filtered_df)}</div></div>", unsafe_allow_html=True)
    with kpi2:
        avg_sent = filtered_df["sentiment_score"].mean()
        sentiment_score_display = f"{((avg_sent + 1) * 5):.2f} / 10" if not pd.isna(avg_sent) else "N/A"
        st.markdown(f"<div class='metric-card'><div class='metric-title'>Average Sentiment Score</div><div class='metric-value'>{sentiment_score_display}</div></div>", unsafe_allow_html=True)
    with kpi3:
        pos_mentions = (filtered_df["sentiment_label"] == "Positive").sum()
        st.markdown(f"<div class='metric-card'><div class='metric-title'>Positive Mentions</div><div class='metric-value'>{pos_mentions}</div></div>", unsafe_allow_html=True)
    with kpi4:
        neg_mentions = (filtered_df["sentiment_label"] == "Negative").sum()
        st.markdown(f"<div class='metric-card'><div class='metric-title'>Negative Mentions</div><div class='metric-value'>{neg_mentions}</div></div>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Tabs for different sections
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Trends", "📊 Distribution", "💬 Key Mentions", "📋 Summary"])

    with tab1:
        st.header("Sentiment Trend Over Time")
        trend_df = filtered_df.groupby(["timestamp", "platform"]).sentiment_score.mean().reset_index()
        fig_trend = px.line(
            trend_df,
            x="timestamp",
            y="sentiment_score",
            color="platform",
            markers=True,
            title="Average Sentiment Score by Date",
            labels={"sentiment_score": "Average Sentiment", "timestamp": "Date"},
            template="plotly_white",
            color_discrete_map={"Positive": "#2ecc71", "Negative": "#e74c3c", "Neutral": "#95a5a6"}
        )
        fig_trend.update_layout(height=450, legend_title_text="Platform")
        st.plotly_chart(fig_trend, use_container_width=True)

    with tab2:
        st.header("Sentiment Distribution")
        
        # Use columns to place charts side-by-side
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Sentiment Breakdown by Platform (Sunburst)")
            sentiment_platform_counts = filtered_df.groupby(["platform", "sentiment_label"]).size().reset_index(name="counts")
            fig_pie = px.sunburst(
                sentiment_platform_counts,
                path=["platform", "sentiment_label"],
                values="counts",
                color="sentiment_label",
                color_discrete_map={
                    "Positive": "#2ecc71",
                    "Negative": "#e74c3c",
                    "Neutral": "#95a5a6"
                },
                title="Sentiment Breakdown by Platform"
            )
            fig_pie.update_layout(height=350, margin=dict(t=30, l=0, r=0, b=0))
            st.plotly_chart(fig_pie, use_container_width=True)

        with col2:
            st.subheader("Sentiment Count by Platform (Bar Chart)")
            bar_chart_df = filtered_df.groupby(['platform', 'sentiment_label']).size().reset_index(name='counts')
            fig_bar = px.bar(
                bar_chart_df,
                x='platform',
                y='counts',
                color='sentiment_label',
                title='Sentiment Count by Platform',
                labels={'platform': 'Platform', 'counts': 'Number of Mentions', 'sentiment_label': 'Sentiment'},
                color_discrete_map={
                    "Positive": "#2ecc71",
                    "Negative": "#e74c3c",
                    "Neutral": "#95a5a6"
                },
                template="plotly_white"
            )
            fig_bar.update_layout(height=350)
            st.plotly_chart(fig_bar, use_container_width=True)
        
        st.markdown("---")

    with tab3:
        st.header("Key Conversations by Platform")
        platform_tabs = sorted(filtered_df["platform"].unique())
        tabs_conv = st.tabs(platform_tabs)
        for i, platform in enumerate(platform_tabs):
            with tabs_conv[i]:
                plat_df = filtered_df[filtered_df["platform"] == platform]
                st.subheader(f"Insights for {platform}")
                
                # Use columns to display positive and negative mentions side-by-side
                col_neg, col_pos = st.columns(2)
                
                with col_neg:
                    st.markdown("### 🔴 Negative Mentions")
                    red_flags = plat_df[plat_df["sentiment_label"] == "Negative"].nsmallest(3, "sentiment_score")
                    if red_flags.empty:
                        st.info("No negative mentions found.")
                    else:
                        for _, row in red_flags.iterrows():
                            st.error(f"• \"{row['mention']}\" (Score: {row['sentiment_score']:.2f})")
                            st.caption(f"User: {row['username']} | Date: {row['timestamp']}")

                with col_pos:
                    st.markdown("### 🟢 Positive Mentions")
                    green_shoots = plat_df[plat_df["sentiment_label"] == "Positive"].nlargest(3, "sentiment_score")
                    if green_shoots.empty:
                        st.info("No positive mentions found.")
                    else:
                        for _, row in green_shoots.iterrows():
                            st.success(f"• \"{row['mention']}\" (Score: {row['sentiment_score']:.2f})")
                            st.caption(f"User: {row['username']} | Date: {row['timestamp']}")
        
        st.markdown("---")
        
        # Data table for detailed view
        st.subheader("Filtered Mentions Data Table")
        st.dataframe(filtered_df, use_container_width=True)

    with tab4:
        st.header("Summary & Recommendations")
        sentiment_counts = filtered_df["sentiment_label"].value_counts(normalize=True)
        pos_pct = sentiment_counts.get("Positive", 0) * 100
        neg_pct = sentiment_counts.get("Negative", 0) * 100
        st.markdown(f"""
            <div class='summary-box'>
                <p>📊 <b>Overall Sentiment:</b> {pos_pct:.1f}% Positive, {neg_pct:.1f}% Negative</p>
                <p>💡 <b>Strengths:</b> Users appreciate the platform's study abroad advice and customer support responsiveness.</p>
                <p>⚠️ <b>Concerns:</b> Unclear counselor communication and too many follow-up calls.</p>
                <p>✔️ <b>Recommendations:</b></p>
                <ul>
                    <li>Reduce follow-up calls to avoid overwhelming users.</li>
                    <li>Improve counselor clarity and communication skills.</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
            
    st.markdown("---")
    
    # Footer
    st.caption("© 2025 Analytics Dashboard")

if __name__ == "__main__":
    main()

