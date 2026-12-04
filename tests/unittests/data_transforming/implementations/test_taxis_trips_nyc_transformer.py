from src.data_transforming.implementations.parquets.taxis_trips_nyc_transformer import TaxisTripsTransformer
from src.data_transforming.implementations.parquets.taxis_trips_nyc_transformer import TaxisTripsErrors
from utils.schema_validator import validate_schema
import pandas as pd
import pytest
import logging

def test_success_taxis_trips_concatenation():
    fake_rules = {
        "essential_schema": ["VendorID"],
        "columns_types": ["int32"],
    }
    first_df = pd.DataFrame({"VendorID": pd.Series([1, 2], dtype="int32")})
    second_df = pd.DataFrame({"VendorID": pd.Series([3], dtype="int32")})

    transforming = TaxisTripsTransformer(validate_schema, fake_rules)
    transformed_data, errors = transforming.concatenate_dfs(
        {"january": first_df, "february": second_df}
    )

    expected_df = pd.DataFrame({"VendorID": pd.Series([1, 2, 3], dtype="int32")})
    pd.testing.assert_frame_equal(transformed_data, expected_df)
    assert errors == {}


def test_success_taxis_trips_transforming():
    fake_rules = {
        "essential_schema": ["VendorID"],
        "columns_types": ["int32"], 
        'new_columns': { 
            'VendorName': { 
                'column_data': { 
                    '1': 'FakeVendor' , 
                    '2': 'FakeVendor2' , 
                    '3':'FakeVendor3'
                } ,
                'column': 'VendorID'
            }
        } , 
        'bk_columns': { 
            'data_hora_partida': { 
                'required_column': 'datetime'
            } , 
        }
    }
    fake_data = {
        "january": pd.DataFrame({"VendorID": pd.Series([1, 2], dtype="int32"), 'datetime': pd.Series(['2020-01-01 10:00', '2020-01-01 11:00'], dtype='datetime64[ns]')}),
        "february": pd.DataFrame({"VendorID": pd.Series([3], dtype="int32"), 'datetime': pd.Series(['2020-01-01 12:00'], dtype='datetime64[ns]')}),
    }

    transforming = TaxisTripsTransformer(validate_schema, fake_rules)
    transform = transforming.transform(fake_data)
    expected_df = pd.DataFrame({"VendorID": pd.Series([1, 2, 3], dtype="int32") , 'datetime' : pd.Series(['2020-01-01 10:00', '2020-01-01 11:00', '2020-01-01 12:00'], dtype='datetime64[ns]') ,'VendorName': ['FakeVendor', 'FakeVendor2', 'FakeVendor3'], 'data_hora_partida': pd.Series(['2020010110', '2020010111', '2020010112'])})

    pd.testing.assert_frame_equal(
        transform.real_transformed_data['yellow_taxis_trips'], expected_df
    )
    assert transform.errors == {'yellow_taxis_trips': {'concatenation_errors': {}, 'columns_errors': {}, 'bks_errors': {}}}


def test_no_data():
    fake_rules = {
        "essential_schema": ["VendorID"],
        "columns_types": ["int32"],
    }
    transforming = TaxisTripsTransformer(validate_schema, fake_rules)

    with pytest.raises(TaxisTripsErrors):
        transforming.transform({})


def test_no_rules():
    fake_data = {
        "january": pd.DataFrame({"VendorID": pd.Series([1], dtype="int32")})
    }
    transforming = TaxisTripsTransformer(validate_schema, {})

    with pytest.raises(TaxisTripsErrors):
        transforming.transform(fake_data)


def test_no_valid_dataframes():
    fake_rules = {
        "essential_schema": ["VendorID"],
        "columns_types": ["int32"],
    }
    fake_data = {"january": pd.DataFrame({"invalid_column": [1]})}
    transforming = TaxisTripsTransformer(validate_schema, fake_rules)

    with pytest.raises(TaxisTripsErrors):
        transforming.transform(fake_data)
def test_success_columns_creating(): 
    fake_rules = { 
        'new_columns': { 
            'fake_column_1': { 
                'column_data': { 
                    '1': 'teste_1' , 
                    '2': 'teste_2'
                } , 
                'column': 'fake_column_2'
            }
        }
    }
    fake_data = pd.DataFrame({ 
        'fake_column_2': [1,2]
    })
    expected_df = pd.DataFrame({ 
        'fake_column_2': [1,2] , 
        'fake_column_1': ['teste_1', 'teste_2']
    })
    
    transforming = TaxisTripsTransformer(validate_schema , fake_rules)
    df, errors = transforming.create_new_columns(fake_data)
    pd.testing.assert_frame_equal(df,expected_df)
    assert errors == {}
