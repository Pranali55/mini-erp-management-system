from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List

class ProductCreate(BaseModel):
    sku: str = Field(min_length=1, max_length=40)
    name: str = Field(min_length=1, max_length=120)
    category: str = "General"
    unit_price: float = Field(ge=0)
    stock_qty: int = Field(ge=0)
    reorder_level: int = Field(default=5, ge=0)

class CustomerCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: Optional[str] = None
    phone: str = ""
    address: str = ""

class SupplierCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: str = ""
    phone: str = ""
    company: str = ""

class OrderLineCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)

class OrderCreate(BaseModel):
    customer_id: int
    items: List[OrderLineCreate] = Field(min_length=1)
    notes: str = ""

class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    sku: str
    name: str
    category: str
    unit_price: float
    stock_qty: int
    reorder_level: int

class CustomerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: Optional[str]
    phone: str
    address: str
