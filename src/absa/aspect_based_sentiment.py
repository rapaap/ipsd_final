import pandas as pd
from google.cloud import bigquery
from transformers import pipeline
import torch

# Definisi aspek
ASPECTS = {
    'keamanan': ['keamanan', 'security', 'aman', 'password', 'biometric', 'otp', 'penipuan', 'fraud'],
    'kecepatan': ['cepat', 'lambat', 'loading', 'lag', 'lemot', 'ngelag', 'transfer'],
    'fitur_saving': ['saving', 'tabungan', 'bunga', 'deposito', 'investasi', 'rencana'],
    'biaya': ['biaya', 'gratis', 'fee', 'admin', 'potongan', 'charge', 'mahal', 'murah'],
    'ui_ux': ['tampilan', 'desain', 'interface', 'ui', 'ux', 'navigasi', 'menu', 'fitur']
}

class ABSAAnalyzer:
    def __init__(self):
        # Load sentiment model (gunakan model Bahasa Indonesia)
        self.sentiment_model = pipeline(
            "sentiment-analysis",
            model="mdhugol/indonesia-bert-sentiment-classification"
        )
        
    def extract_aspects(self, text):
        """Extract aspek dari text"""
        found_aspects = []
        text_lower = text.lower()
        
        for aspect, keywords in ASPECTS.items():
            if any(keyword in text_lower for keyword in keywords):
                found_aspects.append(aspect)
        
        return found_aspects if found_aspects else ['general']
    
    def analyze_sentiment(self, text):
        """Analyze sentiment"""
        try:
            result = self.sentiment_model(text[:512])[0]  # Limit 512 chars
            return result['label'], result['score']
        except:
            return 'neutral', 0.5
    
    def process_reviews(self, df):
        """Process seluruh reviews"""
        results = []
        
        for idx, row in df.iterrows():
            review_id = row['review_id']
            text = row['content_clean']
            
            # Extract aspects
            aspects = self.extract_aspects(text)
            
            # Analyze sentiment
            sentiment, confidence = self.analyze_sentiment(text)
            
            for aspect in aspects:
                results.append({
                    'review_id': review_id,
                    'aspect': aspect,
                    'sentiment': sentiment,
                    'confidence': confidence,
                    'mention_count': 1
                })
        
        return pd.DataFrame(results)

# Main execution
if __name__ == "__main__":
    # Read from BigQuery
    client = bigquery.Client(project='absa-bank-project-2025')
    
    query = """
    SELECT review_id, content_clean, score
    FROM `absa-bank-project-2025.bank_reviews.processed_reviews`
    LIMIT 1000
    """
    
    df = client.query(query).to_dataframe()
    
    # Analyze
    analyzer = ABSAAnalyzer()
    results_df = analyzer.process_reviews(df)
    
    # Write to BigQuery
    results_df.to_gbq(
        'bank_reviews.aspect_sentiments',
        project_id='absa-bank-project-2025',
        if_exists='append'
    )
    
    print(f"Processed {len(results_df)} aspect-sentiment pairs")