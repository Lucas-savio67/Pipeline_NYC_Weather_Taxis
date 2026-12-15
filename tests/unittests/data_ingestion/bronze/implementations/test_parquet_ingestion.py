from src.data_ingestion.bronze.implementations.parquet_ingestion import ParquetIngestionErrors, ParquetIngestionS3 
from unittest.mock import MagicMock
from config.interfaces_info.ingestion_info.ingestion_info import S3Ingestion
import logging 
from botocore.exceptions import ClientError, BotoCoreError
import pytest
def test_success_parquet_ingestion(): 
    s3_client = MagicMock()
    saver = ParquetIngestionS3(s3_client) 
    ingestion = S3Ingestion(data={'yellow_taxis_trips': ['taxis_trips.parquet']}, layer='bronze' , bucket_name='bucket_falso')
    save = saver.save(
        ingestion
    )

    s3_client.upload_file.assert_called_once_with(
        "taxis_trips.parquet",
        "bucket_falso",
        "bronze/parquets/yellow_taxis_trips/taxis_trips.parquet"
    )
    assert save.ingested_data == {'yellow_taxis_trips': True}
    assert save.errors == {}
def test_no_data(): 
    s3_client = MagicMock()
    saver = ParquetIngestionS3(s3_client) 
    ingestion = S3Ingestion(data={}, layer='bronze' , bucket_name='bucket_falso')
    with pytest.raises(ParquetIngestionErrors): 
        saver.save(
                ingestion
            )
def test_clienterror(): 
    s3_client = MagicMock()
    s3_client.upload_file.side_effect = ClientError(
        {
            "Error": {
                "Code": "AccessDenied",
                "Message": "Access denied"
            }
        },
        "UploadFile"
        )
    saver = ParquetIngestionS3(s3_client)
    ingestion = S3Ingestion(data={'yellow_taxis_trips': ['taxis_trips.parquet']}, layer='bronze' , bucket_name='bucket_falso')
    with pytest.raises(ParquetIngestionErrors):
        save =saver.save(
                        ingestion
                    )
def test_no_parquet_file(caplog): 
    s3_client = MagicMock()
    saver = ParquetIngestionS3(s3_client)
    ingestion = S3Ingestion(data={'yellow_taxis_trips': []}, layer='bronze' , bucket_name='bucket_falso')
    with caplog.at_level(logging.WARNING):
        save = saver.save(
                                ingestion
                            )
    assert 'referente' in caplog.text
    assert save.errors== {'yellow_taxis_trips': {'error': 'no_files'}}
    assert save.ingested_data == {'yellow_taxis_trips': False}
def test_botocorre_error(): 
    s3_client = MagicMock()
    
    s3_client.upload_file.side_effect = BotoCoreError( 
        motivo='Erro interno'
    )
    fake_data =  {'yellow_taxis_trips': ['taxis_trips.parquet']} 
    saver = ParquetIngestionS3(s3_client)
    ingestion = S3Ingestion(data=fake_data, layer='bronze' , bucket_name='bucket_falso')
    with pytest.raises(ParquetIngestionErrors):
        saver.save(ingestion)