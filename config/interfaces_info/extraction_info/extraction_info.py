from dataclasses import dataclass
@dataclass 
class S3Extraction: 
    layer:str 
    bucket_name:str 
    prefix:str