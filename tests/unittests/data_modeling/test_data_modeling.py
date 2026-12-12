from src.data_modeling.data_modeling import DataModeling 
from src.data_modeling.implementations.df_modeling import DfModeling, DfModelingErrors
from src.data_modeling.implementations.merge_tables import MergeModeling 
from src.data_modeling.implementations.specific_mergings.taxis_zones_merge import TaxisZonesMerge
import pytest 
import pandas as pd
import logging
from pathlib import Path
from utils.modeling_schema_validator import modeling_schema_validation
from typing import Any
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
def test_success_data_modeling(df, monkeypatch, caplog):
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
    fake_parquet = Path('fake_taxis_zones.parquet')
    complementary_data = pd.DataFrame({
                        'Location ID': [1, 2, 3, 5],
                        'Zone': ['Zone 1', 'Zone 2', 'Zone 3', 'Zone 5'],
                        'Shape Geometry': [None] * 4,
                        'Shape Length': [0] * 4,
                        'Shape Area': [0] * 4,
        })
    df_modeling = DfModeling(rules,modeling_schema_validation,MergeModeling())
    with caplog.at_level(logging.INFO, logger='src.data_modeling.data_modeling'):
            data_modeling = DataModeling(df_modeling).modelate_data(
                {'yellow_taxis_trips': df},
                fake_discover_parquets,
            )

    expected_fact = df.copy()
    expected_provider_dim = df[
            ['id_prestadora', 'nome_prestadora']
        ].drop_duplicates().dropna().reset_index(drop=True)
    expected_taxi_zones_dim = pd.DataFrame({
            'id_local_embarque': [1, 2, 3],
            'Location ID': [1, 2, 3],
            'Zone': ['Zone 1', 'Zone 2', 'Zone 3'],
        })

    pd.testing.assert_frame_equal(
            data_modeling['facts']['fato_viagens'],
            expected_fact,
        )
    pd.testing.assert_frame_equal(
            data_modeling['dims']['dim_provedor'],
            expected_provider_dim,
        )
    pd.testing.assert_frame_equal(
            data_modeling['merge_dims']['dim_zonas_taxi'],
            expected_taxi_zones_dim,
        )

    assert 'Informações de modelagem:' in caplog.text
    assert (
            "Erros: {'dim_errors': {}, 'fact_errors': {}, "
            "'merge_dims_errors': {}}"
        ) in caplog.text
    assert (
            "Status: {'dim_status': {'dim_provedor': True}, "
            "'fact_status': {'fato_viagens': True}, "
            "'merge_dims_status': {'dim_zonas_taxi': True}}"
        ) in caplog.text
def test_critical_error(df): 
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
    
    
    df_modeling = DfModeling(rules, modeling_schema_validation, MergeModeling)
    with pytest.raises(DfModelingErrors): 
        DataModeling(df_modeling).modelate_data({} ,Any )
def test_no_critical_error(df, monkeypatch, caplog): 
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
                        'left_on': 'id_local_embarque_fake' , 
                        'how': 'inner' , 
                        'drop_columns': ['Shape Area' , 'Shape Length' , 'Shape Geometry']
                        }
                    }
                }
            }
        }
    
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
    fake_parquet = Path('fake_taxis_zones.parquet')
    complementary_data = pd.DataFrame({
                            'Location ID': [1, 2, 3, 5],
                            'Zone': ['Zone 1', 'Zone 2', 'Zone 3', 'Zone 5'],
                            'Shape Geometry': [None] * 4,
                            'Shape Length': [0] * 4,
                            'Shape Area': [0] * 4,
            }) 
    df_modeling = DfModeling(rules, modeling_schema_validation, MergeModeling())
    with caplog.at_level(logging.INFO):
        modelated_data = DataModeling(df_modeling).modelate_data(
            {'yellow_taxis_trips': df},
            fake_discover_parquets,
        )
    expected_errors = {
        'dim_errors': {},
        'fact_errors': {},
        'merge_dims_errors': {
            'dim_zonas_taxi': {'error': "'id_local_embarque_fake'"}
        },
    }
    status = {
        'dim_status': {'dim_provedor': True},
        'fact_status': {'fato_viagens': True},
        'merge_dims_status': {'dim_zonas_taxi': False},
    }
    assert 'Informações de modelagem:' in caplog.text
    assert f'Erros: {expected_errors}' in caplog.text
    assert f'Status: {status}' in caplog.text
    