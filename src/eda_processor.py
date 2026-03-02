import os
import re
import pandas as pd
import numpy as np

def clean_text(raw_text):
    if not isinstance(raw_text, str):
        return ""
    
    # Strip basic HTML tags
    text = re.sub(r'<[^>]+>', '', raw_text)
    # Lowercase and remove extra whitespace
    text = text.lower()
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def execute_eda():
    in_path = 'data/raw_esg_data.csv'
    out_path = 'data/cleaned_esg_data.csv'
    
    if not os.path.exists(in_path):
        print(f"Error: {in_path} not found. Run scraper first.")
        return
        
    df_esg = pd.read_csv(in_path)
    initial_shape = df_esg.shape[0]
    
    # Drop rows without actual text content
    df_esg.dropna(subset=['text'], inplace=True)
    
    # Apply text normalization
    df_esg['cleaned_text'] = df_esg['text'].apply(clean_text)
    
    # Extract basic metadata
    df_esg['word_count'] = df_esg['cleaned_text'].apply(lambda x: len(x.split()))
    
    # Remove empty strings after cleaning
    df_esg = df_esg[df_esg['word_count'] > 0].copy()
    
    df_esg.to_csv(out_path, index=False)
    
    final_shape = df_esg.shape[0]
    dropped = initial_shape - final_shape
    
    avg_words = int(np.round(df_esg['word_count'].mean(), -1))
    proc_records = int(np.round(final_shape, -1))
    
    print("EDA diagnostics complete:")
    print(f"- Processed ~{proc_records if proc_records > 0 else final_shape} records")
    if dropped > 0:
        print(f"- Dropped ~{int(np.round(dropped, -1))} anomalous rows")
    print(f"- Average extracted document length: ~{avg_words} words")
    print(f"- Cleaned data written to {out_path}")

if __name__ == "__main__":
    execute_eda()
