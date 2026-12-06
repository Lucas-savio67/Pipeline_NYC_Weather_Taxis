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
    modeling = DfModeling(rules, modeling_schema_validation)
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
    modeling = DfModeling(rules, modeling_schema_validation)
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
    modeling = DfModeling(rules, modeling_schema_validation)
    with caplog.at_level(logging.WARNING): 
        dim, errors, status  = modeling._create_dimensions(df)
    difference = {'column_difference': {'expected': {1,2,3,6}, 'received': {1,2,3,5}}}
    
    assert errors == {'dim_provedor': {'error': {'invalid': difference}}}
    assert 'validação' in caplog.text
    assert status == {'dim_provedor': False}
def test_success_data_modeling(df): 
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
    expected_dim = pd.DataFrame({ 
        'provedor': [1,2,3,5] , 
        'nome_provedor': ['provedor_1', 'provedor_2', 'provedor_3', 'provedor_5']
    })
    
    data_modeling = DfModeling(rules, modeling_schema_validation)
    modelate = data_modeling.modelate_data(df)
    assert modelate.errors == {'dim_errors': {}, 'fact_errors': {}}
    pd.testing.assert_frame_equal(expected_dim, modelate.modelated_data['dims']['dim_provedor'])
    pd.testing.assert_frame_equal(df['yellow_taxis_trips'], modelate.modelated_data['facts']['fato_viagens'])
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
    data_modeling = DfModeling(rules, modeling_schema_validation)
    with pytest.raises(DfModelingErrors):
        data_modeling.modelate_data({})
def test_no_dim_rules(df): 
    rules = { 
                        
                }
    data_modeling = DfModeling(rules, modeling_schema_validation)
    with pytest.raises(DfModelingErrors):
        data_modeling._create_dimensions(df)
def test_no_fact_rule(df): 
    rules = { 
                            
                    }
    data_modeling = DfModeling(rules, modeling_schema_validation)
    with pytest.raises(DfModelingErrors):
        data_modeling._create_facts(df)