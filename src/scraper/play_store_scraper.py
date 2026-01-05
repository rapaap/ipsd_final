from google_play_scraper import app, Sort, reviews_all
import pandas as pd
import json
from datetime import datetime

def scrape_reviews(app_id, max_reviews=5000):
    """
    Scrape reviews dari Google Play Store
    app_id: contoh 'com.bca' untuk BCA mobile
    """
    print(f"Scraping reviews for {app_id}...")
    
    # Scrape app info
    app_info = app(app_id, lang='id', country='id')
    
    # Scrape reviews
    reviews_data = reviews_all(
        app_id,
        sleep_milliseconds=0,
        lang='id',
        country='id',
        sort=Sort.NEWEST
    )
    
    # Batasi jumlah reviews
    reviews_data = reviews_data[:max_reviews]
    
    # Convert to DataFrame
    df = pd.DataFrame(reviews_data)
    
    # Tambahkan metadata
    df['app_name'] = app_info['title']
    df['app_id'] = app_id
    df['scraped_at'] = datetime.now().isoformat()
    
    return df

# Eksekusi scraping
if __name__ == "__main__":
    # Pilih aplikasi bank
    app_id = "com.bca"  # Ganti sesuai pilihan
    
    # Scrape
    df_reviews = scrape_reviews(app_id, max_reviews=5000)
    
    # Save lokal untuk backup
    df_reviews.to_csv('data/raw_reviews.csv', index=False)
    
    # Save sebagai JSON untuk upload ke GCS
    df_reviews.to_json('data/raw_reviews.json', 
                       orient='records', 
                       lines=True)
    
    print(f"Total reviews scraped: {len(df_reviews)}")
    print(df_reviews.head())