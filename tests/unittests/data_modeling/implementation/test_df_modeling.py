import pytest 
import pandas as pd
from pathlib import Path
from src.data_modeling.implementations.df_modeling import DfModeling, DfModelingErrors 
from utils.modeling_schema_validator import modeling_schema_validation
import logging 
from utils.discover_parquets import discover_parquets
from src.data_modeling.implementations.specific_mergings.taxis_zones_merge import TaxisZonesMerge
from src.data_modeling.implementations.merge_tables import MergeModeling
@pytest.fixture 
def df(): 
    df = pd.DataFrame({
        'provedor': [1,2,3,2,5,1] , 
        'nome_provedor': ['provedor_1', 'provedor_2', 'provedor_3', 'provedor_2' ,'provedor_5', 'provedor_1'] , 
        
    })
    return {'yellow_taxis_trips': df}
def test_existent_columns(df): 
    rules = { 
        'dimensions': { 
            'yellow_taxis_trips': { 
                'dim_provedor': { 
                    'columns': ['provedor', 'nome_provedor'] , 
                    'validation': {
                        'required_columns': { 
                            'provedor' : [1,2, 3,5]                   
                        } , 
                    }
                }
            }
        }
    }
    modeling = DfModeling(rules, modeling_schema_validation, MergeModeling())
    dim, errors, status = modeling._create_dimensions(df)
    assert not errors 
    assert dim['dim_provedor'].columns.to_list() == ['provedor', 'nome_provedor']
    assert dim['dim_provedor'].duplicated().sum() == 0
    assert status == {'dim_provedor': True}
def test_key_error(df, caplog): 
    rules = { 
            'dimensions': { 
                'yellow_taxis_trips' : {
                        'dim_provedor': { 
                            'columns': ['provedor_fake', 'nome_provedor'] , 
                            'validation': {
                                'required_columns': { 
                                    'provedor' : [1,2,3,5]                   
                                } , 
                                'important_columns': {
                                    'name': 'nome_provedor' , 
                                    'values': ['Creative Mobile Technologies, LLC' , 'Curb Mobility, LLC' , 'Myle Technologies Inc' , 'Helix']
                                }
                            }
                        } 
                    }
        }   }
    modeling = DfModeling(rules, modeling_schema_validation, MergeModeling())
    with caplog.at_level(logging.WARNING):
        dim,errors, status  = modeling._create_dimensions(df)
    assert errors == {'dim_provedor': {'error': '"[\'provedor_fake\'] not in index"'}}
    assert 'pertencem' in caplog.text
    assert status == {'dim_provedor': False}
def test_invalid_dim(df, caplog): 
    rules = { 
                'dimensions': { 
                    'yellow_taxis_trips' :{
                            'dim_provedor': { 
                                'columns': ['provedor', 'nome_provedor'] , 
                                'validation': {
                                    'required_columns': { 
                                        'provedor' : [1,2,3,6]                   
                                    } , 
                                    'important_columns': {
                                        'name': 'nome_provedor' , 
                                        'values': ['Creative Mobile Technologies, LLC' , 'Curb Mobility, LLC' , 'Myle Technologies Inc' , 'Helix']
                                    }
                                }
                            } 
                        }
            }
    }
    modeling = DfModeling(rules, modeling_schema_validation, MergeModeling())
    with caplog.at_level(logging.WARNING): 
        dim, errors, status  = modeling._create_dimensions(df)
    difference = {'column_difference': {'expected': {1,2,3,6}, 'received': {1,2,3,5}}}
    
    assert errors == {'dim_provedor': {'error': {'invalid': difference}}}
    assert 'validação' in caplog.text
    assert status == {'dim_provedor': False}
def test_success_data_modeling(df, monkeypatch): 
    df['yellow_taxis_trips']['id_local_embarque'] = [1, 2, 3, 2, 5, 1]
    fake_parquet = Path('fake_taxis_zones.parquet')
    complementary_data = pd.DataFrame({
        'Location ID': [1, 2, 3, 5],
        'Zone': ['Zone 1', 'Zone 2', 'Zone 3', 'Zone 5'],
        'Shape Geometry': [None] * 4,
        'Shape Length': [0] * 4,
        'Shape Area': [0] * 4,
    })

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
                        'yellow_taxis_trips' :{
                                'dim_provedor': { 
                                    'columns': ['provedor', 'nome_provedor'] , 
                                    'validation': {
                                        'required_columns': { 
                                            'provedor' : [1,2,3,5]                   
                                        } , 
                                        'important_columns': {
                                            'name': 'nome_provedor' , 
                                            'values': ['Creative Mobile Technologies, LLC' , 'Curb Mobility, LLC' , 'Myle Technologies Inc' , 'Helix']
                                        }
                                    }
                                } 
                            }
                } , 
                'facts': { 
                    'yellow_taxis_trips': { 
                        'fato_viagens': { 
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
                                    'drop_columns': ['Shape Area' , 'Shape Geometry' , 'Shape Length']
                                }
                            }
                        }
                    }
        }
    expected_dim = pd.DataFrame({ 
        'provedor': [1,2,3,5] , 
        'nome_provedor': ['provedor_1', 'provedor_2', 'provedor_3', 'provedor_5']
    })
    
    data_modeling = DfModeling(rules, modeling_schema_validation, MergeModeling())
    modelate = data_modeling.modelate_data(df, fake_discover_parquets)
    assert modelate.errors == {
        'dim_errors': {},
        'fact_errors': {},
        'merge_dims_errors': {},
    }
    pd.testing.assert_frame_equal(expected_dim, modelate.modelated_data['dims']['dim_provedor'])
    pd.testing.assert_frame_equal(df['yellow_taxis_trips'], modelate.modelated_data['facts']['fato_viagens'])
    expected_zones_dim = pd.DataFrame({
        'id_local_embarque': [1, 2, 3, 5],
        'Location ID': [1, 2, 3, 5],
        'Zone': ['Zone 1', 'Zone 2', 'Zone 3', 'Zone 5'],
    })
    print(modelate.modelated_data['merge_dims']['dim_zonas_taxi'])
    pd.testing.assert_frame_equal(
        expected_zones_dim,
        modelate.modelated_data['merge_dims']['dim_zonas_taxi'],
    )
