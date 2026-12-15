from dataclasses import dataclass
from src.data_extraction.interfaces.extraction_interface import ExtractionInterface 
from typing import Any
@dataclass(frozen=True)
class ExtractionModel: 
    implementation:ExtractionInterface
    info:Any