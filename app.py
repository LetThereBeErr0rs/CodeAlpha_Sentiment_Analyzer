import os
import pandas as pd
import numpy as np
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns

def load_data():
    file_path = 'data/final_sentiment_data.csv'
    if not os.path.exists(file_path):
        return None
    return pd.read_csv(file_path)

def main():
    st.set_page_config(page_title="Real-Time ESG Market Sentiment Analyzer", layout="wide")
    
    st.title("ESG Market Sentiment Dashboard")
    st.write("Monitoring corporate sustainability disclosures and public sentiment.")
    
    df_esg = load_data()
    
    if df_esg is None or df_esg.empty:
        st.warning("No data found. Please run the data pipeline scripts first.")
        return
        
    st.sidebar.header("Filter Data")
    
    tickers = df_esg['ticker'].unique()
    selected_tickers = st.sidebar.multiselect("Select Tickers", tickers, default=tickers)
    
    sources = df_esg['source'].unique()
    selected_sources = st.sidebar.multiselect("Select Sources", sources, default=sources)
    
    # Filter dataset
    filtered_df = df_esg[
        (df_esg['ticker'].isin(selected_tickers)) & 
        (df_esg['source'].isin(selected_sources))
    ]
    
    if filtered_df.empty:
        st.info("No data available for the selected filters.")
        return
        
    # High-level metrics
    st.subheader("High-Level Indicators")
    col1, col2, col3 = st.columns(3)
    
    record_count = len(filtered_df)
    rounded_count = f"~{int(np.round(record_count, -1))}" if record_count > 10 else str(record_count)
    
    avg_score = round(filtered_df['sent_score'].mean(), 2)
    avg_esg_rating = round(filtered_df['yahoo_esg_score'].mean(), 1)
    
    col1.metric("Analyzed Documents", rounded_count)
    col2.metric("Average Polarity", avg_score)
    col3.metric("Avg Yahoo ESG Rating", avg_esg_rating)
    
    st.markdown("---")
    
    # Visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Sentiment Distribution")
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.histplot(filtered_df['sent_score'], kde=True, bins=15, color='royalblue', ax=ax)
        ax.set_xlabel("Polarity Score (-1 to 1)")
        ax.set_ylabel("Frequency")
        st.pyplot(fig)
        
    with col2:
        st.subheader("Sentiment Categorization Ratio")
        sentiment_counts = filtered_df['sentiment_category'].value_counts()
        
        fig2, ax2 = plt.subplots(figsize=(6, 4))
        colors = {'Positive': 'seagreen', 'Neutral': 'silver', 'Negative': 'firebrick'}
        bar_colors = [colors.get(cat, 'gray') for cat in sentiment_counts.index]
        
        ax2.bar(sentiment_counts.index, sentiment_counts.values, color=bar_colors)
        ax2.set_ylabel("Document Count")
        
        # Add labels on top of bars
        for i, val in enumerate(sentiment_counts.values):
            ax2.text(i, val + 0.1, str(val), ha='center')
            
        st.pyplot(fig2)
        
    st.markdown("---")
    
    # Trendline / Transparency tracking
    st.subheader("Governance Transparency & Sentiment Trend")
    st.write("Tracking text polarity across corporate sub-sources.")
    
    # A simple line plot aggregating score by source explicitly via loop
    trend_data = []
    unique_sources = filtered_df['source'].unique()
    
    for s in unique_sources:
        source_subset = filtered_df[filtered_df['source'] == s]
        mean_val = source_subset['sent_score'].mean()
        trend_data.append({'Source': s, 'Average Sentiment': mean_val})
        
    trend_df = pd.DataFrame(trend_data)
    
    fig3, ax3 = plt.subplots(figsize=(10, 4))
    sns.pointplot(data=trend_df, x='Source', y='Average Sentiment', color='darkorange', markers="x", ax=ax3)
    ax3.set_ylim(-1.0, 1.0)
    st.pyplot(fig3)
    
    # Show dataframe preview
    with st.expander("View Raw Data Snippet"):
        st.dataframe(filtered_df[['ticker', 'source', 'sentiment_category', 'sent_score', 'yahoo_esg_score']].head(10))

if __name__ == "__main__":
    main()