def test_no_data(): 
    rules = { 
                        'dimensions': { 
                            'yellow_taxis_trips' :{
                                    'dim_provedor': { 
                                        'columns': ['provedor', 'nome_provedor'] , 
                                        'validation': {
                                            'required_columns': { 
                                                'provedor' : [1,2,3,5]                   
                                            } , 
                                            'important_columns': {
                                                'name': 'nome_provedor' , 
                                                'values': ['Creative Mobile Technologies, LLC' , 'Curb Mobility, LLC' , 'Myle Technologies Inc' , 'Helix']
                                            }
                                        }
                                    } 
                                }
                    } , 
                    'facts': { 
                        'yellow_taxis_trips': { 
                            'fato_viagens': { 
                                'columns': 'all'
                            }
                        }
                    }
            }
    data_modeling = DfModeling(rules, modeling_schema_validation, MergeModeling())
    with pytest.raises(DfModelingErrors):
        data_modeling.modelate_data({}, discover_parquets)
def test_no_dim_rules(df): 
    rules = { 
                        
                }
    data_modeling = DfModeling(rules, modeling_schema_validation, MergeModeling())
    with pytest.raises(DfModelingErrors):
        data_modeling._create_dimensions(df)
def test_no_fact_rule(df): 
    rules = { 
                            
                    }
    data_modeling = DfModeling(rules, modeling_schema_validation, MergeModeling())
    with pytest.raises(DfModelingErrors):
        data_modeling._create_facts(df)
def test_no_merge_dimension_rules(df): 
    rules = {}
    
    modeling = DfModeling(rules ,  modeling_schema_validation , MergeModeling())
    with pytest.raises(DfModelingErrors): 
        modeling._create_merge_dimensions(df , discover_parquets)
def test_absent_parameter(df, monkeypatch, caplog): 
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
                                'drop_columns': ['Shape Area' , 'Shape Length' , 'Shape Geometry']
                            }
                        }
                    }
                }
            } 
    modeling = DfModeling(rules, modeling_schema_validation, MergeModeling())
    df['yellow_taxis_trips']['id_local_embarque'] = [1, 2, 3, 2, 5, 1]
    fake_parquet = Path('fake_taxis_zones.parquet')
    complementary_data = pd.DataFrame({
                'Location ID': [1, 2, 3, 5],
                'Zone': ['Zone 1', 'Zone 2', 'Zone 3', 'Zone 5'],
                'Shape Geometry': [None] * 4,
                'Shape Length': [0] * 4,
                'Shape Area': [0] * 4,
            })
    with caplog.at_level(logging.WARNING): 
        dims, errors, status  = modeling._create_merge_dimensions(df  ,fake_discover_parquets)
    assert 'não foi criada' in caplog.text 
    assert errors == {'dim_zonas_taxi': {'error': 'not_all_parameters'}}
    assert not dims
    assert status == {'dim_zonas_taxi': False}
def test_merge_modeling_key_error(df, monkeypatch, caplog): 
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
    modeling = DfModeling(rules, modeling_schema_validation, MergeModeling())
    df['yellow_taxis_trips']['id_local_embarque'] = [1, 2, 3, 2, 5, 1]
    fake_parquet = Path('fake_taxis_zones.parquet')
    complementary_data = pd.DataFrame({
                    'Location ID': [1, 2, 3, 5],
                    'Zone': ['Zone 1', 'Zone 2', 'Zone 3', 'Zone 5'],
                    'Shape Geometry': [None] * 4,
                    'Shape Length': [0] * 4,
                    'Shape Area': [0] * 4,
                }) 
    with caplog.at_level(logging.WARNING): 
        dims, errors, status = modeling._create_merge_dimensions(df, fake_discover_parquets)
    assert f'não existe' in caplog.text
    assert not dims 
    assert errors == {'dim_zonas_taxi': {'error': "'id_local_embarque_fake'"}}
    assert status == {'dim_zonas_taxi': False}
def test_value_error(df, caplog, monkeypatch): 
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
                                        'how': 'inner_fake' ,  
                                        'drop_columns': ['Shape Area' , 'Shape Length' , 'Shape Geometry']
                                    }
                                }
                            }
                        }
                    } 
    modeling = DfModeling(rules, modeling_schema_validation, MergeModeling())
    df['yellow_taxis_trips']['id_local_embarque'] = [1, 2, 3, 2, 5, 1]
    fake_parquet = Path('fake_taxis_zones.parquet')
    complementary_data = pd.DataFrame({
                        'Location ID': [1, 2, 3, 5],
                        'Zone': ['Zone 1', 'Zone 2', 'Zone 3', 'Zone 5'],
                        'Shape Geometry': [None] * 4,
                        'Shape Length': [0] * 4,
                        'Shape Area': [0] * 4,
                    }) 
    with caplog.at_level(logging.WARNING): 
            dims, errors, status = modeling._create_merge_dimensions(df, fake_discover_parquets)
    assert f'o parâmetro' in caplog.text
    assert not dims 
    assert errors == {'dim_zonas_taxi': {'error': 'wrong_parameter: inner_fake'}}
    assert status == {'dim_zonas_taxi': False}