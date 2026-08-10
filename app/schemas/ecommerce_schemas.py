from pydantic import BaseModel, Field
from typing import List,Optional,Any
from datetime import datetime

#quy chuan chung
class StandarResponse:
    statusCode: int
    error: Optional[str] = None
    message: str
    data: Any=None

class ProductCreate:
    product_code: str = Field(...,min_length=4,max_length=10)
    name: str = Field(...,min_length=2,max_length=100)
    stock_quantity:int

class ProductUpdate:
    price = Optional[float]=Field(None,gt=0)
    stock_quantity = Optional[int]=Field(None,ge=0)