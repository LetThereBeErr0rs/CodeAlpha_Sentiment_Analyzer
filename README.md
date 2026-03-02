# Real-Time ESG Market Sentiment Analyzer

This application provides a comprehensive data pipeline that automatically aggregates, cleans, analyzes, and visualizes Environmental, Social, and Governance (ESG) disclosures and news sentiment.

## Project Architecture

Our data pipeline consists of four integrated modules:

1. **Web Scraping (`src/scraper.py`)**: 
   Acquires raw data. It pulls headlines via public news search, extracts 10-K financial reports from SEC EDGAR, and baseline ticker ratings from Yahoo Finance. Implements a graceful fallback system to generate mocked ESG data if live API requests time out or block us.
   
2. **Exploratory Data Analysis (`src/eda_processor.py`)**: 
   Performs initial diagnostics. Drops missing values and normalizes raw text formatting for natural language processing.

3. **Sentiment Engine (`src/sentiment_engine.py`)**: 
   Our NLP component. It calculates document polarity using TextBlob, categorizing disclosures into sensible bins (Positive, Neutral, Negative).
   
4. **Data Dashboard (`app.py`)**: 
   A Streamlit web interface exposing the final dataset through interactive filters, statistical plots, and high-level indicator metrics.

## Setup and Execution

Ensure you are running Python 3.11+. 

1. **Install dependencies**:
   ```powershell
   python -m venv venv
   .\venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Run the sequential pipeline**:
   ```powershell
   python src/scraper.py
   python src/eda_processor.py
   python src/sentiment_engine.py
   ```

3. **Launch the dashboard**:
   ```powershell
   streamlit run app.py
   ```

## Video Walkthrough

A complete video walkthrough of this implementation will be provided on LinkedIn (tagging @CodeAlpha). Connect to view the business impact and architectural decisions driving this tool.
