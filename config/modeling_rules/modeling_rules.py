modeling_rules = { 
    'yellow_taxis_trips' : { 
        'dimensions': { 
            'dim_provedor': { 
                'columns': ['id_prestadora', 'nome_prestadora'] , 
                'validation': {
                    'required_columns': { 
                        'id_prestadora' : [1,2,6,7]                   
                    } , 
                    'important_columns': {
                        'name': 'nome_prestadora' , 
                        'values': ['Creative Mobile Technologies, LLC' , 'Curb Mobility, LLC' , 'Myle Technologies Inc' , 'Helix']
                    }
                }
            } 
        } , 
        'facts': {
            'fact_trips': { 
                'columns': 'all' , 
                }
            }
        }
    }

