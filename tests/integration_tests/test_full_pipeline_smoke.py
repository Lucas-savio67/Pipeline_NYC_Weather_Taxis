from io import BytesIO
from pathlib import Path
from unittest.mock import Mock

import boto3
import pandas as pd
from moto import mock_aws
import logging
from config.stage_settings.extraction_config.extraction_data import (
    return_extraction_data,
    return_silver_extraction_data,
)
from config.stage_settings.extraction_config.extraction_settings import (
    ExtractionOrchestration,
)
from config.stage_settings.ingestion_config.ingestion_data import (
    return_gold_ingestion_data,
    return_silver_ingestion_data,
)
from config.stage_settings.ingestion_config.ingestion_models import IngestionModel
from config.stage_settings.ingestion_config.ingestion_settings import (
    IngestionOrchestration,
)
from config.stage_settings.modeling_config.modeling_data import return_modeling_data
from config.stage_settings.modeling_config.modeling_settings import (
    ModelingOrchestration,
)
from config.modeling_rules.modeling_rules import modeling_rules
from config.stage_settings.reading_config.reading_settings import (
    ReadingOrchestration,
)
from config.stage_settings.transformation_config.transformation_data import (
    return_generic_transforming_data,
    return_specific_transforming_data,
)
from config.stage_settings.transformation_config.transformation_settings import (
    TransformingOrchestration,
)
from src.data_extraction.data_extraction import DataExtraction
from src.data_ingestion.bronze.implementations.api_s3_ingestion import APIS3Ingestion
from src.data_ingestion.bronze.implementations.parquet_ingestion import (
    ParquetIngestionS3,
)
from src.data_ingestion.data_ingestion import DataIngestion
from src.data_modeling.data_modeling import DataModeling
from src.data_reading.data_reading import DataReading
from src.data_reading.implementations.api_reading import APIReading
from src.data_transforming.data_transforming import DataTransforming
from utils.modeling_schema_validator import modeling_schema_validation
from utils.name_cleaner import name_cleaner
from config.interfaces_info.ingestion_info.ingestion_info import S3Ingestion

