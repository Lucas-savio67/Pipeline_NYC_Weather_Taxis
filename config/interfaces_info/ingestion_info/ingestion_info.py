from dataclasses import dataclass, field 
import pandas as pd
@dataclass 
class S3Ingestion: 
    layer:str 
    bucket_name:str 
    data:dict[str, pd.DataFrame]