from src.data_modeling.implementations.specific_mergings.taxis_zones_merge import TaxisZonesMerge
from pathlib import Path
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
        'NasaPower': {
            'dim_clima': {
                'columns': [
                    'data_hora',
                    'Temperatura a 2 metros',
                    'datahora_pk',
                ],
                'validation': {
                    'required_columns': {
                        'datahora_pk': 'all',
                    },
                },
            }
        }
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