def test_no_column_rule(): 
    fake_rules = { 
            'no_rule_here' : {}
        }
    fake_data = pd.DataFrame({ 
            'fake_column_2': [1,2]
        })
    
        
    transforming = TaxisTripsTransformer(validate_schema , fake_rules)
    with pytest.raises(TaxisTripsErrors):
        transforming.create_new_columns(fake_data)
def test_no_column_info(caplog): 
    fake_rules = { 
                'new_columns': { 
                    'VendorName': {}
                }
            }
    fake_data = pd.DataFrame({ 
                'fake_column_2': [1,2]
            })
        
            
    transforming = TaxisTripsTransformer(validate_schema , fake_rules)
    with caplog.at_level(logging.WARNING):
        df, errors = transforming.create_new_columns(fake_data)
    assert errors == {'VendorName': {'error': 'no_info'}}
@pytest.fixture 
def df(): 
    df = pd.DataFrame({
        'pickup_datetime': pd.Series(['2026-01-01 22:10:00', '2026-01-01 23:16:00' , '2026-01-01 22:15:00'], dtype='datetime64[us]') , 
        'dropoff_datetime': pd.Series(['2026-01-01 23:10:00', '2026-01-01 23:20:00' , '2026-01-01 22:25:00'], dtype='datetime64[us]')
    })
    return df 
def test_bk_column(df): 
    rules = { 
        'bk_columns': { 
            'data_hora_partida': { 
                'required_column': 'pickup_datetime'
            } , 
            'data_hora_termino': { 
                'required_column': 'dropoff_datetime'
            }
        }
    }
    transforming = TaxisTripsTransformer(validate_schema, rules)
    final_df, errors = transforming.create_bk_datetime_column(df)
    assert 'data_hora_partida' in final_df.columns 
    assert 'data_hora_termino' in final_df.columns
    assert not errors 
    assert final_df['data_hora_partida'].dtype == 'str'
    assert final_df['data_hora_termino'].dtype == 'str'
def test_key_error(df, caplog): 
    rules = { 
            'bk_columns': { 
                'data_hora_partida': { 
                    'required_column': 'pickup_datetime_fake'
                } , 
                'data_hora_termino': { 
                    'required_column': 'dropoff_datetime_fake'
                }
            }
        }
    transforming = TaxisTripsTransformer(validate_schema, rules)
    with caplog.at_level(logging.WARNING): 

        final_df, errors = transforming.create_bk_datetime_column(df) 
    assert errors == {'data_hora_partida': {'error': "'pickup_datetime_fake'"}, 'data_hora_termino': {'error': "'dropoff_datetime_fake'"}}
    assert 'não existe' in caplog.text
def test_atributte_error(df, caplog): 
    rules = { 
            'bk_columns': { 
                'data_hora_partida': { 
                    'required_column': 'pickup_datetime'
                } , 
                'data_hora_termino': { 
                    'required_column': 'dropoff_datetime'
                }
            }
        }
    transforming = TaxisTripsTransformer(validate_schema, rules)
    df['pickup_datetime'] = df['pickup_datetime'].astype(str)
    with caplog.at_level(logging.WARNING):
        final_df, errors = transforming.create_bk_datetime_column(df)
    assert errors == {'data_hora_partida': {'error': 'Can only use .dt accessor with datetimelike values'}}
    assert 'tipo data' in caplog.text
def test_no_rule(df): 
    rules = { 
                
            }
    transforming = TaxisTripsTransformer(validate_schema, rules)
    with pytest.raises(TaxisTripsErrors):
        transforming.create_bk_datetime_column(df)
def test_no_required_column(df, caplog): 
    rules = { 
            'bk_columns': { 
                'data_hora_partida': { 
                                    
                                } 
            }
                }
    transforming = TaxisTripsTransformer(validate_schema, rules)
    with caplog.at_level(logging.WARNING):
        final_df, errors = transforming.create_bk_datetime_column(df)
    assert errors == {'data_hora_partida': {'error': 'no_required_column'}}
    assert 'coluna requerida' in caplog.text