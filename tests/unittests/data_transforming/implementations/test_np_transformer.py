from src.data_transforming.implementations.jsons.nasa_power_transformation import NasaPowerTransformation, NasaPowerErrors 
import pandas as pd
import pytest 
import logging
def test_success_np_structuring(): 
    fake_data = { 
        'data': {
            'data_2': { 
                'data_3': [1,2,3]  ,
                'data_4': [4,5,6]
            }
        }
    }
    
    fake_rules = { 
        'important_columns': ['data', 'data_2', 'data_index'],
        
    }
    
    expected_df = { 
        'data_index': [0,1,2], 
        'data_3': [1,2,3] , 
        'data_4': [4,5,6]
    }
    
    transforming = NasaPowerTransformation(fake_rules)
    transform = transforming.structure_json(fake_data)
    pd.testing.assert_frame_equal(transform, pd.DataFrame(expected_df))
def test_no_rule(): 
    fake_data = { 
            'data': {
                'data_2': { 
                    'data_3': [1,2,3]  ,
                    'data_4': [4,5,6]
                }
            }
        }
    transforming = NasaPowerTransformation({})
    with pytest.raises(NasaPowerErrors): 
        transforming.transform(fake_data)

def test_success_np_datetime_column(): 
    fake_df = pd.DataFrame({ 
        'data_hora': ['2020010100', '2020010101', '2020010102']
    })

    fake_rules = { 
            'datetime_columns': { 
                'data_hora': {'format': '%Y%m%d%H'}
            },
            
        }
    transforming = NasaPowerTransformation(fake_rules)
    transformed_data, errors = transforming.create_datetime_column(fake_df)
    assert transformed_data['data_hora'].dtype == '<M8[us]'
    assert errors == {}
def test_success_np_transforming_end_to_end(): 
    fake_data = { 
        'data': { 
            'data_2':  {
                'data_hora': ['2020010100', '2020010101', '2020010102'],
                'data_3': [1,2,3], 
                'data_4': [4,5,6],
                
            }
        }
    }
    fake_rules = { 
        'important_columns': ['data', 'data_2', 'data_index'],
        'datetime_columns': { 
                    'data_hora': {'format': '%Y%m%d%H'}
            },
        'new_column': { 
            'datahora_pk': { 
                'required_column': 'data_hora'
            }
        }
                
    }
    transforming = NasaPowerTransformation(fake_rules)
    transform = transforming.transform(fake_data)

    expected_df = pd.DataFrame({
        'data_index': [0, 1, 2],
        'data_hora': pd.to_datetime(
            ['2020010100', '2020010101', '2020010102'],
            format='%Y%m%d%H',
        ),
        'data_3': [1, 2, 3],
        'data_4': [4, 5, 6],
        'datahora_pk': ['2020010100', '2020010101', '2020010102']
    })

    
    pd.testing.assert_frame_equal(
        transform.real_transformed_data['NasaPower'], expected_df
    )
    assert transform.errors == {'NasaPower': {'datetime_column_errors': {}, 'datetime_pk_errors': {}}}
def test_no_data(): 
    fake_rules = { 
        'rules_fake': 'fake'
    }
    transforming = NasaPowerTransformation(fake_rules)
    with pytest.raises(NasaPowerErrors):
        transforming.transform({})
def test_key_error(): 
    fake_rules = { 
        'important_columns': ['data_fake']
    }
    fake_data = { 
        'data': { 
            'data_2'
        }
    }
    transforming = NasaPowerTransformation(fake_rules)
    with pytest.raises(NasaPowerErrors):
        transforming.structure_json(fake_data)
def test_no_critical_error_datetime_column(caplog): 
    fake_rules = { 
        'datetime_columns':{ 
            'fake_column': {'format': 'fake_format'}
        }
    }
    fake_data = pd.DataFrame({
        'data_1': [4,5,6], 
        'data_2': [1,2,3]
    })
    transforming = NasaPowerTransformation(fake_rules)
    with caplog.at_level(logging.WARNING):
        transformed_data, errors = transforming.create_datetime_column(fake_data)
    
    assert errors == {'fake_column': {'error': "'fake_column'"}}
    pd.testing.assert_frame_equal(transformed_data, pd.DataFrame(fake_data))
    assert 'Parece que a coluna fake_column' in caplog.text
@pytest.fixture 
def df(): 
    df = pd.DataFrame(
        {'datetime': pd.Series(['2026-01-01-00' , '2026-01-01-01' , '2026-01-01-02'], dtype='datetime64[ns]')}
    )
    return df 
def test_datetime_pk(df): 
    rules = { 
        'new_column': { 
            'data_hora_pk': { 
                'required_column': 'datetime'
            }
        }
    }
    transforming = NasaPowerTransformation(rules)
    final_df, errors = transforming.create_datetime_pk(df)
    assert 'data_hora_pk' in final_df.columns 
    assert not errors 
    assert final_df['data_hora_pk'].dtype == 'str'
    assert final_df['data_hora_pk'].duplicated().sum() == 0
def test_key_error(df, caplog): 
    rules = { 
            'new_column': { 
                'data_hora_pk': { 
                    'required_column': 'datetime_fake'
                }
            }
        }
    transforming = NasaPowerTransformation(rules)
    with caplog.at_level(logging.WARNING):
        final_df, errors = transforming.create_datetime_pk(df)
    assert errors == {'data_hora_pk': {'error': "'datetime_fake'"}}
    assert 'não está' in caplog.text 
def test_atributte_error(df, caplog): 
    rules = { 
                'new_column': { 
                    'data_hora_pk': { 
                        'required_column': 'datetime'
                    }
                }
            }
    transforming = NasaPowerTransformation(rules)
    df['datetime'] = df['datetime'].astype(str)
    with caplog.at_level(logging.WARNING):
            final_df, errors = transforming.create_datetime_pk(df)
    assert errors == {'data_hora_pk': {'error': 'Can only use .dt accessor with datetimelike values'}}
    assert 'tipo data' in caplog.text
def test_no_rule(df): 
    rules = { 
                    
                }
    transforming = NasaPowerTransformation(rules)
    with pytest.raises(NasaPowerErrors): 
        transforming.create_datetime_pk(df)
def test_no_required_column(df, caplog): 
    rules = { 
            'new_column' :{ 
                'datahora_pk': {

                }

            }          
                    }
    transforming = NasaPowerTransformation(rules)
    with caplog.at_level(logging.WARNING):
        final_df, errors = transforming.create_datetime_pk(df)
    assert errors == {'datahora_pk': {'error': 'no_required_column'}}
    assert 'coluna requerida' in caplog.text