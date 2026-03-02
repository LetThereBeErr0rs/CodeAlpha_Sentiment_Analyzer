import os
import pandas as pd
import numpy as np
from textblob import TextBlob

def analyze_sentiment(text):
    if not isinstance(text, str) or not text.strip():
        return 0.0
    
    blob = TextBlob(text)
    return blob.sentiment.polarity

def categorize_score(score):
    if score > 0.05:
        return 'Positive'
    elif score < -0.05:
        return 'Negative'
    else:
        return 'Neutral'

def execute_sentiment_pipeline():
    in_path = 'data/cleaned_esg_data.csv'
    out_path = 'data/final_sentiment_data.csv'
    
    if not os.path.exists(in_path):
        print(f"Error: {in_path} not found. Run eda_processor first.")
        return
        
    df_esg = pd.read_csv(in_path)
    
    # Calculate polarity score
    df_esg['sent_score'] = df_esg['cleaned_text'].apply(analyze_sentiment)
    
    # Bucket scores logically
    df_esg['sentiment_category'] = df_esg['sent_score'].apply(categorize_score)
    
    df_esg.to_csv(out_path, index=False)
    
    # Console output rounding naturally
    total_analyzed = len(df_esg)
    pos_count = len(df_esg[df_esg['sentiment_category'] == 'Positive'])
    
    # Create natural sounding numbers
    rounded_analyzed = f"~{int(np.round(total_analyzed, -1))}" if total_analyzed > 10 else str(total_analyzed)
    
    print("Sentiment scoring complete:")
    print(f"- Scored {rounded_analyzed} documents")
    print(f"- Identified {pos_count} positive records")
    print(f"- Final dataset saved to {out_path}")

if __name__ == "__main__":
    execute_sentiment_pipeline()
