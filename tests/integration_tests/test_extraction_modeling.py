
import boto3
import pandas as pd
from moto import mock_aws
import pytest
from io import BytesIO
from src.data_extraction.implementations.parquet_extractor import ParquetExtractor
from src.data_extraction.data_extraction import DataExtraction
from utils.name_cleaner import name_cleaner
from src.data_modeling.data_modeling import DataModeling 
from src.data_modeling.implementations.df_modeling import DfModeling
from src.data_modeling.implementations.merge_tables import MergeModeling
from src.data_modeling.implementations.specific_mergings.taxis_zones_merge import TaxisZonesMerge
from pathlib import Path 
from utils.modeling_schema_validator import modeling_schema_validation
from config.interfaces_info.extraction_info.extraction_info import S3Extraction
@pytest.fixture
def df():
    return pd.DataFrame({
        'id_prestadora': [1, 2, 6, 7],
        'nome_prestadora': [
            'Creative Mobile Technologies, LLC',
            'Curb Mobility, LLC',
            'Myle Technologies Inc',
            'Helix',
        ],
        'data_hora_inicio': pd.to_datetime([
            '2026-01-01 10:00:00',
            '2026-01-01 11:00:00',
            '2026-01-01 12:00:00',
            '2026-01-01 13:00:00',
        ]),
        'data_hora_termino': pd.to_datetime([
            '2026-01-01 10:15:00',
            '2026-01-01 11:20:00',
            '2026-01-01 12:10:00',
            '2026-01-01 13:25:00',
        ]),
        'data_hora_partida': [
            '2026010110',
            '2026010111',
            '2026010112',
            '2026010113',
        ],
        'id_local_embarque': [1, 2, 3, 4],
        'id_local_desembarque': [2, 3, 4, 1],
        'qtd_passageiros': [1, 2, 1, 3],
        'distância_viagem': [2.4, 3.1, 1.8, 4.2],
        'id_tipo_pagamento': [1, 2, 1, 3],
        'tipo_pagamento': ['Credit card', 'Cash', 'Credit card', 'No charge'],
        'tipo_tarifa': ['Standard rate'] * 4,
        'valor_total_viagem': [18.5, 24.0, 15.75, 32.4],
    })
@mock_aws 
def test_success_extraction_modeling(df, monkeypatch): 
    bucket = 'bucket_falso'
    key = 'silver/yellow_taxis_trips/yellow_taxis_trips.parquet'
    s3_client = boto3.client("s3", region_name="us-east-1")
    s3_client.create_bucket(Bucket=bucket)
    buffer = BytesIO()
    df.to_parquet(buffer)
    buffer.seek(0)
    s3_client.put_object(
        Bucket=bucket,
        Key=key,
        Body=buffer.getvalue(),
    ) 
    parquet_extractor = ParquetExtractor(s3_client)
    extractor = DataExtraction(parquet_extractor) 
    extracted_data = extractor.extract_general_data(
        S3Extraction(
            layer="silver",
            bucket_name="bucket_falso",
            prefix="yellow_taxis_trips/yellow_taxis_trips.parquet",
        )
    )
    name = list(extracted_data.keys())
    new_name = name_cleaner(name) 
    extracted_data = dict(zip(new_name , extracted_data.values()))
    
    
    def fake_read_parquet(path, engine):
                        assert path == [fake_parquet]
                        assert engine == 'pyarrow'
                        return complementary_data.copy()
                
    monkeypatch.setattr(
                        'src.data_modeling.implementations.merge_tables.pd.read_parquet',
                        fake_read_parquet,
                                        )
    def fake_discover_parquets(paths):
                    assert paths['Taxis_zones'] == Path(
                        'data/complementar_data/parquets/NYC_taxis_zones'
                    )
                    return {'Taxis_zones': [fake_parquet]}
    rules = { 
        'dimensions': { 
            'yellow_taxis_trips': { 
                'dim_provedor': { 
                    'columns': ['id_prestadora', 'nome_prestadora'] , 
                    'validation': {
                        'required_columns': { 
                            'id_prestadora' : [1,2,6,7]                   
                        } , 
                    }
                }
            } , 
        } , 
        'facts':{ 
            'yellow_taxis_trips' : { 
                'fato_viagens' : { 
                    'columns': 'all'
                }
            }
        } , 
        'merge_dimensions': {
            'yellow_taxis_trips': { 
                'dim_zonas_taxi': { 
                    'columns': ['id_local_embarque'] , 
                    'required_data': {
                        'Taxis_zones': Path('data/complementar_data/parquets/NYC_taxis_zones')
                        } , 
                    'merge_rules': { 
                        'method': TaxisZonesMerge._criar_dim_taxis_zones , 
                        'right_on': 'Location ID' , 
                        'left_on': 'id_local_embarque' , 
                        'how': 'inner' , 
                        'drop_columns': ['Shape Area' , 'Shape Length' , 'Shape Geometry']
                        }
                    }
                }
            }
        }
    fake_parquet = Path('fake_taxis_zones.parquet')
    complementary_data = pd.DataFrame({
                    'Location ID': [1, 2, 3, 5],
                    'Zone': ['Zone 1', 'Zone 2', 'Zone 3', 'Zone 5'],
                    'Shape Geometry': [None] * 4,
                    'Shape Length': [0] * 4,
                    'Shape Area': [0] * 4,
    })
    
    
    df_modeling = DfModeling(rules , modeling_schema_validation , MergeModeling())
    modelate_data = DataModeling(df_modeling).modelate_data(extracted_data, fake_discover_parquets) 
    expected_dim = df[['id_prestadora', 'nome_prestadora']].drop_duplicates().reset_index(drop=True)
    expected_merge_dim = pd.DataFrame({
        'id_local_embarque': [1, 2, 3],
        'Location ID': [1, 2, 3],
        'Zone': ['Zone 1', 'Zone 2', 'Zone 3'],
    })

    pd.testing.assert_frame_equal(
        modelate_data['facts']['fato_viagens'],
        df,
    )
    pd.testing.assert_frame_equal(
        modelate_data['dims']['dim_provedor'],
        expected_dim,
    )
    pd.testing.assert_frame_equal(
        modelate_data['merge_dims']['dim_zonas_taxi'],
        expected_merge_dim,
    )
