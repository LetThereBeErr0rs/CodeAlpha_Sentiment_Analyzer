import os
import random
import time
import requests
from bs4 import BeautifulSoup
import pandas as pd
import yfinance as yf
from edgar import set_identity, get_filings

def fetch_esg_news(ticker, retries=3):
    headers = {"User-Agent": "Mozilla/5.0"}
    url = f"https://news.google.com/search?q={ticker}+ESG+sustainability&hl=en-US&gl=US&ceid=US:en"
    
    for _ in range(retries):
        try:
            resp = requests.get(url, headers=headers, timeout=5)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, 'html.parser')
                news_items = []
                for tag in soup.find_all(['h3', 'a']):
                    text = tag.get_text(strip=True)
                    if len(text) > 30:
                        news_items.append(text)
                
                news_items = list(set(news_items))
                if news_items:
                    return news_items[:5]
        except requests.RequestException:
            time.sleep(1)
            
    return []

def fetch_edgar_10k(ticker):
    try:
        set_identity("ESG_Analyzer (analyst@example.com)")
        filings = get_filings(form="10-K", ticker=ticker)
        if filings:
            latest_10k = filings[0]
            doc = latest_10k.obj()
            text_content = doc.text[:2000]
            return text_content
    except Exception as e:
        print(f"EDGAR scrape failed for {ticker}: {e}")
    return ""

def fetch_yahoo_esg(ticker):
    try:
        t = yf.Ticker(ticker)
        if hasattr(t, 'sustainability') and t.sustainability is not None:
            esg_score = t.sustainability.loc['totalEsg', 'Value']
            return esg_score
    except Exception:
        pass
    
    return None

def generate_mock_data(tickers):
    mock_data = []
    mock_headlines = [
        "commits to 100% renewable energy by 2030",
        "faces backlash over greenwashing claims in latest marketing campaign",
        "appoints new Chief Diversity Officer to revamp corporate culture",
        "supply chain audit reveals poor labor conditions in overseas factories",
        "reports significant decrease in carbon footprint for Q3",
        "board of directors sued by shareholders over governance failures",
        "invests $50M in carbon capture technology startup",
        "fails to meet water usage reduction targets",
        "launches innovative employee wellness and mental health program",
        "fined by regulators for improper hazardous waste disposal"
    ]
    
    for ticker in tickers:
        for _ in range(random.randint(5, 10)):
            headline = f"{ticker} {random.choice(mock_headlines)}"
            mock_data.append({
                'ticker': ticker,
                'source': 'mocked_news',
                'text': headline,
                'yahoo_esg_score': round(random.uniform(20.0, 45.0), 1)
            })
            
        mock_data.append({
            'ticker': ticker,
            'source': 'mocked_10K',
            'text': f"Form 10-K excerpt for {ticker}: We recognize the growing importance of ESG factors. Climate change presents both physical and transition risks. Our governance structure ensures board-level oversight...",
            'yahoo_esg_score': round(random.uniform(20.0, 45.0), 1)
        })
        
    return mock_data

def run_pipeline():
    tickers = ["AAPL", "MSFT", "XOM", "TSLA"]
    esg_records = []
    
    print("Initiating raw data acquisition...")
    
    for ticker in tickers:
        print(f"Scraping sources for {ticker}...")
        y_score = fetch_yahoo_esg(ticker)
        
        news_items = fetch_esg_news(ticker)
        for item in news_items:
            esg_records.append({
                'ticker': ticker,
                'source': 'news',
                'text': item,
                'yahoo_esg_score': y_score
            })
            
        filing_text = fetch_edgar_10k(ticker)
        if filing_text:
            esg_records.append({
                'ticker': ticker,
                'source': '10-K',
                'text': filing_text,
                'yahoo_esg_score': y_score
            })
            
        time.sleep(1)
        
    df_esg = pd.DataFrame(esg_records)
    
    if df_esg.empty or len(df_esg) < 10:
        print("Live scraping blocked or returned insufficient data. Generating mocked dataset.")
        mock_data = generate_mock_data(tickers)
        df_esg = pd.DataFrame(mock_data)
        
    os.makedirs('data', exist_ok=True)
    out_path = 'data/raw_esg_data.csv'
    df_esg.to_csv(out_path, index=False)
    
    record_count = len(df_esg)
    rounded_count = f"~{round(record_count / 10) * 10}" if record_count > 20 else str(record_count)
    
    print(f"Acquisition complete. Saved {rounded_count} raw records to {out_path}.")

if __name__ == "__main__":
    run_pipeline()
