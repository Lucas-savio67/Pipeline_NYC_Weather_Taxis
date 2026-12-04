import pytest 
import pandas as pd
from src.data_modeling.implementations.df_modeling import DfModeling, DfModelingErrors 
from utils.modeling_schema_validator import modeling_schema_validation
import logging 

@pytest.fixture 
def df(): 
    df = pd.DataFrame({
        'provedor': [1,2,3,2,5,1] , 
        'nome_provedor': ['provedor_1', 'provedor_2', 'provedor_3', 'provedor_2' ,'provedor_5', 'provedor_1']
    })
    return df 
def test_existent_columns(df): 
    rules = { 
        'dimensions': { 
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
    }
    modeling = DfModeling(rules, modeling_schema_validation)
    final_dim,errors  = modeling._create_dimensions(df, rules, 'dim_provedor')
    
    assert not errors 
    assert final_dim['dim_provedor'].columns.to_list() == ['provedor', 'nome_provedor']
    assert final_dim['dim_provedor'].duplicated().sum() == 0
def test_key_error(df, caplog): 
    rules = { 
            'dimensions': { 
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
        }
    modeling = DfModeling(rules, modeling_schema_validation)
    with caplog.at_level(logging.WARNING):
        final_dim,errors  = modeling._create_dimensions(df, rules, 'dim_provedor')
    assert errors == {'dim_provedor': {'error': '"[\'provedor_fake\'] not in index"'}}
    assert 'não existe' in caplog.text
def test_invalid_dim(df, caplog): 
    rules = { 
                'dimensions': { 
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
    modeling = DfModeling(rules, modeling_schema_validation)
    with caplog.at_level(logging.WARNING): 
        final_dim,errors  = modeling._create_dimensions(df, rules, 'dim_provedor')
    difference = {'column_difference': {'expected': {1,2,3,6}, 'received': {1,2,3,5}}}
    
    assert errors == {'dim_provedor': {'error': {'invalid': difference}}}
    assert 'validação' in caplog.text