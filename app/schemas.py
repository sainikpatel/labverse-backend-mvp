from pydantic import BaseModel
from typing import Optional, Any, List
from datetime import datetime

class ExtractedDataOut(BaseModel): # output schema for extracted data
    id: int
    paper_id: int
    hypothesis: Optional[str]
    method_technique: Optional[str]
    method_model: Optional[str]
    sample_size: Optional[str]
    finding: Optional[str]
    conclusion: Optional[str]
    json_data: Optional[Any]
    created_at:Optional[datetime]

    class Config:
        orm_mode = True

#output schema for papers (with extraction)
class PaperOut(BaseModel):
    id: int
    title: Optional[str]
    authors: Optional[str]
    year: Optional[int]
    created_at: Optional[datetime]
    extractions: List[ExtractedDataOut] = []

    class Config:
        orm_mode = True
