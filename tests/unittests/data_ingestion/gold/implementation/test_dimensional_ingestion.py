import logging
from io import BytesIO
from unittest.mock import MagicMock

import pandas as pd
import pytest
from botocore.exceptions import BotoCoreError, ClientError, ParamValidationError

from config.interfaces_info.ingestion_info.ingestion_info import S3Ingestion
from src.data_ingestion.gold.implementation.dimension_facts_ingestion import (
    DimensionalIngestion,
    DimensionalIngestionErrors,
)


def test_success_gold_ingestion():
    s3_client = MagicMock()
    data = {
        "dims": {
            "dim_zone": pd.DataFrame({"zone_id": [1, 2], "name": ["A", "B"]}),
        },
        "facts": {
            "fact_trip": pd.DataFrame({"trip_id": [10], "zone_id": [1]}),
        },
    }

    result = DimensionalIngestion(s3_client).save(
        S3Ingestion(layer="gold", data=data, bucket_name="bucket_falso")
    )

    assert result.ingested_data == {"dim_zone": True, "fact_trip": True}
    assert result.errors == {}
    assert s3_client.put_object.call_count == 2
    expected_keys = [
        "gold/parquets/dim_zone/dim_zone.parquet",
        "gold/parquets/fact_trip/fact_trip.parquet",
    ]
    for call, expected_key in zip(s3_client.put_object.call_args_list, expected_keys):
        assert call.kwargs["Bucket"] == "bucket_falso"
        assert call.kwargs["Key"] == expected_key
        saved_df = pd.read_parquet(BytesIO(call.kwargs["Body"]))
        assert not saved_df.empty


def test_no_gold_data():
    ingestion = DimensionalIngestion(MagicMock())

    with pytest.raises(DimensionalIngestionErrors, match="nenhum dado foi modelado"):
        ingestion.save(
            S3Ingestion(layer="gold", data={}, bucket_name="bucket_falso")
        )


def test_client_error_gold_ingestion(caplog):
    s3_client = MagicMock()
    s3_client.put_object.side_effect = ClientError(
        {"Error": {"Code": "AccessDenied", "Message": "Access denied"}},
        "PutObject",
    )
    data = {"facts": {"fact_trip": pd.DataFrame({"trip_id": [1]})}}

    with caplog.at_level(logging.WARNING), pytest.raises(
        DimensionalIngestionErrors, match="Erro de cliente"
    ):
        DimensionalIngestion(s3_client).save(
            S3Ingestion(layer="gold", data=data, bucket_name="bucket_falso")
        )

    assert "Erro de cliente" in caplog.text


def test_param_validation_error_gold_ingestion(caplog):
    s3_client = MagicMock()
    s3_client.put_object.side_effect = ParamValidationError(
        report="Invalid parameter value"
    )
    data = {"dims": {"dim_zone": pd.DataFrame({"zone_id": [1]})}}

    with caplog.at_level(logging.WARNING):
        result = DimensionalIngestion(s3_client).save(
            S3Ingestion(layer="gold", data=data, bucket_name="bucket_falso")
        )

    assert "objeto dim_zone" in caplog.text
    assert result.ingested_data == {"dim_zone": False}
    assert result.errors == {
        "dim_zone": {
            "error": "Parameter validation failed:\nInvalid parameter value"
        }
    }


def test_botocore_error_gold_ingestion():
    s3_client = MagicMock()
    s3_client.put_object.side_effect = BotoCoreError(motivo="Erro interno")
    data = {"facts": {"fact_trip": pd.DataFrame({"trip_id": [1]})}}

    with pytest.raises(DimensionalIngestionErrors, match="Erro botocore"):
        DimensionalIngestion(s3_client).save(
            S3Ingestion(layer="gold", data=data, bucket_name="bucket_falso")
        )