@mock_aws
def test_full_pipeline_with_simulated_data(tmp_path, monkeypatch, caplog):
    bucket = "pipeline-smoke-test"
    s3_client = boto3.client("s3", region_name="us-east-1")
    s3_client.create_bucket(Bucket=bucket)
    with caplog.at_level(logging.INFO):
        nasa_payload = {
            "properties": {
                "parameter": {
                    "T2M": {"2026010100": 4.5, "2026010101": 5.0},
                }
            }
        }
        response = Mock()
        response.status_code = 200
        response.json.return_value = nasa_payload
        monkeypatch.setattr(
            "src.data_reading.implementations.api_reading.requests.get",
            Mock(return_value=response),
        )

        read_data = ReadingOrchestration(DataReading).orchestrate_reading(
            {"APIs": APIReading({"NasaPower": {"url": "https://fake.invalid"}})}
        )

        taxi_data = pd.DataFrame(
            {
                "VendorID": pd.Series([1, 2, 6, 7, 1, 2, 6], dtype="int32"),
                "tpep_pickup_datetime": pd.Series(
                    [
                        "2026-01-01 10:00:00",
                        "2026-01-01 11:00:00",
                        "2026-01-01 12:00:00",
                        "2026-01-01 13:00:00",
                        "2026-01-01 14:00:00",
                        "2026-01-01 15:00:00",
                        "2026-01-01 16:00:00",
                    ],
                    dtype="datetime64[us]",
                ),
                "tpep_dropoff_datetime": pd.Series(
                    [
                        "2026-01-01 10:15:00",
                        "2026-01-01 11:15:00",
                        "2026-01-01 12:15:00",
                        "2026-01-01 13:15:00",
                        "2026-01-01 14:15:00",
                        "2026-01-01 15:15:00",
                        "2026-01-01 16:15:00",
                    ],
                    dtype="datetime64[us]",
                ),
                "passenger_count": [1, 1, 2, 1, 2, 3, 1],
                "trip_distance": [1.2, 2.3, 3.4, 4.5, 5.6, 6.7, 7.8],
                "RatecodeID": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 99.0],
                "store_and_fwd_flag": ["N"] * 7,
                "PULocationID": pd.Series([1, 2, 3, 4, 5, 6, 7], dtype="int32"),
                "DOLocationID": pd.Series([2, 3, 4, 5, 6, 7, 1], dtype="int32"),
                "payment_type": pd.Series([0, 1, 2, 3, 4, 5, 6], dtype="int64"),
                "fare_amount": [10.0, 12.0, 14.0, 16.0, 18.0, 20.0, 22.0],
                "extra": [0.0] * 7,
                "mta_tax": [0.5] * 7,
                "tip_amount": [1.0] * 7,
                "tolls_amount": [0.0] * 7,
                "improvement_surcharge": [0.3] * 7,
                "total_amount": [11.8, 13.8, 15.8, 17.8, 19.8, 21.8, 23.8],
                "congestion_surcharge": [0.0] * 7,
                "Airport_fee": [0.0] * 7,
                "cbd_congestion_fee": [0.0] * 7,
            }
        )
        taxi_file = tmp_path / "yellow_tripdata_test.parquet"
        taxi_data.to_parquet(taxi_file)

        IngestionOrchestration(DataIngestion).orchestrate_ingestion(
            {
                "APIs": IngestionModel(
                    APIS3Ingestion(s3_client),
                    S3Ingestion(
                        bucket_name=bucket,
                        layer="bronze",
                        data=read_data["APIs"],
                    ),
                ),
                "Parquets": IngestionModel(
                    ParquetIngestionS3(s3_client),
                    S3Ingestion(bucket_name=bucket, layer='bronze' , data={"yellow_taxis_trips": [str(taxi_file)]})
                ),
            }
        )

        extraction = ExtractionOrchestration(DataExtraction)
        bronze_data = extraction.orchestrate_extraction(
            return_extraction_data(s3_client, bucket, "bronze")
        )
        transformation = TransformingOrchestration(DataTransforming)
        specific_data = transformation.orchestrate_transforming(
            return_specific_transforming_data(bronze_data)
        )
        generic_data = transformation.orchestrate_transforming(
            return_generic_transforming_data(specific_data)
        )

        IngestionOrchestration(DataIngestion).orchestrate_ingestion(
            return_silver_ingestion_data(s3_client, bucket, "silver", generic_data)
        )
        silver_data = extraction.orchestrate_extraction(
            return_silver_extraction_data(s3_client, bucket, "silver")
        )

        zones_file = tmp_path / "taxi_zones.parquet"
        pd.DataFrame(
            {
                "Location ID": pd.Series([1, 2, 3, 4, 5, 6, 7], dtype="int32"),
                "Zone": [f"Zone {zone_id}" for zone_id in range(1, 8)],
                "Shape Area": [0.0] * 7,
                "Shape Length": [0.0] * 7,
                "Shape Geometry": [None] * 7,
            }
        ).to_parquet(zones_file)

        def discover_test_zones(paths: dict[str, Path]) -> dict[str, list[Path]]:
            assert "Taxis_zones" in paths
            return {"Taxis_zones": [zones_file]}

        modeling_data = return_modeling_data(
            modeling_rules,
            modeling_schema_validation,
            silver_data,
            name_cleaner,
            discover_test_zones,
        )
        modeled_data = ModelingOrchestration(DataModeling).orchestrate_data_modeling(
            modeling_data
        )

        IngestionOrchestration(DataIngestion).orchestrate_ingestion(
            return_gold_ingestion_data(s3_client, bucket, "gold", modeled_data)
        )

        assert set(modeled_data) == {"dims", "facts", "merge_dims"}
        assert len(modeled_data["facts"]["fato_viagens"]) == 7
        climate_dimension = modeled_data["dims"]["dim_clima"]
        assert climate_dimension.columns.tolist() == [
            "data_hora",
            "Temperatura a 2 metros",
            "datahora_pk",
        ]
        assert climate_dimension["Temperatura a 2 metros"].tolist() == [4.5, 5.0]
        assert modeled_data["dims"]["dim_tipo_tarifa"]["id_tarifa"].tolist() == [
            1.0,
            2.0,
            3.0,
            4.0,
            5.0,
            6.0,
            99.0,
        ]
        assert modeled_data["dims"]["dim_tipo_pagamento"]["id_tipo_pagamento"].tolist() == [
            0,
            1,
            2,
            3,
            4,
            5,
            6,
        ]
        gold_objects = s3_client.list_objects_v2(
            Bucket=bucket, Prefix="gold/parquets/"
        )["Contents"]
        assert {obj["Key"] for obj in gold_objects} == {
            "gold/parquets/dim_clima/dim_clima.parquet",
            "gold/parquets/dim_provedor/dim_provedor.parquet",
            "gold/parquets/dim_tipo_tarifa/dim_tipo_tarifa.parquet",
            "gold/parquets/dim_tipo_pagamento/dim_tipo_pagamento.parquet",
            "gold/parquets/dim_zonas_taxi/dim_zonas_taxi.parquet",
            "gold/parquets/fato_viagens/fato_viagens.parquet",
        }

        fact_object = s3_client.get_object(
            Bucket=bucket, Key="gold/parquets/fato_viagens/fato_viagens.parquet"
        )
        saved_facts = pd.read_parquet(BytesIO(fact_object["Body"].read()))
        assert len(saved_facts) == 7

        climate_object = s3_client.get_object(
            Bucket=bucket, Key="gold/parquets/dim_clima/dim_clima.parquet"
        )
        saved_climate = pd.read_parquet(BytesIO(climate_object["Body"].read()))
        assert saved_climate["Temperatura a 2 metros"].tolist() == [4.5, 5.0]
