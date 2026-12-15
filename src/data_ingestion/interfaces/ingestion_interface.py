from abc import ABC, abstractmethod 
from config.return_contracts.ingestion_contract import IngestionInfo
from typing import Any
class IngestionInterface(ABC): 
    @abstractmethod
    def save(self, info:Any) -> IngestionInfo: 
        pass 