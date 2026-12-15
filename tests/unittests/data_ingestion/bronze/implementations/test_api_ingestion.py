from unittest.mock import MagicMock, patch
from config.interfaces_info.ingestion_info.ingestion_info import S3Ingestion
import json
from src.data_ingestion.bronze.implementations.api_s3_ingestion import APIS3Ingestion, APIIngestionErrors
from botocore.exceptions import ClientError, BotoCoreError
import logging 
import pytest
def test_success_api_ingestion():


    s3_client = MagicMock()
    saver = APIS3Ingestion(s3_client)

    data = {'NasaPower' : {'data': [1,2,3], 'status': 'success'}}
    ingestion = S3Ingestion(data=data, bucket_name='bucket_falso' , layer='bronze')
    save = saver.save(ingestion)

    s3_client.put_object.assert_called_once()

    kwargs = s3_client.put_object.call_args.kwargs

    assert kwargs["Bucket"] == "bucket_falso"
    assert kwargs["Key"] == "bronze/JSONs/NasaPower/NasaPower.json"
    assert json.loads(kwargs["Body"]) == data['NasaPower']
    assert save.ingested_data == {'NasaPower': True}
    assert save.errors == {}
def test_clienterror_ingestion(caplog): 
    s3_client = MagicMock()
    
    s3_client.put_object.side_effect = ClientError(
        {
            "Error": {
                "Code": "AccessDenied",
                "Message": "Access denied"
            }
        },
        "PutObject"
        )
    saver = APIS3Ingestion(s3_client)
    data = {'NasaPower' : {'data': [1,2,3], 'status': 'success'}}
    ingestion = S3Ingestion(data=data, bucket_name='bucket_falso' , layer='bronze')
    with pytest.raises(APIIngestionErrors): 
        saver.save(ingestion)
    assert 'injetar' in caplog.text
@patch('src.data_ingestion.bronze.implementations.api_s3_ingestion.json.dumps')
def test_json_error(mock_dumps, caplog): 
    mock_dumps.side_effect = TypeError("Erro ao serializar o json")
    s3_client = MagicMock()
    saver = APIS3Ingestion(s3_client)
    data = {'NasaPower' : {'data': [1,2,3], 'status': 'success'}}
    ingestion = S3Ingestion(data=data, bucket_name='bucket_falso' , layer='bronze')
    with caplog.at_level(logging.WARNING):
        save = saver.save(ingestion)
    assert 'serializar' in caplog.text
    assert save.ingested_data == {'NasaPower': False}
    assert save.errors == {'NasaPower': {'error': 'Erro ao serializar o json'}}
def test_no_data(): 
    s3_client = MagicMock()
    saver = APIS3Ingestion(s3_client)
    ingestion = S3Ingestion(data={}, bucket_name='bucket_falso' , layer='bronze')
    with pytest.raises(APIIngestionErrors): 
        saver.save(ingestion)
def test_botocorre_error(): 
    s3_client = MagicMock()
    fake_data = {'NasaPower': {'data': [1,2,3]}}
    s3_client.put_object.side_effect = BotoCoreError( 
        motivo='Erro interno'
    )
    saver = APIS3Ingestion(s3_client)
    ingestion = S3Ingestion(data=fake_data, bucket_name='bucket_falso' , layer='bronze')
    with pytest.raises(APIIngestionErrors):
        saver.save(ingestion)