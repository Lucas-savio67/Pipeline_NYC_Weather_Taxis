nasa_power_rules = { 
    'important_columns': ['properties', 'parameter', 'data_hora'] , 
    'datetime_columns' : { 
        'data_hora': {'format': '%Y%m%d%H'}
    } , 
    'new_column': { 
        'datahora_pk': { 
            'required_column': 'data_hora'
        } 
    }
}