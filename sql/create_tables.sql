-- Buat dataset
CREATE SCHEMA IF NOT EXISTS `spring-radar-479503-b0.bank_reviews`;

-- Tabel raw reviews
CREATE OR REPLACE TABLE `spring-radar-479503-b0.bank_reviews.raw_reviews` (
  review_id STRING,
  user_name STRING,
  content STRING,
  score INT64,
  thumbs_up_count INT64,
  review_created_version STRING,
  review_at TIMESTAMP,
  reply_content STRING,
  replied_at TIMESTAMP,
  app_name STRING,
  app_id STRING,
  scraped_at TIMESTAMP
);

-- Tabel processed reviews
CREATE OR REPLACE TABLE `spring-radar-479503-b0.bank_reviews.processed_reviews` (
  review_id STRING,
  content_clean STRING,
  score INT64,
  review_date DATE,
  word_count INT64,
  has_emoji BOOL,
  sentiment_label STRING,
  processed_at TIMESTAMP
);

-- Tabel aspect sentiments
CREATE OR REPLACE TABLE `spring-radar-479503-b0.bank_reviews.aspect_sentiments` (
  review_id STRING,
  aspect STRING,
  sentiment STRING,
  confidence FLOAT64,
  mention_count INT64,
  created_at TIMESTAMP
);

-- Tabel forecast results
CREATE OR REPLACE TABLE `spring-radar-479503-b0.bank_reviews.forecast_results` (
  forecast_date DATE,
  aspect STRING,
  predicted_satisfaction FLOAT64,
  lower_bound FLOAT64,
  upper_bound FLOAT64,
  churn_risk STRING,
  created_at TIMESTAMP
);
