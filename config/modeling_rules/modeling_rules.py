modeling_rules = { 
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
    'facts' : { 
        'yellow_taxis_trips' : { 
            'fato_viagens' : { 
                'columns': 'all'
            }
        }
    }
}
