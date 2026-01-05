import apache_beam as beam
from apache_beam.options.pipeline_options import PipelineOptions
import re
import json

class CleanText(beam.DoFn):
    def process(self, element):
        """Clean review text"""
        text = element['content']
        
        # Lowercase
        text = text.lower()
        
        # Remove URLs
        text = re.sub(r'http\S+|www\S+', '', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Check emoji
        has_emoji = bool(re.search(r'[^\w\s,.]', text))
        
        element['content_clean'] = text
        element['word_count'] = len(text.split())
        element['has_emoji'] = has_emoji
        element['review_date'] = element['at'][:10]  # Extract date
        
        yield element

def run_pipeline():
    options = PipelineOptions(
        project='absa-bank-project-2025',
        runner='DataflowRunner',
        region='asia-southeast2',
        temp_location='gs://absa-bank-raw-data/temp',
        staging_location='gs://absa-bank-raw-data/staging'
    )
    
    with beam.Pipeline(options=options) as pipeline:
        (
            pipeline
            | 'Read from GCS' >> beam.io.ReadFromText(
                'gs://absa-bank-raw-data/reviews/*.json'
            )
            | 'Parse JSON' >> beam.Map(json.loads)
            | 'Clean Text' >> beam.ParDo(CleanText())
            | 'Write to BigQuery' >> beam.io.WriteToBigQuery(
                'absa-bank-project-2025:bank_reviews.processed_reviews',
                write_disposition=beam.io.BigQueryDisposition.WRITE_TRUNCATE
            )
        )

if __name__ == '__main__':
    run_pipeline()