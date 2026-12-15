from config.stage_settings.extraction_config.extraction_model import ExtractionModel
from src.data_extraction.implementations.json_extractor import JsonExtractor 
from src.data_extraction.implementations.parquet_extractor import ParquetExtractor
from config.interfaces_info.extraction_info.extraction_info import S3Extraction
from mypy_boto3_s3 import S3Client
def return_extraction_data(s3_client:S3Client, bucket_name:str, layer:str) -> dict[str, ExtractionModel]: 
    implementations = { 
        'JSON': ExtractionModel(JsonExtractor(s3_client), info=S3Extraction(bucket_name=bucket_name, layer=layer, prefix='JSONs/')) , 
        'Parquets': ExtractionModel(ParquetExtractor(s3_client), S3Extraction(bucket_name=bucket_name, layer=layer, prefix='parquets/'))
    }
    return implementations
def return_silver_extraction_data(s3_client:S3Client, bucket_name:str, layer:str) -> dict[str, ExtractionModel]: 
    implementation = { 
        'silver_parquets': ExtractionModel(ParquetExtractor(s3_client), S3Extraction(layer=layer, bucket_name=bucket_name, prefix='parquets/'))
    } 
    return implementation