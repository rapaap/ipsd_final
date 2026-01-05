import pandas as pd
from prophet import Prophet
from google.cloud import bigquery
import matplotlib.pyplot as plt

def prepare_forecast_data(aspect='keamanan'):
    """Prepare data untuk forecasting"""
    client = bigquery.Client(project='absa-bank-project-2025')
    
    query = f"""
    SELECT 
        DATE(pr.review_date) as ds,
        AVG(CASE 
            WHEN asp.sentiment = 'positive' THEN 1.0
            WHEN asp.sentiment = 'neutral' THEN 0.5
            ELSE 0.0
        END) as y
    FROM `absa-bank-project-2025.bank_reviews.processed_reviews` pr
    JOIN `absa-bank-project-2025.bank_reviews.aspect_sentiments` asp
        ON pr.review_id = asp.review_id
    WHERE asp.aspect = '{aspect}'
    GROUP BY ds
    ORDER BY ds
    """
    
    df = client.query(query).to_dataframe()
    return df

def forecast_satisfaction(df, periods=30):
    """Forecast satisfaction untuk N hari ke depan"""
    model = Prophet(
        yearly_seasonality=True,
        weekly_seasonality=True,
        daily_seasonality=False
    )
    
    model.fit(df)
    
    # Buat future dataframe
    future = model.make_future_dataframe(periods=periods)
    forecast = model.predict(future)
    
    return forecast

def classify_churn_risk(satisfaction_score):
    """Klasifikasi churn risk"""
    if satisfaction_score < 0.3:
        return 'HIGH'
    elif satisfaction_score < 0.6:
        return 'MEDIUM'
    else:
        return 'LOW'

# Main execution
if __name__ == "__main__":
    all_forecasts = []
    
    for aspect in ASPECTS.keys():
        print(f"Forecasting for aspect: {aspect}")
        
        # Prepare data
        df = prepare_forecast_data(aspect)
        
        if len(df) < 10:
            print(f"Not enough data for {aspect}")
            continue
        
        # Forecast
        forecast = forecast_satisfaction(df, periods=30)
        
        # Extract future predictions
        future_forecast = forecast[forecast['ds'] > df['ds'].max()].copy()
        future_forecast['aspect'] = aspect
        future_forecast['churn_risk'] = future_forecast['yhat'].apply(classify_churn_risk)
        
        all_forecasts.append(future_forecast[['ds', 'aspect', 'yhat', 'yhat_lower', 'yhat_upper', 'churn_risk']])
    
    # Combine all forecasts
    final_forecast = pd.concat(all_forecasts)
    final_forecast.columns = ['forecast_date', 'aspect', 'predicted_satisfaction', 
                               'lower_bound', 'upper_bound', 'churn_risk']
    
    # Write to BigQuery
    client = bigquery.Client(project='absa-bank-project-2025')
    final_forecast.to_gbq(
        'bank_reviews.forecast_results',
        project_id='absa-bank-project-2025',
        if_exists='replace'
    )
    
    print("Forecasting complete!")